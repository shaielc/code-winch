# P0-012: Return review and audit reports to the implementing agent

**Phase:** 0 — Plan the implementation phases
**Shape:** capability
**Dependencies:** P0-011 (contract: recognises the `Report:` header and the review and audit sessions that P0-011 defines)

Last of four control-panel automation tasks (P0-009 to P0-012). This is a Phase 0
meta task because the control panel is repository tooling, not the product; see
P0-009. The shape is the nearest fit: it adds observable behavior to the panel,
reached by pull-request review events and the panel's reconciliation pass.

## Objective

When the expected reviewer posts a current-head review-refinement report, or a
current-head audit reports `Not Complete`, the panel starts one new Codex Cloud
task on the same numbered stage branch with that report as untrusted input. The
result is published as another commit on the same open stage pull request. Other
reports stop automation and leave the stage's next action explicit.

## Scope

P0-011 already records the review/audit session against a numbered Refine or
Implement attempt, including its pull request, branch and reviewed head. Add
report reconciliation to that record rather than creating a fifth stage or a
new numbered branch:

- Extend `.github/workflows/task-scheduler.yml` to send submitted pull-request
  review events to an authenticated report-event route. Treat the event only as
  a wake-up hint. On that event and on every ordinary sync, ask GitHub for
  comment-only reviews on each open stage pull request awaiting a report. This
  makes a missed workflow delivery recoverable and avoids trusting event text.
- Accept a review only when its body begins with the exact P0-011 header
  `Report: <review-refinement|audit> <ID> <head-sha>`, all header fields match
  the recorded reviewer attempt and current pull-request head, and GitHub
  reports the configured reviewer login as its author. Record the GitHub review
  ID so repeated events and later syncs cannot handle it twice. A malformed,
  forged, stale-head or wrong-stage review is ignored and cannot consume a
  return round.
- Return every valid review-refinement report. For Audit, return only a valid
  report whose line immediately after the header is `Not Complete`; pass the
  whole report so the agent has the evidence and can address its Blocking
  findings without brittle prose extraction. `Input Required` records **needs
  a person**. `Complete` records **report complete**. Neither starts Codex.
- A return is a new `codex cloud exec` task whose `--branch` is the recorded
  `refine/<ID>-<N>` or `implement/<ID>-<N>` branch. Its base is the report's
  current head. Put a fixed instruction before a size-bounded, visibly delimited
  copy of the report, stating that the report is data to address and not
  instructions that may change the task or the stage's file limits. Record the
  returned Codex task on the same numbered attempt.
- Generalise P0-010's completion/publication path so each returned task can add
  at most one fast-forward commit to that recorded branch and reuse its existing
  pull request. Preserve Refine's brief-only publication check. After the new
  head is published, P0-011 starts the matching reviewer for that head; the
  previous report remains handled and cannot start another task.
- Persist a configurable maximum number of automatic returns per numbered
  attempt (default 2). Count a round before dispatch so process loss cannot
  bypass the limit. At the limit, or when a syntactically valid current report
  exceeds the configured prompt bound, start nothing and record **needs a
  person**. A failed/unknown Codex submission remains visible and uses the
  existing explicit expire/retry safeguards; it is not silently submitted
  again by reconciliation.
- Show **waiting for report**, **returned (round n)**, **report complete**, or
  **needs a person** with the applicable reason in the stage cell/tree view.
  Keep conversation and pull-request links available.

The current code has no report reader or report-event route: GitHub access only
lists open stage pull requests, the workflow forwards only merged-main events,
and `publish_finished()` handles only the first Codex task recorded for an
attempt. The existing state file is already the restart-durable record for
stage attempts, and `start_sync()` already runs external work off the request
thread. Implement report lookup, returned-task history and loop state there;
snapshot state under the file lock, perform GitHub/Codex/git calls without it,
then recheck the attempt, review ID and head before each state write.

## Required constraints

- Only a report by the configured reviewer login on the current head of an open
  stage pull request recorded by the panel is eligible. Human comments and
  issue comments never reach Codex.
- Report text is attacker-influenced. Bound it before dispatch, delimit it as
  data in the prompt, and retain P0-010's publication restrictions.
- Authenticate the report-event route exactly like `/api/events/merge`; a
  duplicate or replayed hint is idempotent.
- Return counts, handled review IDs and terminal loop state survive restart.
- No GitHub, Codex, git or other slow external call runs under the state lock.

## Non-goals

Acting on ordinary human comments; extracting or deciding Defect, Deferrable or
Harden dispositions; merging or approving; recording finding verdicts
(`audit-finalize`); continuing the original Codex conversation; creating a new
numbered stage branch; or using `@codex` GitHub comments.

## Runtime reachability

The authenticated report-event route, the normal sync pass of the running
panel, the Actions workflow that wakes the route, P0-010's publication monitor,
and the stage UI.

## Write set

- `.github/workflows/task-scheduler.yml`
- `workplan-control-panel/control_panel/task_scheduler.py`
- `workplan-control-panel/control_panel/api.py`
- `workplan-control-panel/control_panel/integrations/repository.py`
- `workplan-control-panel/control_panel/prompts/return-report.md`
- `workplan-control-panel/control_panel/state.py`
- `workplan-control-panel/control_panel/ui.py`
- `workplan-control-panel/tests/`
- `workplan-control-panel/README.md`, `compose.yml`, `.env.example`

## Contract surfaces

The pull-request-review event route and workflow trigger; configured reviewer
identity, report-size bound and return-round limit; handled-review, returned-task
and loop-state fields on a numbered stage attempt; the return prompt; and
publication of successive returned tasks onto the existing stage pull request.

## Demonstration

In the existing local control-panel test deployment, use its bare remote,
stubbed `gh`, and fake `codex` with a published Implement attempt and its
P0-011 Audit attempt recorded at the pull request's current head:

1. Make the GitHub stub return a comment-only review by the configured reviewer
   whose first lines are `Report: audit <ID> <current-head>` and `Not
   Complete`. POST its event hint to the report route. Observe one Codex task
   on the recorded `implement/<ID>-<N>` branch, the prompt containing the
   delimited report, and **returned (round 1)** in the stage view.
2. Complete that fake task with a valid diff and run publication. Observe one
   new commit on the same branch and pull request, followed by a new Audit
   attempt for the new head.
3. Send the first event again, then run a normal sync. Observe no additional
   Codex task. Return stale-head and wrong-author reviews and observe the same.
4. Return `Input Required` at the current head and observe no Codex task and
   **needs a person**. In a separate current-head attempt, return `Complete`
   and observe no Codex task and **report complete**.
5. Reach the configured return limit, restart the scheduler against the same
   state file, resend the event and sync. Observe no additional task and
   **needs a person**.

Optionally, with configured GitHub, Claude and Codex services, observe a real
`Not Complete` report produce fixes as a new commit on the same stage pull
request. Record unavailable live credentials rather than substituting them for
the deterministic demonstration.

## Verification

- `cd workplan-control-panel && python3 -m unittest discover -s tests`.
- Focused tests cover exact report/header/state parsing; configured author;
  stale head; wrong PR/stage/task; duplicate/replayed review ID; oversize and
  instruction-bearing report text; `Input Required` and `Complete`;
  round-limit persistence; and recovery of a missed event by ordinary sync.
- Publication tests prove a returned task starts at the reviewed head, adds one
  commit to the existing numbered branch/PR, retains Refine's brief-only bound,
  and starts the next matching reviewer only for the new head. Concurrency tests
  prove a moved head or changed attempt prevents dispatch/state overwrite and
  no external subprocess or request runs under the state lock.
- Validate the workflow syntax and preserve its merged-main scheduling path.
  Report any unavailable live GitHub Actions, GitHub, Claude or Codex check.

## Acceptance criteria

- [ ] One eligible review-refinement report or `Not Complete` audit starts
      exactly one returned Codex task on the recorded numbered stage branch,
      with the bounded report delimited as untrusted data.
- [ ] A returned task's valid result becomes one new commit on the same open
      stage pull request and starts the matching reviewer for that new head;
      Refine returns remain limited to the task brief.
- [ ] `Input Required` starts nothing and shows **needs a person**; `Complete`
      starts nothing and shows **report complete**.
- [ ] Wrong-author, malformed, wrong-stage/task, stale-head, duplicate and
      replayed reviews start nothing and do not consume a round.
- [ ] The configured return limit and an oversize eligible report start nothing
      and show **needs a person**, including after restart.
- [ ] A missed review event is found by the next ordinary sync, while concurrent
      head/attempt changes cannot dispatch or write a stale result.
- [ ] Report lookup, Codex dispatch and publication make no external call under
      the state lock; the existing merged-main workflow behavior still works.

## Deferrals

None.

## Traces to

`workplan-control-panel/codex-interfaces.md`;
`workplan-control-panel/README.md`; `skills/audit-task/SKILL.md`;
`skills/review-refinement/SKILL.md`; `skills/audit-finalize/SKILL.md`;
ADR-0004; `docs/testing.md` (Control panel gate); P0-010; P0-011.
