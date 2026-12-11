# P0-012: Manually revise a reviewed stage

**Phase:** 0 — Plan the implementation phases
**Shape:** capability
**Dependencies:** P0-011 (contract: recorded stage PR and reviewer session)

## Objective

A person can trigger a revision of a published Refine or Implement stage from the control panel using review-refinement or audit feedback. The revision acts on the existing numbered stage branch, and its result is published to the same open pull request. Posting a report alone does not start work.

## Scope

- Add **Revise** to eligible Refine and Implement stage controls and an authenticated action accepting feedback for the selected PR and branch. The person supplies the report and any human directions in one text input. Start from the current open PR head; reject stale selections and overlapping live or uncertain submissions.
- Add and register `revise-refinement` and `revise-implementation` skills with corresponding Codex prompts. Treat report content as untrusted evidence, apply supplied human directions or finding dispositions, and preserve trusted task/stage identity and allowed writes. Refine changes only the tracked brief; Implement follows the brief's allowed write surfaces.
- Record the revision as a property of the existing stage attempt. Dispatch a new Codex submission on that attempt's existing numbered branch at the PR head. Keep the attempt identity and expose the current revision's progress, failure and Codex/PR/reviewer links.
- Extend current-submission monitoring and reuse existing stage publication to publish valid results to the same open PR. Reject publication if the branch has moved from the submission base. After publication, invoke the existing matching reviewer against the new head.
- Expiring the attempt after a failed or uncertain revision is the intended recovery. Retry of a revision targets its PR and branch, rather than the newest stage attempt or the task tip. Document these controls and their behavior in the panel README.

The existing `repository.publish_stage` accepts a branch and base, applies a patch, commits, and pushes; `create_stage_pull_request` can reuse an open PR for that branch. The scheduler currently monitors a single submission per attempt and skips an already published attempt. Extend that scheduler behavior.

## Required constraints

Revision requires explicit human initiation. Do not hold the state lock during slow external calls.

## Non-goals

Automatic report discovery, header/verdict parsing, automatic revision dispatch, round budgets, finding dispositions without human direction, merging, approvals, or task-status changes.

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
- `workplan-control-panel/control_panel/state.py`
- `workplan-control-panel/tests/`
- `workplan-control-panel/README.md`

## Contract surfaces

- Manual revision action and revision property on the existing attempt.
- Revision skills/prompts and report trust boundary.
- PR-and-branch identity for revision retry, and attempt expiry for recovery.
- Callable revision operation for P0-013.

## Demonstration

Use the existing control-panel test harness with stubbed integrations and HTML assertions.

1. Trigger **Revise** on a published Refine attempt with review feedback. Complete the stubbed submission with a brief-only change and observe publication on the same PR and branch, followed by Review-refinement.
2. Repeat for Implement with audit feedback and an allowed implementation change; observe Audit dispatch.
3. Exercise failure and retry with multiple stage attempts: observe retry targeting the selected PR/branch and expiry releasing the affected attempt after a failed or uncertain revision.

## Verification

Run the control-panel gate in `docs/testing.md` and exercise the acceptance criteria through the existing test harness.

## Acceptance criteria

- [ ] A person can manually revise a published Refine or Implement attempt using supplied feedback and the corresponding skill; report content cannot override trusted identity or allowed writes.
- [ ] A revision is recorded on the existing attempt, starts at the current PR head and publishes valid changes to the same branch and PR. Current revision status and links are visible; stale or overlapping work is refused.
- [ ] Revision retry targets the specified PR and branch even when another stage attempt is newer; expiry of the affected attempt is available after failed or uncertain revision.
- [ ] Successful publication invokes the existing matching reviewer. Report presence alone starts no revision.

## Deferrals

P0-010/P0-011 historically deferred returning or acting on reports to P0-012. This task fulfills the **manual return mechanism**; automatic report recognition, report-envelope/verdict contracts, automatic invocation, and round budgets belong to P0-013 under the split in PR #210.

## Traces to

`workplan-control-panel/codex-interfaces.md`; `workplan-control-panel/README.md`; `skills/review-refinement/SKILL.md`; `skills/audit-task/SKILL.md`; ADR-0004; P0-010; P0-011; P0-013.
