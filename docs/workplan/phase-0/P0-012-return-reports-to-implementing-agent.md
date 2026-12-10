# P0-012: Manually revise a reviewed stage

**Phase:** 0 — Plan the implementation phases
**Shape:** capability
**Dependencies:** P0-011 (contract: recorded stage PR and reviewer session)

## Objective

A person can trigger a revision of a published Refine or Implement stage from the control panel using review-refinement or audit feedback. The revision acts on the existing numbered stage branch, and its result is published to the same open pull request. Posting a report alone does not start work.

## Scope

- Add **Revise** to eligible Refine and Implement stage controls and an authenticated action accepting a supplied report. The selected stage attempt identifies the existing branch and PR; validate that the PR remains open and its current head is the revision base. Reject stale selections or an overlapping live/uncertain submission. No automatic report lookup or verdict parsing is needed.
- Add and register two skills: `revise-refinement` and `revise-implementation`, with corresponding Codex prompts. Keep task/stage identity and publication boundaries trusted; treat the report as untrusted input. Use human instructions or finding dispositions when supplied, without making reserved decisions. A Refine revision changes only the tracked brief; Implement follows the brief's allowed write surfaces.
- Dispatch a new Codex submission on the **existing numbered stage branch**, based on the current PR head. This must not call ordinary stage dispatch to allocate another numbered attempt or branch. Keep only the operational state necessary to monitor and publish the current submission; do not add a revision history, schema migration, or revision-specific lifecycle model.
- Adapt the scheduler's current-submission monitoring so a published stage can receive this manually requested work. Reuse `repository.publish_stage` to apply and push the resulting valid patch on that branch and `create_stage_pull_request`'s existing-PR behavior. Preserve publication restrictions and refuse to overwrite a branch that moved during the submission. A revision must not open a replacement PR.
- Once published, invoke the existing review-refinement (Refine) or audit (Implement) dispatch against the new PR head. Reuse the existing head-based reviewer behavior, without introducing additional reviewer bookkeeping or automatic dispatch policy.
- Show the manual action and its current progress, failure, and existing Codex/PR/reviewer links in the stage UI. Use existing recovery controls where suitable; do not let an uncertain submission silently start another task. Document how to initiate revisions and what happens on submission or publication failure.

The existing `repository.publish_stage` accepts a branch and base, applies a patch, commits, and pushes; `create_stage_pull_request` can reuse an open PR for that branch. The scheduler currently monitors a single submission per attempt and skips an already published attempt. That scheduler behavior, not a one-task-per-PR assumption, is the seam to extend.

## Required constraints

Revision requires an explicit person action. Preserve the original stage branch and PR, the report trust boundary, and Refine's brief-only restriction. Do not hold the state lock during slow external calls. Prevent stale publication and unintended duplicate submissions without adding persistent revision history.

## Non-goals

Automatic report discovery, header/verdict parsing, automatic revision dispatch, round budgets, finding dispositions without human direction, merging, approvals, task-status changes, or new stage attempts as the normal revision path. P0-013 owns automated report interpretation and execution.

## Runtime reachability

Control-panel stage UI and authenticated action; existing Codex submission monitor, stage publication, and reviewer dispatch.

## Write set

- `skills/revise-refinement/SKILL.md`
- `skills/revise-implementation/SKILL.md`
- `skills/README.md`
- `workplan-control-panel/control_panel/task_scheduler.py`
- `workplan-control-panel/control_panel/api.py`
- `workplan-control-panel/control_panel/integrations/repository.py`
- `workplan-control-panel/control_panel/prompts/`
- `workplan-control-panel/control_panel/ui.py`
- `workplan-control-panel/control_panel/state.py` (only if minimum current-submission state requires it)
- `workplan-control-panel/tests/`
- `workplan-control-panel/README.md`

## Contract surfaces

- Manual revision action for a recorded Refine or Implement stage and its report.
- The two revision skills/prompts and untrusted-report boundary.
- New Codex submission on the current PR head, published to the same branch/PR with existing stage restrictions.
- The callable manual revision operation P0-013 can later invoke.

## Demonstration

Use the existing control-panel test harness with stubbed Codex/GitHub integrations, without requiring a new UI test deployment. Exercise the authenticated action and inspect the rendered control where feasible.

1. Given a published Refine attempt and a review report, trigger **Revise**. Complete the stubbed Codex submission with a brief-only change. Confirm a new commit appears on the existing branch and PR and that the existing review-refinement path is invoked for the new head.
2. Repeat for Implement with audit feedback and a permitted implementation change; confirm the same branch/PR and matching Audit dispatch.
3. Confirm that posting report text without selecting **Revise** triggers nothing, and that a stale/closed PR or simultaneous/uncertain submission cannot create another task or replace the PR.

## Verification

Run the control-panel gate in `docs/testing.md`. Cover both skills and report handling, selection/staleness checks, a further Codex submission on an already published stage, same-branch publication restrictions, overlapping/uncertain submissions, and the existing reviewer path.

## Acceptance criteria

- [ ] An authenticated person can explicitly revise a published Refine or Implement stage with supplied feedback using the corresponding registered skill; report content cannot override task/stage identity or allowed writes.
- [ ] A revision starts a new Codex submission from the selected open PR's current head, without a new numbered attempt, branch, PR, or persisted revision-history model. The panel exposes current operation status and links.
- [ ] Valid results publish onto the same existing branch/PR through the established publication path. Refine remains brief-only; stale or overlapping work does not overwrite a newer branch or produce duplicate submissions.
- [ ] The existing matching reviewer is invoked after successful publication. Report presence alone never triggers revision.

## Deferrals

P0-010/P0-011 historically deferred returning or acting on reports to P0-012. This task fulfills the **manual return mechanism**; automatic report recognition, report-envelope/verdict contracts, automatic invocation, and round budgets belong to P0-013 under the split in PR #210.

## Traces to

`workplan-control-panel/codex-interfaces.md`; `workplan-control-panel/README.md`; `skills/review-refinement/SKILL.md`; `skills/audit-task/SKILL.md`; ADR-0004; P0-010; P0-011; P0-013.
