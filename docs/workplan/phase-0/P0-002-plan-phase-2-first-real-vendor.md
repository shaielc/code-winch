# P0-002: Plan phase-2: first real vendor

**Phase:** 0 — Plan the implementation phases
**Shape:** planning
**Dependencies:** None

## Objective

Produce a decided `docs/workplan/phase-2/README.md` that partitions roadmap
Stage 1 into ordered, independently observable increments for one named real
vendor CLI while preserving the fake profile, and create the single
planning-shape Phase 2 task that derives the first increment.

## Scope

- Establish the source-supported baseline from `docs/state.md` and HEAD. At
  refinement, the sandbox composition root constructs only the attach server
  (`cmd/winch-sandbox/main.go`), the operator CLI exposes only `status`
  (`cmd/winch/main.go`), and no tracked `internal/adapters/harness/`, runner,
  vendor adapter, descriptor, codec, native-exit interpretation, provider login,
  or PTY implementation exists. The standalone `cmd/fake-harness` binary is a
  malleable fixture that the sandbox does not launch. Record these as current
  source observations, not as Stage 0 or runtime completion.
- Treat the decided Phase 1 design (`docs/workplan/phase-1/README.md`) as the
  planned starting capability: a loopback-only, manually started sandbox whose
  wrapper owns the fake, carries its raw input/output through the attach page,
  and retains one ordered exchange. Phase 1 implementation may still be
  incomplete when this planning artifact lands, so each Phase 2 increment must
  name the Phase 1 behavior it requires without claiming that behavior exists
  or adding an ordering-only task dependency.
- Resolve roadmap decision D1 in the phase artifact. Compare currently
  supported, documented CLI behavior for viable vendors, record the CLI/version
  and sanitized evidence used, and select exactly one vendor. The evidence must
  cover launch mode, input and output mode, authentication/login, exit results,
  and whether operation without an interactive terminal is supported; do not
  rely on repository contributor-tooling use of Codex or Claude as product
  evidence.
- Resolve D5 only from the selected CLI's documented behavior and a sanitized
  local probe where one is available. If the CLI requires TTY detection, raw
  mode, resize, or another terminal behavior, assign the minimum PTY concern to
  a Phase 2 increment and state the observed requirement. Otherwise record that
  pipes are the selected Stage 1 mode and leave PTY work owned by D5's existing
  trigger; do not add a precautionary PTY increment.
- Partition the Stage 1 outcome from the existing attach-page interaction
  inward. Give separate increments to independently observable changes rather
  than bundling the whole adapter: truthful vendor/profile selection at the
  surface, launch and login reachability, vendor output/input through the
  existing wrapper, capability description and native decoding where the
  selected CLI requires them, and native exit result plus documented
  harness-specific interpretation. Combine items only when the selected CLI
  makes a smaller increment unobservable, and state that reason in the phase
  artifact.
- Keep one adapter seam at the depth forced by the first real CLI. Assign one
  owner to descriptor/profile identity, launch construction, supported
  input/output/login capabilities, native-to-product decoding, and native exit
  interpretation. Plan explicit registration in the sandbox composition root
  and the minimum attach-page/operator path in the increment that first makes
  each behavior observable; do not introduce the control-plane run model or a
  generalized plugin system.
- Preserve the fake as a shipped, selectable profile using the same wrapper and
  attach behavior. Every increment that changes shared wrapper behavior must
  identify the matching fake-profile observation, while distinguishing fake
  fixture controls from evidence of vendor compatibility. Plan real-vendor
  checks as opt-in when they require an account, alongside account-free fake
  coverage suitable for repository gates.
- For login, plan only the selected vendor's documented single-user mechanism
  at the Stage 1 loopback posture. State where login happens and how success or
  failure is observed without recording credential material. Do not claim the
  scoped, short-lived credential injection or shared-deployment guarantees
  owned by roadmap Stage 5.
- Write the phase artifact in `skills/shared/phase-design.md` format, reconcile
  the Phase 2 row in `docs/workplan/README.md` and Phase 0 coverage, and mark
  implementation coverage **not yet derived**. Then complete
  `skills/phase-increment-handoff/SKILL.md`: allocate the next Phase 2 ID for
  exactly one planning-shape task that derives the lowest-order uncovered
  increment, give it a semantic dependency on P0-002 because it consumes this
  phase artifact, and reconcile its brief, tracker entry, index row, Phase 0
  row, and Phase 2 coverage. Allocate no implementation ID.

## Required constraints

The phase outcome is roadmap Stage 1: the Stage 0 exchange works against one
real vendor through the same sandbox wrapper and page, the fake remains a
supported profile, and a native exit result with its vendor-specific
interpretation is visible through the attach surface. Product behavior in this
planning artifact is predicted; the artifact must keep current source evidence,
planned Phase 1 prerequisites, and Phase 2 exit behavior visibly distinct.

Use `skills/create-phase/SKILL.md`, `skills/shared/phase-design.md`, and
`skills/shared/workplan-model.md` for the phase. The tracked P0-002 handoff also
uses `skills/phase-increment-handoff/SKILL.md`, whose planning task is part of
this task's artifact change. Preserve the frozen tracker schema, every existing
task status and metadata field, and Phase 0's decided stage boundaries.

`docs/contracts.md` §8 fixes the attach semantics, including separation of
native exit observation from run lifecycle; §9 makes the fake malleable.
`docs/code-structure.md` §4 describes the destination adapter contents but does
not require every listed abstraction in the first increment. ADR-0003 is
Proposed, so capability-based behavior needed by the selected CLI may be planned
without treating its illustrative Go signatures as existing or frozen code.

## Non-goals

- Implementing a vendor adapter, descriptor, codec, login, PTY, exit handling,
  fake-profile integration, or any other product behavior.
- Completing Stage 0/Phase 1 work or presenting its planned exchange as behavior
  observed at HEAD.
- A second vendor, generalized third-party plugin loading, or workflows
  (roadmap Stage 6).
- Structured conversation/tool/file projections or gap-free reconnect (roadmap
  Stage 2), control-plane run start/stop lifecycle (Stage 4), and scoped
  credential enforcement, stop escalation, or orphan recovery (Stage 5).
- Deriving an implementation brief or reserving an implementation ID. The one
  Phase 2 planning task created here owns derivation of the first increment.

## Planning outputs and handoff

Create `docs/workplan/phase-2/README.md` with the format's starting point,
concern boundaries, ordered increments, task coverage, and phase exit. It must
name the selected vendor and evidence, decide the pipe/PTY boundary, locate
login and native-exit interpretation, preserve fake parity, and identify the
lowest-order increment for derivation. Commands, fixture flags, wire formats,
file forecasts, and implementation mechanisms belong to later briefs unless a
selected vendor contract fixes them.

Update the plan index and Phase 0 coverage to point to that artifact. In the
same change, complete `skills/phase-increment-handoff/SKILL.md` and create the
single `docs/workplan/phase-2/<allocated-ID>-plan-<increment-slug>.md` task that
derives the first increment. Its tracker entry, dependency row, and all coverage
records must agree on its real ID, path, title, and semantic dependency on
P0-002. It must in turn require the next increment handoff, leaving all
implementation briefs not yet derived and unnumbered.

## Write set

Forecast:

- `docs/workplan/phase-2/README.md` (new decided phase artifact).
- `docs/workplan/phase-2/<allocated-ID>-plan-<increment-slug>.md` (new planning
  task for the first increment).
- `docs/workplan/tasks.json` (one pending planning-task entry; no existing
  status or metadata changes).
- `docs/workplan/README.md` (Phase 2 artifact, dependency, graph, availability,
  coverage, and collision records).
- `docs/workplan/phase-0/README.md` (P0-002 design and handoff coverage).

A necessary correction to roadmap or product-contract meaning is a phase/task
boundary finding, not permission to edit the design set in this task.

## Contract surfaces

None. This planning task decides delivery boundaries and records the product
surfaces that later implementation briefs will own or consume; it changes no
product contract, wire schema, profile namespace, or port signature. Shared
tracker, index, and coverage files are write collisions rather than product
contract collisions.

## Demonstration

From the repository root after producing the artifact and handoff:

```sh
test -f docs/workplan/phase-2/README.md && sed -n '1,260p' docs/workplan/phase-2/README.md
python3 - <<'PYTHON'
import json
from pathlib import Path

tracker = json.loads(Path("docs/workplan/tasks.json").read_text())
tasks = [task for task in tracker["tasks"] if task["phase"] == 2]
assert len(tasks) == 1, tasks
task = tasks[0]
assert task["status"] == "pending" and task["depends_on"] == ["P0-002"], task
assert Path("docs/workplan", task["brief"]).is_file(), task
print(task["id"], task["title"], task["brief"], task["depends_on"])
PYTHON
rg -n '^\| 2 \||Plan Phase 2|P0-002|phase-2/' docs/workplan/README.md docs/workplan/phase-0/README.md docs/workplan/phase-2/README.md
bash scripts/list-available-tasks.sh
```

Observe one named vendor and its evidence, a decided pipes/PTY result, ordered
increments with one owner per concern, login and native-exit observations, and
fake parity in the Phase 2 artifact. Observe exactly one Phase 2 planning task,
whose real brief and pending tracker entry depend semantically on P0-002; the
index and both coverage tables name the same artifact and task. Availability
must follow tracker dependencies and must not be described as runtime progress.

## Verification

- Run the Demonstration commands and inspect the phase artifact for distinct
  current evidence, planned Phase 1 prerequisites, and predicted Phase 2 exit
  behavior; reject unsourced vendor behavior, credential-bearing evidence, or
  a missing native-exit interpretation.
- Validate `docs/workplan/tasks.json` against its unchanged schema, resolve
  every brief path and dependency ID, and confirm only the newly allocated
  Phase 2 planning entry was added while all pre-existing statuses and metadata
  remain byte-for-byte equivalent.
- Recompute the graph report required by
  `skills/phase-increment-handoff/SKILL.md` and reconcile its nodes, edges,
  critical path, layer widths, incomparable pairs, available tasks, write
  collisions, and contract collisions with `docs/workplan/README.md`.
- Run `git diff --check`. Repository-wide Go, web, and completion-script gates
  remain governed by `docs/testing.md`; this documentation-only planning task
  adds no duplicate runtime gate.

## Acceptance criteria

- [ ] `docs/workplan/phase-2/README.md` is reachable from the index and contains
  the phase-format sections, number-only Order cells, descriptive increment
  titles, one owner per included concern, and no candidate boundary delegated
  to a later task author.
- [ ] The artifact selects exactly one real vendor from documented, sanitized
  evidence that covers launch, I/O, login, exit, and terminal requirements; an
  unsupported claim or an undecided vendor fails artifact review.
- [ ] D5 ends in one explicit result: selected-CLI evidence places the minimum
  required terminal semantics in an owned increment, or the phase selects pipes
  and retains D5's trigger. A speculative PTY increment or an unexplained
  terminal assumption fails review.
- [ ] Ordered increments make the selected vendor reachable through the
  existing wrapper and attach surface, expose native exit result and
  vendor-specific interpretation separately from run lifecycle, and preserve a
  selectable fake profile with equivalent wrapper-level observations.
- [ ] The artifact labels HEAD observations, unimplemented Phase 1
  prerequisites, and predicted Phase 2 results separately; presenting a design
  or pending Phase 1 increment as implemented is a failure.
- [ ] Login is bounded to the documented single-user Stage 1 posture, exposes a
  content-free success/failure observation, and neither stores evidence secrets
  nor claims Stage 5 credential or shared-deployment enforcement.
- [ ] Excluded structured views/resume, lifecycle, enforcement, second-vendor,
  and workflow concerns remain with their cited roadmap stages, and the phase
  introduces no unnamed deferral or speculative task ID.
- [ ] Exactly one planning-shape Phase 2 task derives the lowest-order uncovered
  increment; its brief, pending tracker entry, index row, Phase 0 row, and Phase
  2 coverage agree on its allocated ID/path/title and semantic dependency on
  P0-002. No implementation brief or implementation ID is created.
- [ ] The frozen tracker schema and every pre-existing tracker status and
  metadata value remain unchanged, and the recomputed graph and availability
  report agree with the tracker.

## Deferrals

None. The new Phase 2 planning task is created as part of this task and owns
derivation of the first implementation brief; product implementation is outside
this planning task rather than deferred completion work within it.

## Traces to

`docs/workplan/phase-0/README.md` ordered increment 2; `docs/roadmap.md` §3
Stage 1 and §6 D1/D5; `docs/contracts.md` §8–9;
`docs/code-structure.md` §4; ADR-0003 (Proposed).
