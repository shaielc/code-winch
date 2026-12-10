"""Workplan orchestration owned by the control-panel API."""
from __future__ import annotations

import json
import threading
import time
import uuid
import subprocess
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from . import logs, prompts, state as task_state
from .integrations import claude, codex, repository
from .integrations.process import failure_message


class TaskError(Exception):
    def __init__(self, status: int, message: str, **details: Any):
        super().__init__(message)
        self.status = status
        self.details = details


class TaskScheduler:
    def __init__(self, clone: Path, state_file: Path,
                 tracker_path: Path, environment: str, capacity: int = 3,
                 audit_routine_url: str = "", audit_routine_token: str = "",
                 review_refinement_routine_url: str = "",
                 review_refinement_routine_token: str = ""):
        if capacity < 1:
            raise ValueError("capacity must be positive")
        self.clone = clone
        self.state_file, self.tracker_path = state_file, tracker_path
        self.environment, self.capacity = environment, capacity
        self.audit_routine_url, self.audit_routine_token = audit_routine_url, audit_routine_token
        self.review_refinement_routine_url = review_refinement_routine_url
        self.review_refinement_routine_token = review_refinement_routine_token
        self._jobs_lock = threading.Lock()
        self._jobs = {}
        self._resync_requested = False
        self._monitor_stop = threading.Event()

    def start_monitor(self, interval: float = 30) -> None:
        """Poll submitted Codex work while the panel is running."""
        def monitor():
            while not self._monitor_stop.wait(interval):
                try:
                    self.publish_finished()
                except Exception:
                    logs.unexpected("Unexpected Codex publication check failure")
        threading.Thread(target=monitor, daemon=True, name="codex-publication").start()

    def publish_finished(self) -> None:
        """Inspect all live Refine/Implement attempts without holding the state lock."""
        snapshot = task_state.load_state(self.state_file)
        tracker = {task["id"]: task for task in self.tracker()["tasks"]}
        for task_id, record in snapshot["tasks"].items():
            for stage in ("refine", "implement"):
                for attempt in record.get("stages", {}).get(stage, []):
                    # An attempt from before numbered stage branches has nowhere to publish.
                    if attempt.get("status") not in ("submitted", "running") \
                            or not attempt.get("branch"):
                        continue
                    task = tracker.get(task_id)
                    if not task:
                        continue
                    try:
                        self._publish_attempt(task, stage, attempt)
                    except TaskError as error:
                        # Expired or replaced meanwhile; one attempt must not stop the pass.
                        logs.failure(f"{task_id} {stage} publication check failed", error)
                        continue

    @staticmethod
    def _codex_id(attempt: dict[str, Any]) -> str | None:
        found = codex.TASK_URL.search(attempt.get("task_url", ""))
        return found.group(2) if found else attempt.get("codex_task_id")

    def _record_attempt(self, task_id: str, stage: str, branch: str,
                        values: dict[str, Any]) -> dict[str, Any]:
        """Recheck attempt identity under the lock, then write a short result.

        The numbered branch names one attempt. The head does not: expiring a stage and
        submitting it again at the same task tip leaves two attempts on one head.
        """
        with self.locked():
            current = task_state.load_state(self.state_file)
            attempts = current["tasks"].get(task_id, {}).get("stages", {}).get(stage, [])
            attempt = next((item for item in attempts if item.get("branch") == branch), None)
            if attempt is None or attempt.get("status") == "expired":
                raise TaskError(409, "The stage attempt changed while publication was running")
            attempt.update(values, updated_at=datetime.now(UTC).isoformat())
            task_state.write_json(self.state_file, current)
            return dict(attempt)

    def _publish_attempt(self, task: dict[str, Any], stage: str,
                         attempt: dict[str, Any]) -> dict[str, Any]:
        task_id, branch = task["id"], attempt["branch"]
        codex_id = self._codex_id(attempt)
        if not codex_id:
            return self._record_attempt(task_id, stage, branch,
                                        {"status": "failed", "reason": "Codex task id is missing"})
        # A successful push is durable. A retry after gh failed starts here and never commits again.
        tip = attempt.get("published_tip")
        try:
            if not tip:
                found = codex.find_task(self.clone, self.environment, codex_id)
                if found is None or found.get("status") == "pending":
                    return attempt
                if found.get("status") == "error":
                    return self._record_attempt(task_id, stage, branch, {
                        "status": "failed", "codex_task_id": codex_id,
                        "reason": "Codex reported an error"})
                if found.get("status") not in ("ready", "applied"):
                    return attempt
                patch = codex.diff(self.clone, codex_id)
                if not patch.strip():
                    return self._record_attempt(task_id, stage, branch, {
                        "status": "no-changes", "codex_task_id": codex_id,
                        "reason": "Codex finished with no changes"})
                tip = repository.publish_stage(self.clone, task_id, task["title"], stage,
                                               branch, attempt["base"], patch)
                self._record_attempt(task_id, stage, branch, {
                    "status": "running", "codex_task_id": codex_id, "published_tip": tip})
            pull = repository.create_stage_pull_request(self.clone, task_id, branch, tip)
            published = self._record_attempt(task_id, stage, branch, {
                "status": "published", "codex_task_id": codex_id, "published_tip": tip,
                "pull_request_number": pull["number"], "pull_request_url": pull["url"],
                "reason": "Published as a pull request"})
            return self._dispatch_published_reviewer(task, stage, published)
        except repository.PublishConflict as error:
            return self._record_attempt(task_id, stage, branch,
                                        {"status": "failed", "codex_task_id": codex_id,
                                         "reason": str(error)})
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            return self._record_attempt(task_id, stage, branch,
                                        {"status": "failed", "codex_task_id": codex_id,
                                         "reason": failure_message(error)})

    def _dispatch_published_reviewer(self, task, stage, published):
        reviewer = "review-refinement" if stage == "refine" else "audit"
        branch = published["branch"]
        try:
            self._start_reviewer(task, reviewer, {
                "number": published["pull_request_number"],
                "url": published["pull_request_url"],
                "headRefOid": published["published_tip"],
                "headRefName": branch,
            })
            reason = "Published as a pull request"
        except TaskError as error:
            reason = f"Published; {reviewer} startup failed: {error}. Retry publication to recover."
            logs.failure(f"{task['id']} {reviewer} startup failed", error)
        try:
            return self._record_attempt(task["id"], stage, branch, {"reason": reason})
        except (TaskError, OSError) as error:
            # A concurrent operation can hold the state lock. Publication is already
            # durable; the reviewer controls remain available even without this message.
            logs.failure(f"{task['id']} could not record reviewer startup result", error)
            return {**published, "reason": reason}

    def retry_publish(self, task_id: str, stage: str):
        if stage not in ("refine", "implement"):
            raise TaskError(404, "Unknown publish stage")
        snapshot = task_state.load_state(self.state_file)
        task = next((item for item in self.tracker()["tasks"] if item["id"] == task_id), None)
        attempts = snapshot["tasks"].get(task_id, {}).get("stages", {}).get(stage, [])
        attempt = attempts[-1] if attempts else None
        if not task or not attempt or attempt.get("status") not in ("failed", "running", "published"):
            raise TaskError(409, "This stage has no finished publication to retry")
        if not attempt.get("branch"):
            raise TaskError(409, "This submission predates stage branches and cannot be published")
        return self._publish_attempt(task, stage, attempt)

    def start_sync(self, event=None, only=None):
        """Return promptly so proxy timeouts cannot interrupt the HTTP response."""
        if only is not None and not any(t["id"] == only for t in self.tracker()["tasks"]):
            raise TaskError(404, "Unknown task")
        with self._jobs_lock:
            active = next((job for job in self._jobs.values() if job["status"] == "running"), None)
            if active:
                # A scheduling pass coalesces into the running job, but a request to prepare
                # one named task cannot: folding it in would silently drop the selection.
                if only is not None:
                    raise TaskError(409, "A sync is already running; retry when it finishes")
                self._resync_requested = True
                return dict(active)
            job_id = uuid.uuid4().hex
            job = {"id": job_id, "status": "running"}
            # Bound retained results; task reservations themselves live on disk.
            if len(self._jobs) >= 32:
                self._jobs.pop(next(iter(self._jobs)))
            self._jobs[job_id] = job
        threading.Thread(target=self._run_sync, args=(job_id, event, only), daemon=True).start()
        return {"id": job_id, "status": "running"}

    def _run_sync(self, job_id, event, only=None):
        try:
            while True:
                result = {"status": "succeeded", "result": self.sync(event, only)}
                with self._jobs_lock:
                    if self._resync_requested:
                        # A merge landed mid-pass; finish as a full scheduling pass.
                        self._resync_requested = False
                        event, only = None, None
                        continue
                    self._jobs[job_id].update(result)
                    return
        except TaskError as error:
            result = {"status": "failed", "error": str(error), **error.details}
        except (OSError, subprocess.SubprocessError) as error:
            result = {"status": "failed", "error": failure_message(error)}
        except Exception:
            logs.unexpected("Unexpected sync failure")
            result = {"status": "failed", "error": "Sync failed unexpectedly; check the tracker and panel configuration."}
        with self._jobs_lock:
            self._resync_requested = False
            self._jobs[job_id].update(result)

    def sync_status(self, job_id):
        with self._jobs_lock:
            if job_id not in self._jobs:
                raise TaskError(404, "Sync status is unavailable after a restart; retry Sync main.")
            return dict(self._jobs[job_id])

    @contextmanager
    def locked(self):
        try:
            lock = task_state.acquire_lock(self.state_file)
        except RuntimeError as error:
            raise TaskError(409, "Another control-panel operation is running; retry shortly") from error
        try:
            yield
        finally:
            lock.close()

    def tracker(self):
        if not self.tracker_path.exists():
            return {"tasks": []}
        return json.loads(self.tracker_path.read_text())

    def snapshot(self):
        return {"tracker": self.tracker(), "state": task_state.load_state(self.state_file)}

    def requested(self, task_id: str, effective, done, active):
        """Admit one named task, applying the rules the scheduling pass applies to a batch.

        Preparation is idempotent, so a task already holding a lease is allowed through to
        retry its branch work; it is only refused a slot it does not already occupy.
        """
        task = next((t for t in effective["tasks"] if t["id"] == task_id), None)
        if task is None:
            raise TaskError(404, "Unknown task")
        if task["status"] not in ("pending", "in_progress"):
            raise TaskError(409, f"{task_id} is {task['status']} and cannot be prepared")
        unmet = sorted(set(task["depends_on"]) - done)
        if unmet:
            raise TaskError(409, f"{task_id} waits on {', '.join(unmet)}")
        if task["status"] != "in_progress" and active >= self.capacity:
            raise TaskError(409, f"All {self.capacity} scheduler slots are in flight; "
                                 f"expire a lease before preparing {task_id}")
        return [task]

    def track_pull_requests(self, state: dict[str, Any]) -> None:
        """Record the pull request into main for each prepared task, until one has merged.

        A merged pull request is final, so it is not asked about again. One task's lookup
        failing must not stop the pass, and run() has already logged why.
        """
        for task_id, record in state["tasks"].items():
            if not record.get("prepared") or record.get("pull_request_state") == "MERGED":
                continue
            try:
                self.look_up_pull_request(task_id, record)
            except (OSError, subprocess.SubprocessError, ValueError):
                continue

    def look_up_pull_request(self, task_id: str, record: dict[str, Any]) -> None:
        found = repository.task_pull_request(self.clone, task_id)
        if found:
            record.update(pull_request=found["url"], pull_request_state=found["state"])
        else:
            record.pop("pull_request", None)
            record.pop("pull_request_state", None)

    def create_pull_request(self, task_id: str, force: bool = False):
        """Open the task branch's pull request into main, unless one is already open.

        Forcing skips that check and asks GitHub anyway, which refuses a second open pull
        request for the same branches, so a forced call only succeeds once the first is closed.
        """
        with self.locked():
            state = task_state.load_state(self.state_file)
            task = next((t for t in self.tracker()["tasks"] if t["id"] == task_id), None)
            if task is None:
                raise TaskError(404, "Unknown task")
            record = state["tasks"].get(task_id)
            if not record or not record.get("prepared") or task["status"] == "completed":
                raise TaskError(409, f"{task_id} must be prepared and incomplete to open a pull request")
            try:
                if not force:
                    self.look_up_pull_request(task_id, record)
                created = force or record.get("pull_request_state") != "OPEN"
                if created:
                    url = repository.create_task_pull_request(self.clone, task_id, task["title"])
                    record.update(pull_request=url, pull_request_state="OPEN")
            except (OSError, subprocess.SubprocessError, ValueError) as error:
                raise TaskError(502, "GitHub did not create the pull request; check that the "
                                "GitHub App is installed on this repository with Contents and "
                                "Pull requests write permission, that the branch has commits "
                                "ahead of main, and that none is already open for it; "
                                "the panel log has GitHub's reply") from error
            task_state.write_json(self.state_file, state)
            return {"task": task_id, "pull_request": record["pull_request"],
                    "pull_request_state": record["pull_request_state"], "created": created}

    def refresh_pull_request(self, task_id: str):
        """Look up one task's pull request now, ignoring a merged one already recorded.

        Unlike a sync this touches no other task and no branch, so it answers directly.
        """
        with self.locked():
            state = task_state.load_state(self.state_file)
            if not any(t["id"] == task_id for t in self.tracker()["tasks"]):
                raise TaskError(404, "Unknown task")
            record = state["tasks"].get(task_id)
            if not record or not record.get("prepared"):
                raise TaskError(409, f"Prepare {task_id} before looking for its pull request")
            try:
                self.look_up_pull_request(task_id, record)
            except (OSError, subprocess.SubprocessError, ValueError) as error:
                raise TaskError(502, "GitHub did not answer the pull request lookup; check the "
                                "control panel's GitHub App installation and retry") from error
            task_state.write_json(self.state_file, state)
            return {"task": task_id, "pull_request": record.get("pull_request"),
                    "pull_request_state": record.get("pull_request_state")}

    def rebase(self, task_id: str):
        """Rebase the task branch onto main, carrying its open pull requests along with it.

        A moved tip reopens every stage at the new revision, as any other push would; no
        stage record is touched.
        """
        with self.locked():
            state = task_state.load_state(self.state_file)
            self.task(task_id, state)
            try:
                pulls = repository.task_pull_requests(self.clone, task_id)
            except (OSError, subprocess.SubprocessError, ValueError) as error:
                raise TaskError(502, "GitHub did not list the pull requests into the task "
                                "branch; check the control panel's GitHub App installation "
                                "and retry") from error
            forks = [pull["url"] for pull in pulls if pull.get("isCrossRepository")]
            if forks:
                raise TaskError(409, f"{task_id} has open pull requests from forks the panel "
                                     "cannot rebase: " + ", ".join(forks), pull_requests=pulls)
            try:
                result = repository.rebase_task_branch(self.clone, "origin", task_id, pulls)
            except repository.RebaseConflict as error:
                raise TaskError(409, f"{task_id} was not rebased: {error}. Nothing was "
                                     "pushed.") from error
            except (OSError, subprocess.SubprocessError) as error:
                raise TaskError(502, f"{task_id} was not rebased; a branch may have moved "
                                     "meanwhile, so retry. " + failure_message(error)) from error
            if result is None:
                return {"task": task_id, "rebased": False}
            logs.output(f"rebased task/{task_id} onto {result['main_commit'][:12]}",
                        ", ".join(pull["url"] for pull in result["propagated"]) or "no pull requests")
            return {"task": task_id, "rebased": True, **result}

    def sync(self, event: dict[str, Any] | None = None, only: str | None = None):
        if event is not None:
            pull = event.get("pull_request")
            if (event.get("action") != "closed" or not isinstance(pull, dict)
                    or not pull.get("merged_at") or not isinstance(pull.get("base"), dict)
                    or pull["base"].get("ref") != "main"):
                return {"ignored": True, "reason": "Only merges into main trigger scheduling"}
        with self.locked():
            try:
                tracker, base = repository.pull_main(self.clone)
            except repository.CheckoutConflict as error:
                raise TaskError(409, str(error)) from error
            state = task_state.load_state(self.state_file)
            task_state.retire_completed(tracker, state)
            self.track_pull_requests(state)
            task_state.write_json(self.tracker_path, tracker)
            task_state.write_json(self.state_file, state)
            effective = task_state.effective_tracker(tracker, state)
            done = {t["id"] for t in tracker["tasks"] if t["status"] == "completed"}
            active = sum(t["status"] == "in_progress" for t in effective["tasks"])
            if only is not None:
                # Preparing one named task stands alone: an unrelated task's failure
                # must not fail the request the operator actually made.
                pending, selected = [], self.requested(only, effective, done, active)
            else:
                available = [t for t in effective["tasks"]
                             if t["status"] == "pending" and set(t["depends_on"]) <= done]
                selected = available[:max(0, self.capacity - active)]
                # Retry incomplete preparation before claiming more work. The reservation
                # survives process death and branch helpers safely reuse an existing branch.
                pending = [t for t in effective["tasks"] if t["status"] == "in_progress"
                           and not state["tasks"].get(t["id"], {}).get("prepared")]
            prepared = []
            for task in pending + selected:
                record = state["tasks"].setdefault(task["id"], {})
                record.update(status="in_progress", expired=False, branch=repository.task_branch(task["id"]),
                              owner="control-panel", updated_at=datetime.now(UTC).isoformat())
                task_state.write_json(self.state_file, state)
                try:
                    repository.ensure_task_branch(self.clone, "origin", "main", task["id"], base_commit=base)
                    repository.push_opening_commit(self.clone, "origin", task["id"])
                except (OSError, subprocess.SubprocessError, ValueError) as error:
                    record["prepare_error"] = failure_message(error)
                    task_state.write_json(self.state_file, state)
                    raise TaskError(502, f"Main refreshed, but {task['id']} could not be prepared. "
                                    + record["prepare_error"], prepared=prepared) from error
                record.pop("prepare_error", None)
                record["prepared"] = True
                task_state.write_json(self.state_file, state)
                prepared.append(task["id"])
            logs.output(f"sync at {base[:12]} prepared", ", ".join(prepared) or "nothing")
            return {"prepared": prepared, "main_commit": base}

    def task(self, task_id: str, state):
        task = next((t for t in self.tracker()["tasks"] if t["id"] == task_id), None)
        if task is None:
            raise TaskError(404, "Unknown task")
        record = state["tasks"].get(task_id, {})
        if task["status"] == "completed" or record.get("expired") or record.get("status") != "in_progress" or not record.get("prepared"):
            raise TaskError(409, "Sync and prepare an available task before choosing a stage")
        return task, record

    def expire(self, task_id: str):
        """Release a reservation, delete its branch, and expire its stage submissions.

        The next preparation starts the task afresh from main rather than reclaiming
        whatever the expired attempt left on the branch. The submissions are marked rather
        than deleted, so their conversations stay reachable.
        """
        with self.locked():
            state = task_state.load_state(self.state_file)
            task = next((t for t in self.tracker()["tasks"] if t["id"] == task_id), None)
            if task is None:
                raise TaskError(404, "Unknown task")
            record = state["tasks"].get(task_id)
            if not record or task["status"] == "completed" or record.get("status") == "completed":
                raise TaskError(409, "This task has no active local reservation to expire")
            try:
                repository.delete_stage_branches(self.clone, "origin", task_id)
                repository.delete_task_branch(self.clone, "origin", task_id)
            except (OSError, subprocess.SubprocessError) as error:
                raise TaskError(502, f"{task_id} was not expired: its branch could not be deleted. "
                                + failure_message(error)) from error
            now = datetime.now(UTC).isoformat()
            # Every submission ran against the deleted branch, so none stands any more.
            for attempts in record.get("stages", {}).values():
                for attempt in attempts:
                    if attempt["status"] != "expired":
                        attempt.update(status="expired", updated_at=now)
            record.pop("pull_request", None)
            record.pop("pull_request_state", None)
            record.update(expired=True, prepared=False, owner=None, updated_at=now)
            task_state.write_json(self.state_file, state)
            return {"expired": task_id}

    def expire_stage(self, task_id: str, stage: str):
        """Override the idempotence head grants, so the stage can be sent again unchanged.

        A moved branch tip releases a stage on its own; this releases one whose tip has not
        moved. The attempt is marked rather than deleted, because it carries the only link to
        the conversation it opened. It needs no lease: a record can outlive the
        reservation that created it, and clearing one is bookkeeping rather than scheduling.

        An audit is scoped to a pull request's head rather than the task branch's, and the
        request names no pull request, so expiring audit retires its newest submission.
        """
        if stage not in ("refine", "implement", "review-refinement", "audit"):
            raise TaskError(404, "Unknown stage")
        with self.locked():
            state = task_state.load_state(self.state_file)
            if not any(t["id"] == task_id for t in self.tracker()["tasks"]):
                raise TaskError(404, "Unknown task")
            attempts = state["tasks"].get(task_id, {}).get("stages", {}).get(stage, [])
            if not attempts:
                raise TaskError(409, f"{task_id} has no recorded {stage} submission to expire")
            head = (attempts[-1]["head"] if stage in ("review-refinement", "audit")
                    else repository.task_head(self.clone, task_id))
            latest = task_state.live_attempt(attempts, head)
            if latest is None:
                raise TaskError(409, f"The {stage} stage of {task_id} has no live submission at "
                                     "its current revision, so it can already be submitted")
            latest.update(status="expired", updated_at=datetime.now(UTC).isoformat())
            task_state.write_json(self.state_file, state)
            return {"expired": task_id, "stage": stage, "head": head}

    def push_stage_branch(self, state: dict[str, Any], attempt: dict[str, Any], stage: str,
                          task_id: str, number: int, head: str) -> str:
        """Push the attempt's stage branch, and return the name it landed on.

        The number was chosen from what origin listed a moment ago, so a branch can still be
        there by the time of the push. The attempt then takes the next number and the record
        is saved before the push is tried again, as it was before the first. Each pass raises
        the number past a branch origin has, so this ends.
        """
        while True:
            try:
                repository.create_stage_branch(self.clone, "origin", attempt["branch"], head)
                return attempt["branch"]
            except repository.StageBranchExists:
                number += 1
                attempt["branch"] = repository.stage_branch(stage, task_id, number)
                task_state.write_json(self.state_file, state)

    def stage(self, task_id: str, stage: str, pr_number: int | None = None):
        if stage == "review-refinement":
            state = task_state.load_state(self.state_file)
            task, _ = self.task(task_id, state)
            pull = self._select_reviewer_pull(task_id, stage, pr_number)
            return self._start_reviewer(task, stage, pull)
        if stage not in ("refine", "implement", "audit"):
            raise TaskError(404, "Unknown stage")
        with self.locked():
            state = task_state.load_state(self.state_file)
            task, record = self.task(task_id, state)
            template = prompts.load(stage)
            fields = {key: task[key] for key in ("id", "title", "brief")}
            # The audited revision is the pull request's head, not the task branch's.
            pull = None
            if stage == "audit":
                if not (self.audit_routine_url and self.audit_routine_token):
                    raise TaskError(503, "Set CLAUDE_AUDIT_ROUTINE_URL and CLAUDE_AUDIT_ROUTINE_TOKEN on the control panel")
                pull = self._select_reviewer_pull(task_id, stage, pr_number)
                fields.update(pr_url=pull["url"], head=pull["headRefOid"],
                              branch=pull.get("headRefName", ""))
                head, service = pull["headRefOid"], "the Claude routine"
            else:
                if not self.environment:
                    raise TaskError(503, "Set CODEX_ENV_ID on the control panel")
                head, service = repository.task_head(self.clone, task_id), "Codex"
            attempts = record.setdefault("stages", {}).setdefault(stage, [])
            # Idempotence is scoped to the revision: the newest attempt against this one
            # decides, and a head that has moved on leaves nothing in the way.
            latest = task_state.live_attempt(attempts, head)
            if latest and latest["status"] == "submitted":
                return {**latest, "stage": stage, "reused": True}
            if latest:
                raise TaskError(409, "The previous submission has an uncertain outcome; "
                                f"check {service}, then expire the {stage} stage to submit again")
            branch = repository.task_branch(task_id)
            if stage != "audit":
                # Not len(attempts): a record can be lost, and a branch can land unrecorded.
                try:
                    number = repository.next_stage_number(
                        self.clone, "origin", stage, task_id, (a.get("branch") for a in attempts))
                except (OSError, ValueError, subprocess.SubprocessError) as error:
                    raise TaskError(502, f"{task_id} could not read its {stage} stage branches "
                                    "from origin; no Codex task was submitted") from error
                branch = repository.stage_branch(stage, task_id, number)
                fields.update(branch=branch)
            prompt = template.substitute(fields)
            attempts.append({"status": "submitting", "head": head,
                             "updated_at": datetime.now(UTC).isoformat()})
            if stage != "audit":
                attempts[-1].update(branch=branch, base=head)
            if pull:
                attempts[-1]["pull_request"] = pull["url"]
            task_state.write_json(self.state_file, state)
            try:
                if pull:
                    url = claude.fire(self.audit_routine_url, self.audit_routine_token, prompt)
                else:
                    try:
                        taken = self.push_stage_branch(state, attempts[-1], stage, task_id, number, head)
                    except (OSError, ValueError, subprocess.SubprocessError) as error:
                        # Nothing was sent, but a push that errored may still have landed, so the
                        # record stays to keep its number taken. It is set aside rather than live:
                        # no conversation is waiting on it, and the next launch need not clear it.
                        attempts[-1].update(status="expired", failure="push",
                                            updated_at=datetime.now(UTC).isoformat())
                        task_state.write_json(self.state_file, state)
                        raise TaskError(502, f"{task_id} could not create and push its {stage} "
                                        "stage branch; no Codex task was submitted. The branch "
                                        "may have reached origin, so launching again takes the "
                                        "next number") from error
                    if taken != branch:
                        # The agent is told which branch to commit to, and the number moved.
                        branch = taken
                        prompt = template.substitute({**fields, "branch": branch})
                    url = codex.submit(self.clone, self.environment, branch, prompt)
            except claude.RoutineError as error:
                # The routine answered with a refusal, so nothing started.
                attempts.pop()
                task_state.write_json(self.state_file, state)
                raise TaskError(502, str(error)) from error
            except (OSError, ValueError, subprocess.SubprocessError) as error:
                # Preserve the attempt: a transport failure may happen after acceptance.
                raise TaskError(502, f"Submission to {service} failed; check {service}, then expire the "
                                f"{stage} stage to submit again") from error
            attempts[-1].update(status="submitted", task_url=url)
            record.update(task_url=url, updated_at=datetime.now(UTC).isoformat())
            task_state.write_json(self.state_file, state)
            return {**attempts[-1], "stage": stage}

    def _select_reviewer_pull(self, task_id, stage, pr_number):
        source = "refine" if stage == "review-refinement" else "implement"
        pulls = [
            p for p in repository.task_pull_requests(self.clone, task_id)
            if not p.get("isCrossRepository")
            and repository.stage_branch_number(source, task_id, p.get("headRefName")) is not None
        ]
        candidates = [p for p in pulls if pr_number is None or p["number"] == pr_number]
        if len(candidates) != 1:
            label = "refinement" if source == "refine" else "implementation"
            raise TaskError(409, f"Select one open {label} pull request into the task branch",
                            pull_requests=pulls)
        return candidates[0]

    def _start_reviewer(self, task: dict[str, Any], stage: str,
                        pull: dict[str, Any]) -> dict[str, Any]:
        """Start a reviewer for the exact pull request just recorded by publication."""
        if stage not in ("review-refinement", "audit"):
            raise TaskError(404, "Unknown reviewer stage")
        url = (self.review_refinement_routine_url if stage == "review-refinement"
               else self.audit_routine_url)
        token = (self.review_refinement_routine_token if stage == "review-refinement"
                 else self.audit_routine_token)
        setting = stage.upper().replace("-", "_")
        if not (url and token):
            raise TaskError(503, f"Set CLAUDE_{setting}_ROUTINE_URL and "
                            f"CLAUDE_{setting}_ROUTINE_TOKEN on the control panel")
        with self.locked():
            state = task_state.load_state(self.state_file)
            _, record = self.task(task["id"], state)
            attempts = record.setdefault("stages", {}).setdefault(stage, [])
            head = pull["headRefOid"]
            latest = task_state.live_attempt(attempts, head)
            if latest and latest["status"] == "submitted":
                return {**latest, "stage": stage, "reused": True}
            if latest:
                raise TaskError(409, "The previous submission has an uncertain outcome; check "
                                f"the Claude {stage} routine, then expire the {stage} stage")
            fields = {key: task[key] for key in ("id", "title", "brief")}
            fields.update(pr_url=pull["url"], head=head,
                          branch=pull.get("headRefName", ""))
            prompt = prompts.load(stage).substitute(fields)
            attempt = {"status": "submitting", "head": head, "branch": fields["branch"],
                       "pull_request": pull["url"],
                       "updated_at": datetime.now(UTC).isoformat()}
            attempts.append(attempt)
            task_state.write_json(self.state_file, state)
            try:
                session = claude.fire(url, token, prompt, routine=stage)
            except claude.RoutineError as error:
                attempts.pop()
                task_state.write_json(self.state_file, state)
                raise TaskError(502, str(error)) from error
            except (OSError, ValueError, subprocess.SubprocessError) as error:
                raise TaskError(502, f"Submission to the Claude {stage} routine failed; check "
                                f"that routine, then expire the {stage} stage") from error
            attempt.update(status="submitted", task_url=session)
            record.update(task_url=session, updated_at=datetime.now(UTC).isoformat())
            task_state.write_json(self.state_file, state)
            return {**attempt, "stage": stage}
