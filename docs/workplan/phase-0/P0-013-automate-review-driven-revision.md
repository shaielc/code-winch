# P0-013: Automate review-driven stage revision

**Phase:** 0 — Plan the implementation phases
**Shape:** capability
**Dependencies:** P0-012 (contract: invokes its revision action and extends its stage revision state)

## Objective

The panel automatically invokes the existing stage revision capability when a reviewer reports that changes are required, and otherwise leaves the stage's next action explicit.

## Scope

- Define the review-refinement skill's verdict semantics: Not Complete for changes the refiner can make within existing authority; Input Required for a decision reserved for a person; Complete when ready for implementation. Preserve the existing audit skill's state and finding rules.
- Define one machine-readable report envelope for both reviewer prompts: first line `Report: <review-refinement|audit> <ID> <head-sha>`, second line exactly `Not Complete`, `Input Required` or `Complete`. The remaining report is opaque to the panel.
- Discover submitted GitHub comment-only reviews through an authenticated event hint and ordinary sync. Verify the configured reviewer identity, recorded open stage PR, task, stage and current head before accepting a report. Define the identity boundary, including any limitations if humans share the reviewer account.
- Route Not Complete to P0-012's revision operation; Input Required stops for a person; Complete stops with review complete. Malformed, stale or unauthorized reports never dispatch. Preserve manual revision and human dispositions.
- Persist handled review IDs and a configurable automatic-return budget per task and stage across attempts and restarts (default two). Duplicate deliveries do not consume a round. Bound report input and stop visibly if it is too large, the budget is exhausted or submission is uncertain.
- Display the resulting automation status and reason. Reuse the existing revision and publication paths instead of creating a second mechanism.

## Required constraints

The skills own verdict semantics; the panel parses only the envelope and routes. Do not infer decisions from prose. Treat reports as untrusted input, authenticate event hints, and keep slow new external calls outside the state lock. Preserve the existing manual and merged-main scheduling paths.

## Non-goals

Automatic merging or approval, automatic human finding dispositions, changing audit classification rules, or reimplementing revision dispatch/publication.

## Runtime reachability

Reviewer skills and prompts, GitHub workflow and authenticated event route, ordinary panel sync, existing revision operation and stage UI.

## Write set

- `skills/review-refinement/SKILL.md`
- `.github/workflows/task-scheduler.yml`
- `workplan-control-panel/control_panel/prompts/review-refinement.md`
- `workplan-control-panel/control_panel/prompts/audit.md`
- `workplan-control-panel/control_panel/task_scheduler.py`
- `workplan-control-panel/control_panel/api.py`
- `workplan-control-panel/control_panel/integrations/repository.py`
- `workplan-control-panel/control_panel/state.py`
- `workplan-control-panel/control_panel/ui.py`
- `workplan-control-panel/tests/`
- `workplan-control-panel/README.md`, `compose.yml`, `.env.example`

## Contract surfaces

Reviewer verdict semantics and report envelope, authenticated report event, eligibility and routing rules, automatic-return budget and handled-review state.

## Demonstration

In the local panel deployment, deliver an eligible Not Complete report for a current stage head and observe one revision via P0-012 and a new review on the resulting head. Deliver Complete and Input Required on separate current attempts and observe no revision and the appropriate status. Replay a report, omit an event and reconcile by sync, and restart at the round limit; observe no duplicate or excess dispatch.

## Verification

Run the control-panel gate in `docs/testing.md`. Check both report types and all three verdicts, malformed/unauthorized/stale reports, duplicate and missed events, oversized input, concurrent head changes and persistent round limits. Validate the workflow change.

## Acceptance criteria

- [ ] Both reviewer types emit the same parseable verdict envelope, with decision rules defined in their skills.
- [ ] An eligible Not Complete report invokes the existing revision action; Complete and Input Required stop with distinct visible states.
- [ ] Invalid, unauthorized, stale and duplicate reports cannot dispatch a revision.
- [ ] Ordinary sync recovers missed events; the automatic budget survives restart and numbered attempts.
- [ ] Manual revision remains available and existing audit/human-disposition semantics are preserved.

## Deferrals

None.

## Traces to

P0-011; P0-012; `skills/review-refinement/SKILL.md`; `skills/audit-task/SKILL.md`; `skills/audit-finalize/SKILL.md`; `workplan-control-panel/README.md`; ADR-0004.
