# P0-002: Plan phase-2: first real vendor

**Phase:** 0 — Plan the implementation phases
**Shape:** planning
**Dependencies:** None

## Objective

Produce a reviewed `docs/workplan/phase-2/README.md` with decided ordered increments for roadmap Stage 1, and a single planning-shape task in Phase 2 that derives its first increment, created with `skills/phase-increment-handoff/SKILL.md`.

## Scope

- Establish the dispatch baseline from `cmd/winch-sandbox`, `cmd/fake-harness`, the attach transport and page, and the current Phase 1 design and coverage. Label source observations, runtime observations, and planned Phase 1 prerequisites separately: at refinement HEAD the sandbox reports child state but has no harness adapter/runner packages or Phase 2 directory, while most Stage 0 exchange increments remain underived. Phase 2 may plan against those prerequisites, but must name the Phase 1 increment or decided contract it consumes and must not report it as implemented.
- Resolve D1 by naming exactly one first vendor and recording dated, sanitized, source-linked evidence for the supported CLI version and the launch, login, input, output, exit, approval and resume behavior relevant to Stage 1. The evidence must be reproducible without committing credentials or transcript content. If evidence does not support a required behavior, make that limitation an explicit capability or phase prerequisite rather than asking a later task author to choose a different vendor.
- Resolve D5 only if that vendor's observed CLI behavior makes terminal semantics necessary. Record the triggering evidence and decide pipe versus PTY for this phase; otherwise retain D5's roadmap trigger and do not add speculative PTY work. A terminal choice is an adapter/process-I/O concern, not authorization for Stage 4 lifecycle or Stage 5 stop-escalation work.
- Partition Stage 1 into the smallest independently observable increments that take the existing single-session attach experience from the completed Stage 0 contract to the selected real CLI. Decide, rather than merely list, ownership of descriptor/capability reporting, validated configuration and launch, single-user login/setup, native input/output adaptation, fake parity, and native exit result plus interpretation. Keep raw attach records and runner-local ordinals owned by the Stage 0 boundary; the adapter maps vendor behavior without introducing canonical control-plane events.
- Give each increment its minimum composition-root wiring, maintained operator path, contract/fixture evidence, and truthful unsupported/error observation. Registration must remain explicit in `cmd/winch-sandbox`; forecast `internal/adapters/harness/<vendor>/` only when its first real implementation is assigned. Preserve the loopback sandbox, health/posture/status behavior, deployability, and the standing browser-to-fake scenario as inherited constraints.
- Retain the fake as a malleable shipped profile through the same product-facing boundary and require the standing scenario to run with it. Separately identify the opt-in real-vendor verification that proves the selected instance only; it must not require a live vendor account in CI or generalize one sanitized transcript into universal compatibility.
- Plan vendor login only to the single-user Stage 1 depth needed for the chosen CLI. Credentials and transcript content must not enter briefs, fixtures, logs, records, or repository state; credential references, scoped injection, shared-deployment enforcement, rotation and revocation remain Stage 5 concerns.

## Required constraints

No real adapter, descriptor, codec, native exit interpretation or PTY implementation exists at refinement HEAD: `git ls-files 'internal/adapters/harness/*' 'internal/runner/*' 'docs/workplan/phase-2/*'` produces no paths. `cmd/winch-sandbox/main.go` wires only the attach server, and the current Phase 1 coverage table leaves most exchange increments not yet derived. Stage 0 exchange is therefore a planned prerequisite, never an implemented baseline claim.

P0-002 has no tracker dependency. That is intentional: existing architecture, roadmap and HEAD are sufficient to design a future phase. Do not add an ordering-only edge to a Phase 1 implementation task. Instead, put each consumed Stage 0 capability in the phase increments' `Prerequisites` cells and require later derivation to add a dependency only when it consumes a concrete planning artifact or implementation contract under the workplan model.

Use `skills/create-phase/SKILL.md` as the phase-author operation, with `skills/shared/phase-design.md` and the workplan model. The required result is a decided phase artifact, an independent `audit-phase` review, the single planning-shape task from `skills/phase-increment-handoff/SKILL.md`, and consistent tracker/index/Phase 0 and phase coverage. The phase README contains outcomes and boundaries, not task-level commands, fixtures or file forecasts. Product behavior described there is predicted until implemented. Preserve Phase 0's decided boundaries, the frozen tracker schema and every existing task status field.

## Non-goals

Second vendor and cross-run workflows (Stage 6); structured projections and seamless resume (Stage 2); discovery/control plane (Stage 3); run creation, intentional stop, retry and attempt lifecycle (Stage 4); and scoped credential injection, stop escalation, orphan recovery and enforced isolation (Stage 5).

Do not redesign Stage 0 raw-record transport, persistence, input receipt/delivery, reader isolation or reload semantics. Phase 2 consumes the applicable decided Stage 0 boundary and adds vendor-specific adaptation. Do not make the fake binary's present flags, JSON-lines dialect, reply timing or signal behavior a vendor or product contract.

This task derives no implementation brief and allocates no implementation ID; the planning task it creates assigns that derivation. Product implementation and completion claims based only on a design remain excluded.

## Planning outputs and handoff

The phase author creates `docs/workplan/phase-2/README.md` using `skills/shared/phase-design.md`. It must:

1. cite the narrow source-supported baseline above and list incomplete Stage 0 behavior only as planned prerequisites with Phase 1 increment names, not speculative task IDs;
2. record the selected vendor and the evidence/disposition for D1 and D5;
3. assign each adapter, descriptor, login, I/O, exit, fake-parity and verification concern to exactly one ordered increment or named later roadmap stage;
4. state an observable change, inclusions, exclusions and actual consumed prerequisites for every increment, with number-only `Order` cells and descriptive titles;
5. mark all implementation coverage **not yet derived**, identify the lowest-order increment as the next handoff, and allocate no implementation IDs; and
6. define phase-exit observations that distinguish the fake standing scenario from the opt-in selected-vendor check and state what neither proves.

Update the Phase 2 row and dependency/collision report in `docs/workplan/README.md`, plus Plan Phase 2 coverage in `docs/workplan/phase-0/README.md`. No product protocol or substrate implementation is prescribed by this planning task.

A separate phase auditor uses `skills/audit-phase/SKILL.md` against the decided design commit. Resolve every blocking artifact finding before handoff; retain the report as review evidence rather than presenting phase creation as its own audit.

Handoff: after the audit is resolved, complete every action in `skills/phase-increment-handoff/SKILL.md` in this task. Allocate the next unused Phase 2 ID from the tracker and create exactly one planning-shape brief at `docs/workplan/phase-2/<allocated-ID>-plan-<increment-slug>.md` for the lowest-order uncovered increment. Its tracker entry is `pending` and has a **semantic dependency on P0-002**, because it consumes the reviewed Phase 2 design. Its brief must assign `derive-task`, not implementation, and must require the same handoff for the next uncovered increment. Recompute the graph and collision report from the resulting tracker; do not copy the pre-task counts from the current index.

## Write set

Forecast:

- `docs/workplan/phase-2/README.md` (new phase artifact).
- `docs/workplan/README.md` (phase 2 design row, the planning task's dependency row, affected coverage and graph/collision report).
- `docs/workplan/phase-0/README.md` (increment order 2, Plan Phase 2, design and planning-task coverage).
- `docs/workplan/phase-2/<allocated-ID>-plan-<increment-slug>.md` (the planning-shape task from `phase-increment-handoff`).
- `docs/workplan/tasks.json` (that task's pending entry and its semantic dependency on P0-002; preserve all existing task statuses and metadata).

No existing `tasks.json` status write is assigned. A design-set correction discovered to be necessary must be declared with its concrete file and contract before proceeding through Phase 0's phase-revision routing; do not silently broaden this forecast.

## Contract surfaces

None changed in product code or wire schemas. This task decides only phase-2's delivery boundaries; it consumes the cited design contracts. Shared tracker additions, index and Phase 0 coverage edits are write collisions, not product contract collisions. A proposed change to shared product meaning requires Phase 0 disposition and a reconciled graph before assignment.

## Demonstration

Before implementation, a reviewer runs from the repository root against the completed planning diff:

```sh
sed -n '1,240p' docs/workplan/phase-2/README.md
rg -n 'phase-2|P0-002|Plan Phase 2' docs/workplan/README.md docs/workplan/phase-0/README.md
python3 - <<'PY'
import json
from pathlib import Path

tracker = json.loads(Path("docs/workplan/tasks.json").read_text())
children = [task for task in tracker["tasks"] if task["phase"] == 2]
assert len(children) == 1, children
task = children[0]
assert task["status"] == "pending", task
assert task["depends_on"] == ["P0-002"], task
path = Path("docs/workplan") / task["brief"]
assert path.is_file(), path
print(task["id"], task["title"], path)
PY
bash scripts/list-available-tasks.sh
```

Expected artifact observations: the design names one first vendor and the sanitized evidence supporting that selection, records either the triggered PTY decision or the still-open D5 trigger, and assigns an observable native exit result plus interpretation while retaining fake parity. Baseline and predicted prerequisites are visibly distinct. Both index and Phase 0 locate the same design and its sole planning task. The script prints that task's real Phase 2 ID/title/path and proves its pending status and semantic dependency on P0-002; its brief names the phase's first increment while implementation coverage remains not yet derived. Availability reflects tracker dependencies, not a runtime milestone. The independent audit has no unresolved blocking finding.

## Verification

- Independent `audit-phase` review checks baseline and vendor evidence, D1/D5 disposition, increment partition, task fit, source links, evidence limits and exit observations; reject absent prerequisites presented as existing behavior or independently observable outcomes bundled without a rationale.
- `python3 -m jsonschema -i docs/workplan/tasks.json docs/workplan/tasks.schema.json` validates the unchanged tracker schema. Resolve every dependency ID and brief path; compare tracker, index, Phase 0 and phase coverage; run `bash scripts/list-available-tasks.sh`. Confirm every `phase-increment-handoff` action holds, the graph/collision report was recomputed, existing statuses are unchanged and no implementation ID was allocated.
- `git diff --check`, completion-script tests (`python3 -m unittest discover -s test`) and `make check` per AGENTS. Report unavailable toolchains explicitly; do not claim a Go/runtime gate passed when it did not run. No runtime capability is added by this task.

## Acceptance criteria

- [ ] The target artifact is reachable from the index, has every phase-format section, number-only `Order` values and descriptive `Increment` titles, and leaves no vendor, D5 disposition, increment boundary or concern owner for a task author to decide.
- [ ] The design identifies one first vendor with dated sanitized evidence covering relevant launch/login/input/output/exit/approval/resume behavior; it records either the evidenced pipe/PTY decision or D5's unchanged trigger.
- [ ] Descriptor/capability reporting, configuration and launch, single-user login, native I/O adaptation, fake parity, and native exit result plus interpretation each have one owner; independently observable properties are separate increments unless the artifact states why separation is not useful.
- [ ] Source evidence and planned prerequisites are labelled separately; injecting a missing prerequisite or a premature completion assertion yields an audit finding, not a pass.
- [ ] Every included concern has one owner, excluded roadmap concerns have their source destination, incomplete Stage 0 prerequisites name decided Phase 1 increments without speculative IDs, and every still-open deferred decision retains its explicit roadmap trigger.
- [ ] Phase exit separately specifies the fake standing scenario and an opt-in real-vendor observation, states the evidence limit of each, and requires no live provider account in CI or committed secret/content evidence.
- [ ] Independent phase audit has no unresolved blocking findings; index and Phase 0 match the reviewed artifact.
- [ ] Every `phase-increment-handoff` action holds: exactly one planning-shape task in Phase 2 derives the phase's first increment, with a semantic dependency on P0-002 and matching tracker, index, and Phase 0 and phase coverage. A missing task blocks completion.
- [ ] Unproduced implementation briefs are labelled not yet derived and have no speculative IDs.
- [ ] Existing runtime/source behavior, frozen tracker schema, and task status fields remain intact.

## Deferrals

None. Creating the planning task is part of completion. Implementation-brief derivation belongs to that task, while product implementation remains outside this planning task.

## Traces to

`docs/workplan/phase-0/README.md` ordered planning increment 2 (Plan Phase 2); docs/roadmap.md §3 Stage 1 and §6 D1/D5; docs/contracts.md §8–9; docs/code-structure.md §4; ADR-0003 (Proposed).

