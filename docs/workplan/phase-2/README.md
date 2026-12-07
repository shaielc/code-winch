# Phase 2: first real vendor

## Outcome and starting point

At phase exit, a person can use the existing single-sandbox attach page and
wrapper with **Claude Code** as the selected harness, complete a text exchange,
see its decoded live output, and see a final native exit result together with
the Claude-specific interpretation. The shipped fake profile passes the same
standing exchange and exit observations. This is roadmap Stage 1, not a run
lifecycle or a claim that one adapter proves a general multi-vendor design.

The current source-supported baseline is narrower. The sandbox composition root
serves health, session posture, child status and static assets, while the fake
binary is shipped separately; `docs/state.md` records that no real adapter,
descriptor, codec, native-exit interpretation, provider login, or PTY exists.
Phase 1 plans the missing Stage 0 ownership, output, retention and input path.
Those capabilities are planned prerequisites and must be rechecked at dispatch;
their phase design and completed planning tasks are not implementation evidence.

### Vendor and terminal decisions

**D1 is decided: Claude Code is the first vendor.** Its supported
non-interactive `claude -p` mode exits after a query, accepts `text` or
`stream-json` input, and provides newline-delimited `stream-json` output for
real-time consumption. Its CLI also reports authentication state, and the
single-user login path is `claude auth login`. These documented process
boundaries match the wrapper's launch/input/output needs without making the
fake's private dialect a product contract. Evidence is the official
[CLI reference](https://code.claude.com/docs/en/cli-reference),
[programmatic-use guide](https://code.claude.com/docs/en/headless), and
[authentication guide](https://code.claude.com/docs/en/authentication), read on
2026-12-07. No live account or unsanitized vendor transcript was used.

**D5 is decided for this adapter: ordinary pipes suffice.** The supported
programmatic path explicitly reads standard input and emits `stream-json` on
standard output; no resize, raw mode, or TTY-detection requirement appears in
that path. The adapter therefore advertises structured text input/output and no
terminal-byte or resize capability. A future adapter that requires terminal
semantics must revisit D5 rather than silently adding a PTY here.

Login is a user-performed prerequisite checked without exposing credential
material. The wrapper may report that Claude Code is unavailable or not logged
in and point to the vendor-owned login command; it does not collect, persist, or
broker credentials. Scoped credential injection and enforcement remain Stage 5.

## Concern boundaries

| Concern | Owner |
|---|---|
| Selected harness identity, capability descriptor, login readiness, and explicit fake/Claude profile selection | Increment 1 — Harness profile and capability seam |
| Claude launch construction, streaming input/output codec, and the same wrapper/page exchange | Increment 2 — Claude Code exchange |
| Native process result, Claude-specific interpretation, and fake-parity exit observation | Increment 3 — Native harness exit reporting |
| Stage 0 child ownership, raw live output, retained records, text submission/delivery, and reader/output hardening | Phase 1 — sandbox exchange; required runtime behavior, not supplied by this design |
| Structured message/tool/file-change records, multiple projections, and gap-free ordinal resume | Roadmap Stage 2 / Phase 3 |
| Intentional stop and run lifecycle | Roadmap Stage 4 / Phase 5 |
| Stop escalation, orphan recovery, and scoped credential enforcement | Roadmap Stage 5 / Phase 6 |
| Second vendor and workflows | Roadmap Stage 6 / Phase 7 |

## Ordered increments

| Order | Increment | Observable change | Includes | Excludes | Prerequisites |
|---|---|---|---|---|---|
| 1 | Harness profile and capability seam | The maintained page and CLI identify the selected `fake` or `claude-code` profile and truthfully report its input/output capabilities and login readiness before attempting an exchange. | A genuine driver/codec boundary registered in the sandbox composition root; stable descriptor identity/version; explicit profile selection; fake and Claude descriptors; content-free authentication readiness/refusal and the user-owned `claude auth login` path. | Starting Claude Code; decoding vendor output; accepting vendor input; native exit reporting; credential storage or scoped injection. | Existing attach page, CLI, configuration layering and posture/status surface at HEAD; recheck Phase 1 contract changes before derivation. |
| 2 | Claude Code exchange | With a logged-in single-user profile, a person submits text through the same wrapper/page and sees Claude Code's decoded live response; the standing exchange also passes with the fake profile. | Non-interactive pipe launch; `stream-json` text input and incremental output codec across arbitrary byte boundaries; vendor extension preservation; explicit unsupported terminal-byte/resize capabilities; sanitized fixtures and fake-parity contract/e2e coverage. | Native exit presentation or interpretation; PTY/resize/raw terminal mode; structured projections beyond the Stage 0 surface; retries, stop controls, second vendor. | Increment 1 descriptor and selection contract; implemented Phase 1 child ownership, retained-before-publish exchange and input-delivery path, reverified at dispatch. |
| 3 | Native harness exit reporting | After either harness terminates, the page and CLI show its native process result and a documented profile-specific interpretation, and further input is refused as unavailable. | Normal and nonzero native results; Claude result-message/process-exit reconciliation; fake equivalents; content-free diagnostics; independently observable exit contract through the attach surface. | Run states, retry/new attempt, intentional stop, escalation, orphan recovery, canonical control-plane events. | Increment 1 descriptor contract and increment 2 launched exchange; Phase 1 unavailable-child input refusal. |

The descriptor is separated from execution because truthful selected-profile and
readiness reporting is useful before an account is available and establishes
the seam both runtime profiles consume. Exit reporting is separate because an
exchange can succeed before the child terminates, while interpreting termination
is independently observable and must not be mistaken for run lifecycle.

## Task coverage

| Increment | Coverage |
|---|---|
| Harness profile and capability seam | [P2-001](P2-001-plan-harness-profile-capability-seam.md) assigns implementation-brief derivation; the implementation brief is **not yet derived**. |
| Claude Code exchange | **Not yet derived**. |
| Native harness exit reporting | **Not yet derived**. |

The next increment for handoff is **Harness profile and capability seam**. No
implementation ID is allocated by this design.

## Phase exit

A logged-in operator selects `claude-code`, uses the maintained page and CLI to
exchange text with the real CLI, observes incrementally decoded output, and then
observes the native exit result and its Claude-specific interpretation. The
same observations pass under the shipped fake profile, including controlled
failure. The page states the selected profile and advertised capabilities, and
input after exit is visibly refused.

This proves one real process adapter, its selected pipe protocol, and fake
parity. It does not prove PTY support, a second adapter, portable abstractions
for every vendor, secure shared credential brokerage, run lifecycle, stop
guarantees, or Stage 2 structured/resumable views.
