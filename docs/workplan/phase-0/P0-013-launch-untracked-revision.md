# P0-013: Launch a revision from the control panel

**Phase:** 0 — Plan the implementation phases
**Shape:** capability
**Dependencies:** P0-012 (contract: submits the revision prompt that P0-012 defines)

Second of four control-panel revision tasks (P0-012 to P0-015). This is a Phase 0
meta task because the control panel is repository tooling, not the product; see
P0-009. The shape is the nearest fit: it adds observable behavior to the panel,
reached by its HTTP API and UI.

## Objective

An operator can choose **Revise** on a published Refine or Implement stage, and
the panel starts a Codex task on that stage pull request's branch and links to its
conversation.

## Scope

- The Refine and Implement right-click menus offer **Revise <stage>** beside Copy
  revise prompt, enabled under the same condition.
- Revise submits the P0-012 prompt as a new Codex Cloud task on the recorded stage
  branch (`<stage>/<ID>-<N>`). It creates no branch and no pull request. The Codex
  CLI cannot add a turn to an existing task
  (`workplan-control-panel/codex-interfaces.md`), so each launch is a new task.
- Before submitting, the panel checks that the recorded pull request is still
  open. If it is not, it refuses with the reason and submits nothing.
- The response carries the conversation URL, and the page shows it as a link, as
  it does after launching a stage.
- An HTTP route exposes Revise and is documented in the panel README's API table.

The launch is deliberately untracked: nothing is written to `task-state.json`. The
link is gone after a reload, and a second Revise starts a second Codex task. The
operator takes the finished changes from the Codex conversation or with
`codex cloud apply`, then starts the reviewer as in P0-012. The panel README says so.

## Required constraints

- No GitHub credential enters the `codex` call. The Codex Cloud environment's own
  read access to this repository's pull requests is a prerequisite; the panel
  passes it nothing.
- When a submission fails, Codex may still have accepted it. The error says to
  check Codex before launching again, because the panel keeps no record.
- Existing stage submission, publication, expiry and reviewer behavior is
  unchanged, and an untracked revision is invisible to all of them.

## Non-goals

Recording the launch, suppressing duplicates and publishing the result (P0-014);
starting the reviewer automatically (P0-015); starting a revision automatically from a report's
verdict; launching on an agent service other than Codex Cloud.

## Runtime reachability

The Refine and Implement right-click menus and the new revise route of the panel
started by `python3 -m control_panel` or `workplan-control-panel/compose.yml`.

## Write set

- `workplan-control-panel/control_panel/task_scheduler.py`
- `workplan-control-panel/control_panel/api.py`
- `workplan-control-panel/control_panel/ui.py`
- `workplan-control-panel/tests/test_task_scheduler.py`
- `workplan-control-panel/README.md`

## Contract surfaces

The revise route: its path, refusals and returned conversation URL.

## Demonstration

In an isolated configured panel deployment, on a task with a published Implement
pull request that Audit has reported on:

1. Right-click the Implement cell and choose **Revise implement**. A Codex
   conversation link appears, and the task opens on the existing
   `implement/<ID>-<N>` branch.
2. Compare `task-state.json` before and after. It is unchanged.
3. Close the pull request and choose Revise again. The panel refuses with the
   reason, and no Codex task starts.

Repeat step 1 for a Refine pull request. Record any unavailable live Codex or
GitHub prerequisite.

## Verification

- Run the control-panel gate in `docs/testing.md`.
- Using the existing local Git remote and fake `codex`: dispatch on the recorded
  branch with the P0-012 prompt; no new branch or pull request; refusal for an
  unpublished stage and for a pull request that is not open; `task-state.json`
  unchanged after success, refusal and a failed submission; `GH_TOKEN` absent from
  the `codex` environment.
- Existing Refine, Implement, Review refinement and Audit tests pass unchanged.
- Report checks that could not run, including live Codex use.

## Acceptance criteria

- [ ] Revise starts one Codex task on the existing stage branch with the P0-012
      prompt, and returns and shows its conversation link.
- [ ] A stage without an open published pull request is refused with a reason and
      starts nothing.
- [ ] A failed submission tells the operator to check Codex before retrying.
- [ ] `task-state.json` is unchanged by any outcome.
- [ ] The README states that the launch is untracked and how to take its result.

## Deferrals

| Deferred | Owning task |
|---|---|
| Recording the launch, duplicate suppression and publication | P0-014 |
| Starting the reviewer when a revision is published | P0-015 |

## Traces to

`workplan-control-panel/codex-interfaces.md`;
`workplan-control-panel/README.md`; `docs/testing.md` (Control panel gate);
P0-009, P0-010, P0-012.
