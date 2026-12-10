"""HTTP API routes, authentication, and server startup."""

import argparse
import hmac
import json
import logging
import os
import re
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .task_scheduler import TaskScheduler, TaskError
from .ui import render
from . import logs, sessions
from .integrations import github, github_app, repository
from .integrations.process import failure_message


class Handler(BaseHTTPRequestHandler):
    scheduler: TaskScheduler
    token: str
    repository_url = ""

    def log_message(self, *args: Any) -> None:
        return

    def send(self, status: int, body: bytes, content_type="application/json", cookie=None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(body)

    def respond(self, status: int, data: dict, cookie=None) -> None:
        self.send(status, json.dumps(data).encode(), cookie=cookie)

    def bearer_valid(self) -> bool:
        expected = ("Bearer " + self.token).encode()
        supplied = self.headers.get("Authorization", "").encode()
        return bool(self.token) and hmac.compare_digest(supplied, expected)

    def authenticated(self) -> bool:
        if self.headers.get("Authorization"):
            return self.bearer_valid()
        return sessions.valid(self.token, self.headers.get("Cookie", ""))

    def authorized(self) -> bool:
        if not self.authenticated():
            self.respond(401, {"error": "Unauthorized. Enter a valid API token and sign in."})
            return False
        if (self.command == "POST" and not self.bearer_valid()
                and self.headers.get("X-Panel-Request") != "1"):
            self.respond(403, {"error": "Browser requests require the panel request header"})
            return False
        return True

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/healthz":
            self.respond(200, {"status": "ok"})
            return
        if path == "/api/session":
            self.respond(200, {"authenticated": self.authenticated()})
            return
        if path.startswith("/api/sync/"):
            if not self.authorized():
                return
            try:
                self.respond(200, self.scheduler.sync_status(path.rsplit("/", 1)[1]))
            except TaskError as error:
                self.respond(error.status, {"error": str(error)})
            return
        if path not in ("/", "/api/tasks"):
            self.respond(404, {"error": "Not found"})
            return
        if path == "/api/tasks" and not self.authorized():
            return
        try:
            snapshot = self.scheduler.snapshot()
            if path == "/api/tasks":
                self.respond(200, snapshot)
            else:
                message = "" if self.scheduler.tracker_path.exists() else "Sync main to load the task tracker."
                page = render(snapshot["tracker"], snapshot["state"], message, False,
                              self.repository_url)
                self.send(200, page.encode(), "text/html; charset=utf-8")
        except (OSError, ValueError):
            self.respond(500, {"error": "Unable to read control-panel state"})

    def do_POST(self) -> None:
        if not self.authorized():
            return
        if self.headers.get_content_type() != "application/json":
            self.respond(415, {"error": "Content-Type must be application/json"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 2_000_000:
                raise TaskError(413, "Request body must be between 1 and 2000000 bytes")
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError("Expected a JSON object")
            path = urlparse(self.path).path
            match = re.fullmatch(
                r"/api/tasks/(P\d+-\d{3})/"
                r"(refine|implement|review-refinement|audit|expire|prepare|rebase|pull-request|create-pull-request)",
                path)
            stage_match = re.fullmatch(
                r"/api/tasks/(P\d+-\d{3})/(refine|implement|review-refinement|audit)/expire",
                path)
            publish_match = re.fullmatch(r"/api/tasks/(P\d+-\d{3})/(refine|implement)/publish", path)
            if path == "/api/session":
                if not self.bearer_valid():
                    self.respond(401, {"error": "Enter a valid API token to sign in."})
                    return
                self.respond(200, {"authenticated": True}, sessions.cookie(self.token, data.get("path", "/")))
                return
            elif path == "/api/session/logout":
                self.respond(200, {"authenticated": False}, sessions.cookie(self.token, data.get("path", "/"), clear=True))
                return
            elif path == "/api/events/merge":
                if not isinstance(data.get("pull_request"), dict):
                    raise ValueError("Expected a pull_request event")
                self.respond(202, self.scheduler.start_sync(data))
                return
            elif path == "/api/sync":
                self.respond(202, self.scheduler.start_sync())
                return
            elif match and match[2] == "prepare":
                self.respond(202, self.scheduler.start_sync(only=match[1]))
                return
            elif publish_match:
                result = self.scheduler.retry_publish(*publish_match.groups())
            elif stage_match:
                result = self.scheduler.expire_stage(*stage_match.groups())
            elif match and match[2] == "expire":
                result = self.scheduler.expire(match[1])
            elif match and match[2] == "rebase":
                result = self.scheduler.rebase(match[1])
            elif match and match[2] == "pull-request":
                result = self.scheduler.refresh_pull_request(match[1])
            elif match and match[2] == "create-pull-request":
                result = self.scheduler.create_pull_request(match[1], force=data.get("force") is True)
            elif match:
                number = data.get("pr_number")
                if number is not None and (type(number) is not int or number <= 0):
                    raise ValueError("pr_number must be a positive integer")
                result = self.scheduler.stage(*match.groups(), pr_number=number)
            else:
                raise TaskError(404, "Not found")
            self.respond(200, result)
        except TaskError as error:
            self.respond(error.status, {"error": str(error), **error.details})
        except (ValueError, UnicodeError):
            self.respond(400, {"error": "Invalid JSON request"})
        except (OSError, subprocess.SubprocessError) as error:
            detail = "" if isinstance(error, subprocess.SubprocessError) else error
            logs.failure(f"{self.command} {urlparse(self.path).path} failed", detail)
            self.respond(502, {"error": failure_message(error)})


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tracker", type=Path)
    parser.add_argument("--state-file", type=Path, required=True)
    parser.add_argument("--clone", type=Path, required=True, help="dedicated main checkout")
    parser.add_argument("--max-concurrent", type=int, default=1000,
                        help="active task limit; the default is high enough not to bind")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    return parser.parse_args()


def bootstrap(clone: Path, url: str) -> None:
    """Authenticate to GitHub, configure Git's credentials, and clone main if it is absent.

    This is where the panel's credential is chosen and first used, so a deployment that
    cannot authenticate fails here with one message naming what to fix, rather than serving
    a panel whose every button fails. The clone is part of it because an installation token
    is short-lived: nothing before the process can hold one on its behalf.
    """
    try:
        github.use(github.from_environment())
        clone.mkdir(parents=True, exist_ok=True)
        github.setup_git(url, clone)
        repository.ensure_clone(clone, url)
    except github_app.ConfigurationError as error:
        raise SystemExit(str(error)) from None
    except (OSError, subprocess.SubprocessError) as error:
        raise SystemExit("The control panel could not prepare its checkout. "
                         + failure_message(error)) from None


def main() -> int:
    logging.basicConfig(level=os.environ.get("PANEL_LOG_LEVEL", "INFO").upper(),
                        format="%(asctime)s %(levelname)s: %(message)s")
    args = parse_args()
    Handler.token = os.environ.get("PANEL_TOKEN", "")
    Handler.repository_url = os.environ.get("GITHUB_URL", "")
    if not Handler.token:
        raise SystemExit("Set PANEL_TOKEN before starting the control panel")
    if not Handler.repository_url:
        raise SystemExit("Set GITHUB_URL to the repository the control panel schedules")
    bootstrap(args.clone, Handler.repository_url)
    Handler.scheduler = TaskScheduler(
        args.clone, args.state_file,
        args.tracker or args.state_file.parent / "tracker.json",
        os.environ.get("CODEX_ENV_ID", ""), args.max_concurrent,
        os.environ.get("CLAUDE_AUDIT_ROUTINE_URL", ""),
        os.environ.get("CLAUDE_AUDIT_ROUTINE_TOKEN", ""),
        os.environ.get("CLAUDE_REVIEW_REFINEMENT_ROUTINE_URL", ""),
        os.environ.get("CLAUDE_REVIEW_REFINEMENT_ROUTINE_TOKEN", ""),
    )
    Handler.scheduler.start_monitor()
    with ThreadingHTTPServer((args.host, args.port), Handler) as server:
        logs.output(f"control panel on http://{args.host}:{args.port}")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0
