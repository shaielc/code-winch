# P0-012: Add a revise-task skill and copy its prompt from the control panel

**Phase:** 0 — Plan the implementation phases
**Shape:** capability
**Dependencies:** P0-011 (contract: the skill reads the `Report:` review that P0-011 defines, on the stage pull request that the panel records)

First of four control-panel revision tasks (P0-012 to P0-015). This is a Phase 0
meta task because the control panel is repository tooling, not the product; see
P0-009. The shape is the nearest fit: it adds observable behavior to the panel.

## Objective

An operator can copy a ready-made prompt from a published Refine or Implement
stage and paste it into any agent session, which then revises that stage's pull
request in response to its review.

## Scope

- A new generic skill, `skills/revise-task/SKILL.md`, addressed to the revising
  agent. Its inputs are the stage pull request and the name of that stage's skill
  (`refine-task` or `implement-task`). It says how to read the review on the pull
  request, decide which findings to address, and revise the work within the named
  skill's rules, without restating them. It stops if the pull request is not open.
- A bundled prompt, `prompts/revise.md`, that names the task, the stage, the pull
  request and its branch, and points at `revise-task` and the stage's skill. It
  tells the agent to commit and push to that branch when its session can, and
  otherwise to leave the changes in place and say so. It must stand alone: the
  receiving session may be new, or may be the stage's own earlier conversation.
- The right-click menu of the Refine and Implement stage cells, in the table and
  tree views, offers **Copy revise prompt**. It is enabled when that stage's newest
  attempt is published with a recorded pull request; otherwise it is disabled with
  the reason shown, as other menu items are. The panel confirms the copy.
- The server renders the prompt from the bundled template. The page keeps no
  second copy of its wording.

After the agent pushes, the operator starts the reviewer again with the existing
Review refinement or Audit control, which already accepts a new pull request head.

## Required constraints

- Copying starts no agent, calls no external service and writes no state.
- Browsers expose the clipboard API only over HTTPS or on localhost, and the panel
  README permits plain HTTP. Where the copy is unavailable or refused, the page
  shows the prompt for manual copying instead of failing silently.
- The prompt carries no credential and no review text. The agent reads the review
  itself.
- `tests/test_task_scheduler.py` currently asserts that the rendered page contains
  no `clipboard`. Replace that assertion with one for the new menu item.

## Non-goals

Starting a Codex task from the panel (P0-013); recording or publishing a revision
(P0-014); starting its reviewer automatically (P0-015); the panel checking on GitHub whether the pull
request is still open; the panel reading or selecting report findings; the agent
posting on the pull request; revising the task pull request into main; per-stage
revision skills.

## Runtime reachability

The Refine and Implement right-click menus of the panel started by
`python3 -m control_panel` or `workplan-control-panel/compose.yml`. The skill is
also usable directly by path, as `skills/README.md` describes.

## Write set

- `skills/revise-task/SKILL.md`
- `skills/README.md` (skills table and dispatched-agent wiring)
- `AGENTS.md` (operation skills list)
- `workplan-control-panel/control_panel/prompts/__init__.py`
- `workplan-control-panel/control_panel/prompts/revise.md`
- `workplan-control-panel/control_panel/ui.py`
- `workplan-control-panel/control_panel/task_scheduler.py` and `api.py` (only if the prompt is served by a route)
- `workplan-control-panel/tests/test_prompts.py`
- `workplan-control-panel/tests/test_task_scheduler.py`
- `workplan-control-panel/README.md`

## Contract surfaces

The `revise-task` skill's inputs (stage pull request, stage skill name); the
revision prompt and its fields.

## Demonstration

In an isolated panel deployment (see `workplan-control-panel/README.md`), on a
task with a published Implement pull request that Audit has reported on:

1. Right-click the Implement cell. **Copy revise prompt** is enabled; on a task
   whose Implement stage is unpublished it is disabled with a reason.
2. Choose it and paste into a text editor. The prompt names that task, pull
   request and branch, `skills/revise-task/SKILL.md` and `implement-task`.
3. Paste it into an agent session with access to the repository. The agent reads
   the review and pushes a revision to the same pull request.
4. Start Audit from the panel. It runs on the new head.

Repeat steps 1 and 2 for a Refine pull request. Record any unavailable live
prerequisite.

## Verification

- Run the control-panel gate in `docs/testing.md`.
- Focused tests: the menu item's enabled and disabled states and reasons in both
  views; the rendered prompt's fields for each stage, with its skill; that
  obtaining the prompt leaves `task-state.json` unchanged and calls neither
  `codex` nor a routine.
- Check in a browser, by hand, both the copy and the fallback without clipboard
  access. The panel has no page tests.

## Acceptance criteria

- [ ] `skills/revise-task/SKILL.md` exists, takes the stage pull request and stage
      skill as input, and is listed in `skills/README.md` and `AGENTS.md`.
- [ ] Both stages offer Copy revise prompt, enabled only for a published stage and
      otherwise disabled with a reason.
- [ ] The copied text names the task, stage, pull request, branch, `revise-task`
      and the matching stage skill.
- [ ] Without clipboard access, the operator still gets the full prompt text.
- [ ] Copying starts nothing and leaves `task-state.json` unchanged.

## Deferrals

None.

## Traces to

`workplan-control-panel/README.md`; `workplan-control-panel/codex-interfaces.md`;
`skills/README.md`; `skills/refine-task/SKILL.md`;
`skills/implement-task/SKILL.md`; `docs/testing.md` (Control panel gate); P0-010,
P0-011.
