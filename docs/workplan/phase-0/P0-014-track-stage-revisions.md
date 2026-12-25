# P0-014: Track revisions in the control panel

**Phase:** 0 — Plan the implementation phases
**Shape:** capability
**Dependencies:** P0-013 (contract: records and extends the launch that P0-013's revise route defines)

Third of four control-panel revision tasks (P0-012 to P0-015). This is a Phase 0
meta task because the control panel is repository tooling, not the product; see
P0-009. The shape is the nearest fit: it adds observable behavior to the panel.

## Objective

The panel remembers each revision it launches: its state and conversation survive a
reload, and its result lands on the same pull request.

## Scope

- Revise records an attempt in `task-state.json` with the pull request, its branch
  and the head it started from. The stage cell shows the revision's state, and its
  conversation stays reachable from the right-click menu.
- A repeated Revise while one is outstanding against the same pull request head
  starts no second Codex task. Once the head has changed, Revise starts a new one.
- A submission with an uncertain outcome is kept, shown as such, and can be
  expired, as for the other stages.
- A finished revision is published as a commit on the same stage branch through
  the P0-010 publication path, so the open pull request updates. That path starts a
  reviewer after every publication today (`_publish_attempt`); publishing a revision
  does not. The operator starts it with the existing Review refinement or Audit
  control, which accepts the new head.
- The panel becomes the only writer for revisions it launches: their prompt tells
  the agent to change files only. The copied prompt keeps P0-012's instructions.

Open for the refiner to settle against the code at dispatch, without widening
scope:

- How a revision is identified. Publication currently finds an attempt by its
  branch alone (`_record_attempt`), and a revision shares its branch with the
  attempt it revises.
- What the panel shows when a revision finishes with no changes, when its pull
  request was merged or closed meanwhile, or when its branch moved after it started.

## Required constraints

- Agent output stays untrusted, as P0-010 requires. A Refine revision remains
  subject to the brief-only publication guard. A diff that does not apply, or a
  branch that moved, is a recorded failure, never a partial or forced push.
- No slow external call runs under the state lock. The attempt is persisted before
  submission.
- No GitHub credential enters any `codex` call.
- Existing state files still load. The commit, pull request and branch keep naming
  exactly one task ID, so the task-status check-only gate still passes.
- Existing Refine, Implement, Review refinement and Audit behavior, including
  relaunch and expiry, is unchanged.

## Non-goals

Starting the reviewer when a revision is published (P0-015); tracking revisions
made by a pasted prompt; starting a revision automatically from
a report's verdict; the panel reading or selecting report findings; the agent
posting on the pull request; revising the task pull request into main.

## Runtime reachability

P0-013's menu item and revise route, and the running panel's publication poller.

## Write set

- `workplan-control-panel/control_panel/task_scheduler.py`
- `workplan-control-panel/control_panel/state.py` (only if the record needs a schema change)
- `workplan-control-panel/control_panel/api.py` (expiry of a revision)
- `workplan-control-panel/control_panel/ui.py`
- `workplan-control-panel/control_panel/integrations/repository.py`
- `workplan-control-panel/control_panel/prompts/revise.md`
- `workplan-control-panel/tests/test_task_scheduler.py`
- `workplan-control-panel/tests/test_publication.py`
- `workplan-control-panel/tests/test_prompts.py`
- `workplan-control-panel/tests/test_state.py`
- `workplan-control-panel/README.md`

## Contract surfaces

The revision attempt record; the revise route's repeat and uncertain-outcome
behavior; publication onto an existing stage pull request. It extends the stage
attempt record and publication defined by P0-009 and P0-010.

## Demonstration

In an isolated configured panel deployment, on a task with a published Implement
pull request that Audit has reported on:

1. Choose **Revise implement** twice quickly. One Codex task starts.
2. Reload the page. The revision's state and conversation link are still there.
3. When Codex finishes, the same pull request has a new panel-authored commit and
   no new pull request exists. Start Audit; it runs on the new head.
4. Choose Revise again. A new Codex task starts, because the head changed.

Repeat steps 1 to 3 for a Refine pull request with Review refinement. Record any
unavailable live Codex, GitHub or routine prerequisite.

## Verification

- Run the control-panel gate in `docs/testing.md`.
- Using the existing local Git remote, fake `codex` and routine stubs: one task per
  head and a new one after the head changes; the record surviving a restart; an
  uncertain submission kept and expirable; publication onto the same pull request
  without starting a reviewer; the original attempt's record intact; a
  Refine revision outside the brief, a diff that does not apply and a moved branch
  each recorded as failed with nothing pushed; `GH_TOKEN` absent from the `codex`
  environment.
- Existing Refine, Implement, Review refinement and Audit tests pass unchanged.
- Report checks that could not run, including live Codex and routine use.

## Acceptance criteria

- [ ] A launched revision's state and conversation link survive a page reload and a
      panel restart.
- [ ] A repeated Revise at one head starts no second task; a Revise after the head
      changed starts one.
- [ ] A finished revision lands as a commit on the same open pull request, and the
      operator can start the matching reviewer on the new head.
- [ ] A revision that cannot be published shows as failed with its reason, and the
      branch is untouched.
- [ ] The revised stage's original attempt and existing stage behavior are unchanged.

## Deferrals

| Deferred | Owning task |
|---|---|
| Starting the reviewer when a revision is published | P0-015 |

## Traces to

`workplan-control-panel/README.md`; `workplan-control-panel/codex-interfaces.md`;
ADR-0004; `docs/testing.md` (Control panel gate); P0-009, P0-010, P0-011, P0-013.
