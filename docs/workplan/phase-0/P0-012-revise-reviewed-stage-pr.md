# P0-012: Revise a reviewed stage pull request from the control panel

**Phase:** 0 — Plan the implementation phases
**Shape:** capability
**Dependencies:** P0-011 (contract: revises the stage pull request and re-runs the reviewer that P0-010 and P0-011 define)

This is a Phase 0 meta task because the control panel is repository tooling, not
the product; see P0-009. It follows the P0-009 to P0-011 automation chain. The
shape is the nearest fit: it adds observable behavior to the panel, reached by
its HTTP API and UI.

## Objective

An operator can choose **Revise** on a published Refine or Implement stage pull
request. The panel then runs a Codex task that revises that pull request in
response to its review, and the revised pull request is reviewed again.

## Scope

Required behavior:

- The right-click menu of the Refine and Implement stage cells, in the table and
  tree views, offers **Revise <stage>**. It is enabled when that stage's newest
  attempt is published and its pull request is open; otherwise it is disabled
  with the reason shown, as other menu items are. Revise has no column of its own.
- Revise submits a new Codex Cloud task on the stage pull request's existing
  branch (`<stage>/<ID>-<N>`). No new stage branch or pull request is created.
  Codex Cloud cannot add a turn to an existing task
  (`workplan-control-panel/codex-interfaces.md`), so every revision is a new
  task.
- The revision prompt names the task, the stage, the pull request, its branch and
  its current head. It tells the agent to read that pull request's review
  comments itself and decide which findings to address. The panel does not read
  or select report comments.
- A new generic skill, `skills/revise-task/SKILL.md`, addressed to the revising
  agent, takes two inputs: the stage pull request and the name of that stage's skill
  (`refine-task` or `implement-task`). It says how to read the review on the
  pull request and revise the stage's work within the named skill's rules,
  without restating them. A bundled revision prompt points the agent at
  `revise-task` and the stage's skill.
- A finished revision is published onto the same stage branch through the P0-010
  publication path, so the open pull request updates. The diff is the agent's
  whole answer: it posts nothing on the pull request. The published revision
  re-runs the matching reviewer (Review refinement or Audit) on the new head
  through the P0-011 path.
- A second Revise is possible after the pull request's head has changed. A
  repeated Revise while one is still outstanding against the same pull request
  head starts no second Codex task.
- An HTTP route exposes Revise for API clients and is documented in the panel
  README's API table.

Open for the refiner to settle against the code at dispatch, without widening
scope: how revision attempts are recorded and scoped in `task-state.json`; and
what the panel shows and does when a revision finishes with no changes, when the
pull request was merged or closed while the revision ran, or when its branch
moved after the revision started. Existing publication safeguards — a diff that
does not apply is a recorded failure, never a partial push — keep holding.

## Required constraints

- Agent output stays untrusted, as P0-010 requires. A revision of a Refine pull
  request remains subject to the Refine brief-only publication guard.
- No GitHub credential enters any `codex` call. The Codex Cloud environment's
  own read access to this repository's pull requests is a prerequisite; the
  panel passes it nothing.
- No slow external call runs under the state lock; persist-before-act and
  uncertain-outcome handling apply to Revise as they do to Refine and Implement.
- The commit, pull request and branch keep naming exactly one task ID, so the
  task-status check-only gate still passes.
- Existing Refine, Implement, Review refinement and Audit behavior, including
  their relaunch and expiry, is unchanged.

## Non-goals

Starting a revision automatically from a report's verdict; the panel reading,
parsing or choosing report comments; the agent posting on the pull request;
revising the task pull request into main; changing what `review-refinement`,
`audit-task`, `audit-finalize` or `propagate-task` do; per-stage revision skills.

## Runtime reachability

The Refine and Implement right-click menus and the new revise route in the
panel started by `python3 -m control_panel` or
`workplan-control-panel/compose.yml`; the running panel's publication poller and
reviewer dispatch.

## Write set

- `workplan-control-panel/control_panel/task_scheduler.py`
- `workplan-control-panel/control_panel/api.py`
- `workplan-control-panel/control_panel/ui.py`
- `workplan-control-panel/control_panel/state.py` (only if the attempt record needs a schema change)
- `workplan-control-panel/control_panel/prompts/revise.md`
- `workplan-control-panel/tests/test_task_scheduler.py`
- `workplan-control-panel/tests/test_prompts.py`
- `workplan-control-panel/tests/test_publication.py`
- `workplan-control-panel/README.md`
- `skills/revise-task/SKILL.md`
- `skills/README.md` (skills table and dispatched-agent wiring)
- `AGENTS.md` (operation skills list)

## Contract surfaces

The revise route; the revision attempt record; the revision prompt's inputs; the
`revise-task` skill's inputs (stage pull request, stage skill name). It extends
the stage attempt record, stage pull request identity and reviewer dispatch
defined by P0-009 to P0-011.

## Demonstration

In an isolated configured panel deployment (see
`workplan-control-panel/README.md`), on a task with a published Implement pull
request that Audit has reported on:

1. Right-click the Implement cell. **Revise implement** is enabled; on a task
   whose Implement stage has no open published pull request it is disabled with
   a reason.
2. Choose it. A Codex conversation link appears, and the task opens on the
   existing `implement/<ID>-<N>` branch.
3. When Codex finishes, the same pull request has a new panel-authored commit, no
   new pull request exists, and an Audit session starts on the new head.
4. Choose Revise twice quickly at one head: one Codex task starts.

Repeat steps 1–3 for a Refine pull request with Review refinement. Record any
unavailable live Codex, GitHub or routine prerequisite.

## Verification

- Run the control-panel gate in `docs/testing.md`.
- Using the existing local Git remote, fake `codex` and routine stubs: the menu's
  enabled and disabled states and reasons; dispatch on the recorded stage branch
  with no new branch or pull request; prompt fields naming task, stage, PR,
  branch and head, and pointing at `revise-task` and the stage skill; publication
  onto the same pull request and reviewer re-run; no second task at the same
  head; a Refine revision outside the brief is not published; `GH_TOKEN` absent
  from the `codex` environment.
- Existing Refine, Implement, Review refinement and Audit tests pass unchanged.
- Report checks that could not run, including live Codex and routine use.

## Acceptance criteria

- [ ] The Refine and Implement right-click menus offer Revise, enabled only for a
      published open stage pull request and otherwise disabled with a reason.
- [ ] Revise starts one Codex task on the existing stage branch, whose prompt
      names the PR, branch and head and points at `revise-task` and the stage skill.
- [ ] The finished revision lands as a commit on the same open pull request, and
      the matching reviewer runs on the new head.
- [ ] A repeated Revise at one head starts no second task; a Revise after the
      head changed starts one.
- [ ] `skills/revise-task/SKILL.md` exists, is listed in `skills/README.md` and
      `AGENTS.md`, and takes the stage pull request and stage skill as input.
- [ ] No `codex` call receives a GitHub credential, no external call runs under
      the state lock, and existing stage behavior is unchanged.

## Deferrals

None.

## Traces to

`workplan-control-panel/codex-interfaces.md`;
`workplan-control-panel/README.md`; `skills/refine-task/SKILL.md`;
`skills/implement-task/SKILL.md`; ADR-0004; `docs/testing.md` (Control panel
gate); P0-009, P0-010, P0-011.
