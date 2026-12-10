# P0-012: Manually revise a reviewed stage

**Phase:** 0 — Plan the implementation phases
**Shape:** capability
**Dependencies:** P0-011 (contract: consumes the recorded stage PR, published head and reviewer session)

## Objective

A person can trigger a revision of a Refine or Implement attempt from the control panel, using its review or audit report. The result lands on the same stage pull request.

## Scope

- Add a Revise button to each eligible Refine and Implement stage, and an authenticated revision action. The person selects or supplies the report to address; no verdict parsing is required.
- Add two repository skills, one to revise a refined brief from its review and one to revise an implementation from its audit. Apply the person's instructions or dispositions when supplied; do not independently make decisions reserved for a person. Use the appropriate skill in the Codex task prompt, treating report text as untrusted data.
- Start a new Codex Cloud task on the recorded numbered stage branch at the current PR head. Keep the original attempt and PR, and retain revision task history. Do not allocate a new numbered branch.
- Extend the existing publication path to publish a valid revision onto that same branch and PR, preserving Refine's brief-only restriction. The existing reviewer path applies to the new head.
- Show revision progress, failure and links in the stage UI. Reject revision of a closed or stale PR and simultaneous revisions of the same attempt; use existing explicit recovery controls for failed or uncertain submissions.

## Required constraints

Revision is explicitly initiated by a person. Preserve the recorded stage identity and publication boundaries. A report cannot override the task or authorize unrelated changes. Do not hold the state lock across new slow external calls; limit changes to inherited paths to what this capability requires.

## Non-goals

Automatic report discovery, verdict semantics or parsing, automatic dispatch, automatic round limits, merging, approvals, or automatic finding dispositions. P0-013 owns automatic execution.

## Runtime reachability

The running panel's Refine and Implement stage controls, revision action, Codex submission and publication monitor.

## Write set

- `skills/` (two revision skills and skill index)
- `workplan-control-panel/control_panel/task_scheduler.py`
- `workplan-control-panel/control_panel/api.py`
- `workplan-control-panel/control_panel/integrations/repository.py`
- `workplan-control-panel/control_panel/prompts/`
- `workplan-control-panel/control_panel/state.py`
- `workplan-control-panel/control_panel/ui.py`
- `workplan-control-panel/tests/`
- `workplan-control-panel/README.md`

## Contract surfaces

Manual revision action, stage revision history, revision skills, and successive publication to the recorded stage PR. The revision operation is the capability P0-013 will invoke.

## Demonstration

In the existing local panel deployment with stubbed GitHub and Codex, open a reviewed Refine attempt, select Revise with a report, complete the fake task and observe the changed brief on the same PR. Repeat for an Implement attempt with an audit report and observe its implementation change on the same PR. Observe the reviewer path for each new head. A report arriving without a person invoking Revise starts no task.

## Verification

Run the control-panel gate in `docs/testing.md`. Exercise both revision paths, report handling, stale/closed PR rejection, concurrent revision rejection and preservation of publication restrictions.

## Acceptance criteria

- [ ] A person can revise either stage via its UI, with the relevant report and revision skill.
- [ ] The revision starts a new Codex task at the current stage head and publishes valid changes to the existing branch and PR.
- [ ] Stage identity, revision history, progress and links remain visible; unsafe or conflicting revisions are rejected.
- [ ] Refine remains brief-only, and the existing review mechanism handles the new head.
- [ ] No report alone triggers a revision.

## Deferrals

P0-013 owns automated report discovery, verdict contracts and automated invocation of this revision operation.

## Traces to

`workplan-control-panel/codex-interfaces.md`; `workplan-control-panel/README.md`; `skills/review-refinement/SKILL.md`; `skills/audit-task/SKILL.md`; `skills/audit-finalize/SKILL.md`; ADR-0004; P0-010; P0-011.
