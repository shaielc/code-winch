# Phase 2 — First real vendor

## Outcome and starting point

At phase exit, a single-user operator can select either the shipped fake profile
or an authenticated **OpenAI Codex CLI** profile, open the same sandbox attach
page, submit input, observe the selected harness's output, and see a terminal
harness exit reported as both its native process result and Codex-specific
interpretation. The choice resolves roadmap decision D1 for Stage 1. The Codex
integration uses the CLI's `app-server` stdio JSONL protocol: its upstream
protocol documents thread and turn operations, server notifications, and
account/API-key login flows. It is a supported integration surface rather than
screen-scraped terminal output. Sources: [roadmap Stage 1 and D1](../../roadmap.md),
[harness structure](../../code-structure.md#4-adding-a-harness), [attach and fake
contracts](../../contracts.md#8-sandbox-attach-contract), [Codex app-server
protocol](https://github.com/openai/codex/blob/main/codex-rs/app-server/README.md),
and [Codex authentication](https://developers.openai.com/codex/auth/).

The source-supported baseline is narrower. The sandbox composition root serves
health, session posture, and static assets but registers no runner or harness
adapter (`cmd/winch-sandbox/main.go`,
`internal/adapters/transport/attach/server.go`). The fake harness is a shipped,
separately runnable process with transcript, delay, failure, malformed-line, and
early-exit controls, but the sandbox does not launch it
(`cmd/fake-harness/main.go`, `deployments/Dockerfile`). The browser composer is
local-only (`web/src/attach/App.tsx`). There is no adapter descriptor, codec,
native exit interpretation, or PTY implementation (`docs/state.md`).

Phase 1 / roadmap Stage 0 is therefore a **planned prerequisite**, not an
implemented capability asserted here: the wrapper must first own a child,
provide launch/input/raw-output boundaries, retain the Stage 0 exchange, and
expose it through the attach page. Each Phase 2 task must recheck those surfaces
at dispatch and take dependencies on the implementation briefs that actually
provide what it consumes. This phase design was not runtime-verified and adds no
product behavior.

Codex `app-server` communicates through pipes and does not require terminal
resize, raw mode, or TTY detection. D5's trigger therefore does **not** occur;
PTY support remains deferred under roadmap D5. The sanitized evidence is the
public upstream protocol and authentication documentation above; no account,
token, prompt content, or live vendor transcript is recorded in this plan.

## Concern boundaries

| Concern | Owner |
|---|---|
| Stable harness descriptor, launch/input/output interfaces, explicit profile selection, and composition-root registration | Capability-selected harness seam |
| Codex `app-server` launch construction, protocol initialization, capability values, and single-user login/readiness without persisting secret material | Authenticated Codex profile |
| Codex input encoding and incremental output decoding behind the Stage 0 exchange, with sanitized fixtures | Codex exchange through the attach surface |
| Fake launch, input, output, failure controls, and unchanged standing scenario parity through the same interfaces | Each seam/exchange increment that changes the shared interface; fake remains a shipped profile under `docs/contracts.md` §9 |
| Native process result and Codex-specific terminal interpretation, visible separately from session child availability | Native and interpreted harness exit |
| PTY transport | Roadmap D5 if a future real harness requires resize, raw mode, or TTY detection; Codex `app-server` does not trigger it |
| Structured product records, a second projection, and ordinal resume | Roadmap Stage 2 / Phase 3 |
| Intentional stop, retry, attempts, and run lifecycle | Roadmap Stage 4 / Phase 5 |
| Scoped short-lived credential injection, shared-user authorization, enforced egress, escalation, and orphan recovery | Roadmap Stage 5 / Phase 6 |
| Second vendor and workflows | Roadmap Stage 6 / Phase 7 |

## Ordered increments

| Order | Increment | Observable change | Includes | Excludes | Prerequisites |
|---|---|---|---|---|---|
| 1 | Capability-selected harness seam | The maintained operator surface identifies the selected fake or Codex profile and reports its declared input/output/login capabilities while the sandbox starts through one registered harness boundary | Stable descriptor; launch/input/output responsibilities; explicit fake/Codex selection; composition-root wiring; fake implementation and parity; truthful unavailable/not-authenticated Codex readiness; pipe-based `app-server` launch contract | Decoding a real Codex turn; sending a product submission to Codex; exit interpretation; PTY; credential persistence or scoped injection | Existing posture/page; Phase 1 child ownership and launch boundary as implemented at dispatch |
| 2 | Authenticated Codex profile | A single-user operator completes the Codex-supported login flow through the maintained CLI and the same surface reports Codex ready without exposing credentials | Codex account or API-key login modes supported by `app-server`; operator login/status path; secret-free diagnostics; launch initialization and capability negotiation; fake remains selectable without vendor login | Product prompt delivery or output decoding; shared-user identity, authorization, vaulting, scoped short-lived injection, or egress enforcement | Capability-selected harness seam; locally installed supported Codex CLI; operator-supplied account or key |
| 3 | Codex exchange through the attach surface | With Codex selected and ready, a submission through the existing page produces incrementally decoded Codex output there; the unchanged exchange scenario also passes with the fake profile | Input encoding and output decoding tolerant of arbitrary byte boundaries; sanitized recorded fixtures; provider extensions remain namespaced; same attach input/output contract and page; fake parity | Structured multi-view records; resume; second vendor; exit reporting | Authenticated Codex profile; Phase 1 recorded/delivered input and live output/history surfaces actually present at dispatch |
| 4 | Native and interpreted harness exit | When either profile terminates, the attach surface independently shows the native process result and a documented profile-specific interpretation, and refuses later delivery as unavailable | Normal nonzero exit, signal/no-code result, launch/protocol failure distinctions; Codex and fake interpretation fixtures; content-free diagnostics; operator-visible exit observation | Intentional stop, retry, attempts, run lifecycle, escalation, or orphan recovery | Capability-selected harness seam and the Stage 0 child-status/input-availability contract; exchange is not a semantic prerequisite |

Increment 4 is independently observable and does not depend on a successful
Codex exchange merely because it is listed later. Its derivation should take
only the actual contract edges discovered at HEAD. Login is separated from
exchange because readiness without sending prompt content is a useful,
operator-visible result and keeps credentials out of exchange diagnostics.

## Task coverage

| Increment | Coverage |
|---|---|
| Capability-selected harness seam | [P2-001](P2-001-plan-capability-selected-harness-seam.md) assigns derivation; implementation brief **not yet derived** |
| Authenticated Codex profile | **Not yet derived** |
| Codex exchange through the attach surface | **Not yet derived** |
| Native and interpreted harness exit | **Not yet derived** |

P2-001 is the next increment. It allocates no implementation ID. Later
increments receive planning tasks one at a time through the phase-increment
handoff after the preceding derivation, without implying implementation
dependencies between adjacent rows.

## Phase exit

From the maintained CLI and loopback attach page, an operator selects the fake
and observes the standing exchange unchanged, then selects Codex, completes its
supported single-user login, submits input through the same page, and observes
incremental Codex output. A forced normal exit, nonzero exit, and signal/no-code
termination each expose the native result plus the selected adapter's documented
interpretation; later input is refused as unavailable. The surface continues to
state unenforced isolation honestly.

These observations establish one real adapter, its pipe-based protocol, and
fake parity only. They do not establish a provider-independent abstraction
against a second vendor, PTY behavior, structured/resumable records, lifecycle
control, shared-deployment credential enforcement, isolation, or workflows.
