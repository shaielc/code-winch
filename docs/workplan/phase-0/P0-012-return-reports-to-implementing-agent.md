# P0-012: Manually revise a reviewed stage

**Phase:** 0 — Plan the implementation phases
**Shape:** capability
**Dependencies:** P0-011 (contract: consumes the recorded stage pull request, published head, and reviewer session)

## Objective

A person can use the control panel to send review-refinement feedback back to a Refine attempt or audit feedback back to an Implement attempt. The panel starts one explicit revision at the reviewed pull request head, retains the original attempt and revision history, and publishes the result as another commit on the same numbered stage branch and open pull request. Report text by itself never starts work.

## Scope

- Add separate revision skills for reviewed refinements and audited implementations, and register them in `skills/README.md`. Each skill preserves the original task brief and stage boundaries, treats the supplied report as untrusted evidence rather than instructions, applies explicit human directions or finding dispositions without inventing them, and commits its revision. A refinement revision may change only the tracked brief; an implementation revision follows the tracked brief's write and contract surfaces. Neither skill may merge, approve, open another pull request, change tracker status, or start the next stage.
- Add prompts for those two revision operations. Build the trusted task, branch, pull-request number/URL, and exact reviewed head from panel-owned fields; put the person's report in a clearly delimited untrusted-data block. The report cannot change the task ID, stage, branch, allowed publication surface, or prompt instructions. Do not parse a review verdict in this task.
- Extend the versioned scheduler state so each published Refine or Implement attempt retains an ordered `revisions` list. A revision record identifies its kind, exact base/reviewed head, Codex conversation link and status, timestamps, published tip, failure reason when present, and the existing numbered branch and pull request. Migrate existing schema-version-2 state to the new form without discarding stage attempts or reviewer sessions; reject unknown schema versions as today. The original attempt remains the owner of the branch and PR and is not overwritten by its latest revision.
- Add an authenticated `POST` action for a person to revise one published Refine or Implement attempt. Accept a bounded, non-empty report and the panel-recorded attempt identity, including the pull-request number and reviewed head needed to reject a stale browser. Resolve the current PR from GitHub/repository state rather than trusting request-supplied URLs or branch names. Reject an unknown task or attempt, a stage other than Refine or Implement, an empty/oversized report, a PR that is no longer open, a PR whose head or head branch differs from the recorded/current selection, or a revision already live for that attempt and base. Use the existing uncertain-submission rule: retain a `submitting` record after a potentially accepted request loses its reply, and require an explicit recovery action before another submission.
- Start the new Codex Cloud task at the selected PR's current head and on the attempt's existing `refine/<ID>-<N>` or `implement/<ID>-<N>` branch. This is a distinct scheduler path: do not call ordinary Refine/Implement dispatch, allocate another stage number, or use the task-branch head. Read and validate state under the existing file lock, release it before the Codex call, then reacquire it to record the result only if task, attempt, PR identity, and base are still current. Follow existing submit/refusal/lost-reply behavior so slow external calls never hold the state lock.
- Extend finished-task monitoring and publication to revision records. Apply a revision diff at its recorded base, require the target branch still to point at that base before pushing, and publish a new commit to that same branch. Reuse the existing PR; never allocate or open another one. Preserve `repository.publish_stage`'s index-based changed-file check and Refine brief-only restriction for refinement revisions. A conflict, stale branch, or closed PR is a recorded failure and must not push. Publication retry is idempotent after either the push or PR lookup succeeds.
- After a revision publishes, start the same reviewer used by the parent stage (`review-refinement` for Refine, `audit` for Implement) against the new exact PR head. Preserve reviewer idempotence by head. Reviewer startup failure leaves the revision published and exposes the existing retry/recovery path rather than rolling back or silently submitting another revision.
- In both table and dependency-tree views, show **Revise** only for an eligible published Refine or Implement attempt, collect the person's report, and show every revision's progress/failure plus Codex, PR, and reviewer links. Keep the action visibly unavailable with a reason while the PR is stale/closed, a revision is live/uncertain, or required configuration is absent. Preserve explicit Expire and publication-retry controls; do not infer consent from a reviewer session or report.
- Document the manual revision flow, state migration, endpoint, report-size limit, failure recovery, and same-branch/same-PR behavior in the panel README. Keep credentials out of prompts, state, responses, UI, and logs, consistent with the panel's existing GitHub App and Codex isolation.

At HEAD, `state.py` schema version 2 stores ordered attempt lists but no revision records; `TaskScheduler.stage` allocates a fresh numbered branch for ordinary Refine/Implement submissions; `_publish_attempt` publishes only the original attempt; and `repository.publish_stage` already enforces Refine's tracked-brief restriction from the stage base. P0-011 also provides head-keyed review-refinement/audit attempts and automatically starts the appropriate reviewer after initial publication. Extend those seams rather than introducing a second publication or reviewer model.

## Required constraints

Revision is initiated only by an authenticated person. Preserve the recorded task, attempt, numbered stage branch, open PR, exact-base compare-and-swap, and publication boundaries. Treat report content as untrusted data and never log or reflect it unnecessarily. Do not hold the state-file lock across Codex, Git, or GitHub calls. A lost external reply must not permit a duplicate revision, and a stale external result must not mutate a newer record or branch.

## Non-goals

- Discovering reports, parsing report headers/verdicts/audit states, deciding finding dispositions, or automatically invoking revision. P0-013 owns the report contract and automated dispatch.
- Automatic retry/round limits, automatic next-stage dispatch, merging, approvals, or changing task status.
- Creating a replacement numbered branch or pull request, revising Audit or Review-refinement as independent stages, or changing the report format P0-011 posts.
- Generalising the scheduler into a workflow engine or redesigning existing Codex, Claude routine, GitHub App, publication, or reviewer integrations beyond the seams needed for same-PR revision.

## Runtime reachability

The running panel's Refine and Implement stage controls, authenticated revision endpoint, Codex submission/monitor, same-branch publication path, and existing review-refinement/audit launcher.

## Write set

- `skills/revise-refinement/SKILL.md`
- `skills/revise-implementation/SKILL.md`
- `skills/README.md`
- `workplan-control-panel/control_panel/task_scheduler.py`
- `workplan-control-panel/control_panel/api.py`
- `workplan-control-panel/control_panel/integrations/repository.py`
- `workplan-control-panel/control_panel/prompts/__init__.py`
- `workplan-control-panel/control_panel/prompts/revise-refinement.md`
- `workplan-control-panel/control_panel/prompts/revise-implementation.md`
- `workplan-control-panel/control_panel/state.py`
- `workplan-control-panel/control_panel/ui.py`
- `workplan-control-panel/tests/test_prompts.py`
- `workplan-control-panel/tests/test_publication.py`
- `workplan-control-panel/tests/test_repository.py`
- `workplan-control-panel/tests/test_state.py`
- `workplan-control-panel/tests/test_task_scheduler.py`
- `workplan-control-panel/README.md`

## Contract surfaces

- Authenticated manual revision request and validation errors.
- Persisted, versioned stage-attempt revision history and recovery status.
- The two revision skills and prompts, including the report trust boundary.
- Compare-and-swap publication of successive commits to the recorded numbered stage branch and existing PR.
- The callable revision operation and state that P0-013 will consume.

## Demonstration

Run the panel in its documented local test deployment with stubbed Codex and GitHub integrations and use the rendered UI rather than calling scheduler methods directly.

1. Open a published Refine attempt whose review-refinement session targets its current head. Select **Revise**, enter a distinctive review report, and submit. Observe a new Codex link in revision history and no new numbered branch or PR. Complete the fake task with a brief-only patch; observe one new commit on the existing Refine branch, the same PR URL at the new head, and a new review-refinement link for that head.
2. Repeat on a published Implement attempt with a distinctive audit report and an implementation patch. Observe the original attempt plus both revision histories, the same Implement branch/PR, and a new Audit link for the new head.
3. Leave a report on an otherwise eligible PR without selecting **Revise** and observe that no Codex task or revision record appears. Exercise stale-head, closed-PR, and double-submit cases; observe an explicit refusal and no push/new PR. Simulate a lost Codex reply, observe the uncertain record block another submit, and recover it only with the explicit recovery control.

Record the branch names, PR URLs, old/new head SHAs, visible conversation links, and refusal messages. These expected revision results are predictions for the new code; at refinement HEAD the panel has no revision action or revision record to exercise.

## Verification

- `cd workplan-control-panel && python3 -m unittest discover -s tests`
- Tests cover both revision prompts/skills' trust boundary; state migration and retained history; authenticated request validation; Refine and Implement submission at the selected PR head; no numbered-branch/PR allocation; refusal, timeout/uncertain, and explicit recovery paths; closed/stale PR and concurrent revision rejection; compare-and-swap publication and idempotent retry; Refine's brief-only restriction; and reviewer dispatch on each new head.

## Acceptance criteria

- [ ] From both panel views, a person can explicitly revise an eligible published Refine attempt with review feedback or Implement attempt with audit feedback; the matching registered skill/prompt receives the report only as bounded, untrusted data. An empty, oversized, unauthenticated, wrong-stage, unknown, closed, or stale request is refused without submission or push.
- [ ] Each accepted revision starts one Codex task at the exact current PR head on the original numbered stage branch. The original attempt and ordered revision records retain progress, failures, Codex link, PR link, base, and published head; a simultaneous or uncertain revision blocks duplication until explicit recovery.
- [ ] A valid finished revision is committed and pushed only when the branch is still at its recorded base, and appears as a successive commit on the same branch and open PR. Retry after partial success is idempotent; stale/conflict, invalid-diff, or closed-PR cases record failure without creating another branch/PR or moving the recorded branch.
- [ ] A Refine revision can change only the brief selected from the tracker at its recorded base. Both revision kinds start the existing matching reviewer on the newly published head, preserve head-keyed reviewer idempotence, and expose reviewer-start failure through existing recovery controls.
- [ ] Merely posting or recording report text starts no work. No path parses a verdict, chooses a finding disposition, changes tracker status, merges, or starts a later stage; tests observe zero Codex submissions in that case.
- [ ] The complete control-panel gate passes, and the manual demonstration records same-branch/same-PR head transitions for both revision kinds plus stale, closed, duplicate, and lost-reply refusals.

## Deferrals

| Deferred work | Owner |
|---|---|
| Report discovery, report-header/verdict contracts, automatic invocation, duplicate-event reconciliation, and automatic round limits | P0-013 |

## Traces to

`workplan-control-panel/codex-interfaces.md` (Codex submission, polling, diff, and credential boundary); `workplan-control-panel/README.md` (stage branch, publication, reviewer, recovery, locking, and deployment behavior); `skills/review-refinement/SKILL.md`; `skills/audit-task/SKILL.md`; `skills/audit-finalize/SKILL.md`; ADR-0004; P0-010; P0-011.
