# P2-001: Plan Phase 2 increment 1: harness profile and capability seam

**Phase:** 2 — First real vendor
**Shape:** planning
**Dependencies:** P0-002 (semantic: consumes the reviewed Phase 2 vendor,
terminal, boundary, and concern-ownership decisions)

## Objective

Produce one complete implementation brief for Phase 2 increment 1, **Harness
profile and capability seam**, and reconcile it with the tracker, index, Phase 0
coverage, and Phase 2 coverage. The derived task makes the maintained page and
CLI identify the selected `fake` or `claude-code` profile and truthfully report
capabilities and login readiness without starting Claude Code.

## Scope

Use `skills/derive-task/SKILL.md` against `docs/workplan/phase-2/README.md`, the
current Phase 1 briefs and HEAD. Derive exactly increment 1. Inspect the sandbox
composition/configuration, attach session contract and page, `winch` CLI, fake
harness packaging, standing scenarios, and the harness guidance in
`docs/code-structure.md` §4. Recheck actual Phase 1 source rather than treating
planned Stage 0 behavior as implemented.

The implementation brief must introduce a runtime-selected driver/codec seam
with descriptors for both shipped profiles, but only the descriptor and
selection/readiness behavior is reachable in this increment. It must make the
selected identity, adapter version, supported text input and structured output,
and unsupported terminal bytes/resize observable through maintained operator
surfaces. It must define a content-free readiness refusal and direct a
single-user to the vendor-owned `claude auth login` flow without collecting or
persisting credentials.

If dispatch finds that Phase 1 changed the attach session or configuration
surface, consume its implemented contract and assign the appropriate contract
edge to the derived implementation task. If no truthful seam can be registered
without launching a process, return the boundary through
`skills/revise-phase/SKILL.md`; do not absorb increment 2.

## Required constraints

- Claude Code remains the decided first vendor. Its non-interactive pipe path
  supports `stream-json`; this increment does not launch or decode it.
- D5 is decided as pipes with text/structured modes and no PTY, resize, raw
  mode, or terminal-byte capability for this adapter.
- The fake remains a shipped, explicitly selectable profile. Its descriptor
  exercises the seam but does not prove vendor compatibility.
- Login readiness is not authorization, credential brokerage, or Stage 5
  scoped-secret enforcement. Content and credentials stay out of diagnostics.
- Preserve the runnable/deployable loopback sandbox, posture disclosure,
  existing composer and Phase 1 behavior, and standing fake scenario.
- Separate current source evidence from predicted post-implementation results.

## Non-goals

No Claude process launch, input encoding, output decoding, live real-vendor
exchange, native exit interpretation, PTY, structured Stage 2 views, run
lifecycle, stop controls, second vendor, or workflow. Derive one implementation
brief only and reserve no later implementation ID.

## Planning outputs and handoff

1. Allocate the next Phase 2 ID only with a complete implementation brief for
   **Harness profile and capability seam** and its tracker entry.
2. Reconcile the index, Phase 0 and Phase 2 coverage, dependency reasons, graph
   and collision report while preserving every existing status.
3. Complete `skills/phase-increment-handoff/SKILL.md` to create exactly one
   planning task for increment 2, **Claude Code exchange**, without allocating
   its implementation ID.
4. Hand the derived implementation brief to a different refiner using
   `skills/refine-task/SKILL.md`.

## Write set

Forecast:

- `docs/workplan/phase-2/<allocated-ID>-harness-profile-capability-seam.md`;
- `docs/workplan/phase-2/<next-planning-ID>-plan-claude-code-exchange.md`;
- `docs/workplan/tasks.json`;
- `docs/workplan/README.md`;
- `docs/workplan/phase-0/README.md`; and
- `docs/workplan/phase-2/README.md`.

The derived implementation brief should forecast only the current sandbox
configuration/composition, attach session/page, CLI, focused driver descriptor
packages, fake-profile wiring, design-contract updates required by an additive
session shape, and corresponding contract/component/scenario tests. Exact file
names follow HEAD inspection. No launch/codec implementation is forecast here.

## Contract surfaces

This planning task changes no product contract. Its derived brief owns selected
harness identity, descriptor fields, capability meanings, profile selection and
login-readiness/refusal presentation. It consumes the existing attach-session,
configuration, page and CLI surfaces; an additive change to their wire shape
must update `docs/contracts.md` in the same implementation task and take a
`contract` edge on the brief that currently owns that shape.

Record shared-file writes as collision warnings. A concurrent task redefining
the same session fields or harness-profile configuration is a product-contract
collision that must be reconciled before assignment.

## Demonstration

Review the produced artifacts and confirm that the derived implementation brief
predicts a deployed fake-profile hand check and a Claude-profile check that show
selected identity, version, text/structured capability, no terminal/resize
capability, and login readiness/refusal on both the page and maintained CLI.
Confirm it explicitly says no Claude process or exchange occurred, and that the
brief/tracker/index/coverage use the same allocated ID and dependencies. Confirm
the next increment's planning task exists while no increment-2 implementation
ID does.

## Verification

Run:

```sh
python3 -m unittest discover -s test
(cd workplan-control-panel && python3 -m unittest discover -s tests)
python3 -m json.tool docs/workplan/tasks.json >/dev/null
bash scripts/list-available-tasks.sh
rg -n '<allocated-ID>|<next-planning-ID>' docs/workplan
git diff --check
make check
make test-cycle
```

Replace placeholders after allocation. Inspect tracker schema/dependency
resolution, brief paths, coverage and unchanged existing statuses. Report an
unavailable vendor account, Docker or toolchain as a limitation, never as a
passing runtime observation.

## Acceptance criteria

- [ ] One complete implementation brief derives only increment 1 and agrees
  with its tracker entry, dependency reason and coverage records.
- [ ] The brief makes both profile descriptors and runtime selection reachable
  through the composition root, page and maintained CLI without launching
  Claude Code.
- [ ] Capability and login-readiness meanings, fake evidence limits, pipe/no-PTY
  decision and content-free refusal are explicit.
- [ ] Existing Stage 0/Phase 1 behavior is rechecked and preserved rather than
  presented as a planning-task guarantee.
- [ ] The handoff creates exactly one planning task for increment 2 and reserves
  no implementation ID for it or any later increment.
- [ ] Verification and artifact review pass or environmental limits are
  accurately reported; all existing status fields remain unchanged.

## Deferrals

None. Increment 2 owns launch/input/output exchange only after its planning task
derives an implementation brief; this task creates that planning owner through
the required handoff.

## Traces to

`docs/workplan/phase-2/README.md` increment 1 and concern boundaries;
`docs/roadmap.md` Stage 1 and decisions D1/D5; `docs/contracts.md` §§8–9;
`docs/code-structure.md` §§2–4; ADR-0003.
