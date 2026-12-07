# P2-001: Plan Phase 2 increment 1: Capability-selected harness seam

**Phase:** 2 — First real vendor
**Shape:** planning
**Dependencies:** P0-002 (semantic: this derivation consumes the reviewed Phase 2 boundary, vendor decision, evidence limits, and concern ownership)

## Objective

Derive one complete implementation brief for Phase 2 increment 1 so the maintained operator surface identifies the selected fake or Codex profile and reports its declared input/output/login capabilities while the sandbox starts through one registered harness boundary. Reconcile that brief with the tracker, index, and Phase 0 and Phase 2 coverage.

## Scope

- Use `skills/derive-task/SKILL.md` against `docs/workplan/phase-2/README.md`, the implementation and briefs that actually provide Phase 1 child ownership/launch behavior at HEAD, and the design sources under **Traces to**.
- Derive exactly the capability-selected harness seam: stable descriptor, launch/input/output responsibilities, explicit fake/Codex selection, composition-root registration, fake implementation/parity, truthful Codex unavailable/not-authenticated readiness, and the pipe-based `codex app-server` launch contract.
- Inspect the sandbox composition root and configuration, runner/child ownership, fake process, attach session contract and page, CLI, deployment profiles, and their tests and scenarios. Recheck Stage 0 behavior rather than treating this plan as evidence that it exists.
- Give the derived implementation task semantic or contract edges to every implementation brief whose behavior or surface it consumes. A pending consumed brief is still a dependency; do not implement its missing scope here.
- Preserve runnable/deployable fake operation, the standing scenario, loopback/single-user posture, content-free diagnostics, and the existing attach contract except for surfaces explicitly assigned to the implementation brief.

## Required constraints

Codex is the decided first vendor. The seam must be genuine: generic runner/application code contains no provider-specific branch, the sandbox composition root explicitly registers both implementations, and runtime configuration reaches each profile. The descriptor reports stable adapter identity/version, input/output modes, login modes, and capabilities without claiming successful login or exchange.

The fake remains a shipped, controllable profile through the same boundary; its private dialect is malleable and proves no Codex compatibility. Codex integration is based on the supported `app-server` stdio JSONL protocol and sanitized fixtures. No live account is required in CI, and no credentials or prompt/output content enter diagnostics or fixtures.

Codex `app-server` supplies no evidence that resize, raw mode, or TTY detection is required, so roadmap D5 remains untriggered and no PTY is introduced. Capability reporting must distinguish source-supported declarations, unavailable CLI, unauthenticated readiness, and observed runtime state.

## Non-goals

- Completing Codex login, sending product input to Codex, decoding a real Codex turn, or interpreting harness exit; later Phase 2 increments own these outcomes.
- Structured/multiple views or ordinal resume (roadmap Stage 2), intentional stop/retry/lifecycle (Stage 4), scoped credentials/isolation/escalation/orphan recovery (Stage 5), or a second vendor/workflows (Stage 6).
- An implementation in this planning task, more than one implementation brief, or reserved IDs for later implementation work.

## Planning outputs and handoff

Create one implementation brief at `docs/workplan/phase-2/<allocated-ID>-<slug>.md` and its pending tracker entry. Reconcile the workplan index and Phase 0/Phase 2 coverage, dependency reasons, write collisions, and contract collisions. The derived brief must own the descriptor/profile-selection surfaces it defines and name the existing launch/session/configuration surfaces it consumes; it must not redefine the later login, exchange, or exit meanings.

Complete `skills/phase-increment-handoff/SKILL.md` in this task, creating exactly one planning-shape task for the next uncovered Phase 2 increment. A different refiner then takes the derived implementation brief through `skills/refine-task/SKILL.md` against current HEAD.

## Write set

Forecast:

- `docs/workplan/phase-2/<allocated-ID>-<slug>.md` (the implementation brief).
- `docs/workplan/phase-2/<next-ID>-plan-<increment-slug>.md` (the next planning task).
- `docs/workplan/tasks.json` (both pending entries; preserve every existing status).
- `docs/workplan/README.md`, `docs/workplan/phase-0/README.md`, and `docs/workplan/phase-2/README.md` (coverage, graph, and collision reconciliation).

## Contract surfaces

This planning task changes no product contract. The derived brief is expected to own the harness descriptor and profile-selection/configuration contract it introduces and to consume the Phase 1 child launch boundary plus existing `/api/session` posture/child status and attach presentation. It must declare a `contract` edge wherever it extends another brief's surface. Login/readiness completion, Codex input/output mapping, and native/interpreted exit reporting remain owned by later increments and may not be prematurely fixed here.

## Demonstration

From the repository root, review the derived artifacts:

```sh
sed -n '1,260p' docs/workplan/phase-2/<allocated-ID>-<slug>.md
sed -n '1,260p' docs/workplan/phase-2/<next-ID>-plan-<increment-slug>.md
rg -n 'Capability-selected harness seam|P2-' docs/workplan/README.md docs/workplan/phase-0/README.md docs/workplan/phase-2/README.md
bash scripts/list-available-tasks.sh
```

Observe one bounded implementation brief, one next-increment planning task, matching real IDs/paths/dependencies in the tracker, and availability derived from the graph rather than from a runtime claim.

## Verification

- Independently review the derived brief against the Phase 2 row, HEAD, `skills/derive-task/SKILL.md`, and the workplan model; reject any claim that Stage 0, Codex availability, or login already works without current evidence.
- Validate the unchanged tracker schema, task IDs, brief paths, dependency reasons, coverage, and every `phase-increment-handoff` action. Confirm no later implementation ID is allocated.
- Run `git diff --check`, `python3 -m unittest discover -s test`, `make check`, and the repository gates required by `docs/testing.md`; report unavailable toolchains without claiming they passed.

## Acceptance criteria

- [ ] Exactly one implementation brief derives the decided increment boundary and assigns runtime registration, operator reachability, fake parity, and adversarial unavailable/unauthenticated cases.
- [ ] The brief distinguishes HEAD evidence from planned Stage 0 prerequisites and has justified edges to consumed briefs/contracts.
- [ ] Codex is fixed as the vendor, `app-server` pipes are fixed as the supported integration boundary, D5 remains untriggered on cited evidence, and the task author is left no vendor/PTY candidate choice.
- [ ] Owned descriptor/profile-selection contracts and consumed launch/session/presentation contracts are explicit; later login, exchange, and exit owners are not redefined.
- [ ] The brief requires fake and Codex configuration reachability while stating that fake parity does not prove vendor compatibility and live credentials are absent from CI.
- [ ] Tracker, index, Phase 0 and Phase 2 coverage agree; existing status fields and the tracker schema are unchanged.
- [ ] The handoff creates exactly one planning-shape task for the next increment with correct semantic dependencies, while all unproduced implementation briefs remain not yet derived and have no IDs.

## Deferrals

None within the planning operation. The next increment receives its planning task in this change; product concerns excluded above remain with their named roadmap stages or triggered decision.

## Traces to

`docs/workplan/phase-2/README.md` increment 1 and concern boundaries; `docs/roadmap.md` Stage 1 and D1/D5; `docs/contracts.md` §8–9; `docs/code-structure.md` §2–4; `docs/security.md` T02 and single-user posture; ADR-0003 (Proposed) and ADR-0005.
