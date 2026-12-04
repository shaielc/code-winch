# P0-011: Start the review or audit session when a stage pull request opens

**Phase:** 0 — Plan the implementation phases
**Shape:** capability
**Dependencies:** P0-010 (contract: starts from the stage pull request and branch that P0-010 records on the stage attempt)

Third of four control-panel automation tasks (P0-009 to P0-012). This is a
Phase 0 meta task because the control panel is repository tooling, not the
product; see P0-009. The shape is the nearest fit: it adds observable behavior to
the panel, reached when a stage pull request is published.

## Objective

A published Refine pull request starts a review-refinement Claude session, and a
published Implement pull request starts an audit session when the respective
pull request opens, with no button press.

## Scope

Use the P0-010 publication path in `task_scheduler.py` to start the matching
reviewer when a new stage pull request opens and its publication is recorded.
Pass the task ID, recorded pull request and branch from the exact numbered
attempt, rather than rediscovering a pull request from the task base.

- Refine publication starts `review-refinement`; Implement publication starts
  `audit`. Reuse the existing routine submission behavior and safeguards.
- Add a `review-refinement` stage with a bundled prompt, attempt record and
  visible conversation link beside Audit. Preserve existing manual Audit behavior.
- Configure a separate Claude routine for review-refinement using
  `CLAUDE_REVIEW_REFINEMENT_ROUTINE_URL` and
  `CLAUDE_REVIEW_REFINEMENT_ROUTINE_TOKEN`, because the existing routine accepts
  audit requests only. Wire the settings through the scheduler, API composition,
  `compose.yml` and `.env.example`; document setup and identify the selected
  routine in configuration errors.
- Both prompts name the task, PR and branch and require a comment-only report.
  Preserve the P0-012 report header
  `Report: <review-refinement|audit> <ID> <head-sha>`: the reviewer identifies
  the revision actually reviewed. The audit report's next line remains
  `Not Complete`, `Input Required` or `Complete` per the audit skill.

## Required constraints

Preserve existing routine submission safeguards and untrusted-payload handling.
Follow the existing reviewer skills and comment-only review convention.

## Non-goals

Reading or acting on reports (P0-012); polling Claude session status; reviews
run by Codex; changing what the reviewer skills judge.

## Runtime reachability

The P0-010 stage PR opening path in the running panel, the reviewer session
display, and the configured Claude routines.

## Write set

- `workplan-control-panel/control_panel/task_scheduler.py`
- `workplan-control-panel/control_panel/api.py`
- `workplan-control-panel/control_panel/integrations/claude.py`
- `workplan-control-panel/control_panel/prompts/review-refinement.md`
- `workplan-control-panel/control_panel/prompts/audit.md`
- `workplan-control-panel/control_panel/ui.py`
- `workplan-control-panel/tests/test_claude.py`
- `workplan-control-panel/tests/test_prompts.py`
- `workplan-control-panel/tests/test_publication.py`
- `workplan-control-panel/tests/test_task_scheduler.py`
- `workplan-control-panel/README.md`, `claude-cloud-cli.md`, `compose.yml`, `.env.example`

## Contract surfaces

The publication-to-reviewer mapping, recorded PR and branch dispatch inputs,
review-refinement stage name and routine settings, and the report format
consumed by P0-012.

## Demonstration

In an isolated configured panel deployment, publish a new Refine PR and a new
Implement PR as P0-010 describes, leaving the Refine PR open. Observe the
matching reviewer session links without pressing a reviewer button. Verify
each routine targets the correct PR and branch, and each eventual comment-only
report has the required header. Record any unavailable live credentials.

## Verification

- Run the control-panel gate in `docs/testing.md`.
- Using existing local publication and routine test infrastructure, verify both
  PR-opening mappings, exact recorded PR and branch selection with multiple
  open PRs, session visibility, prompt report format, and stage-specific
  missing configuration errors.
- Verify existing manual Audit behavior remains unchanged. Report checks that
  could not run, including live routine use.

## Acceptance criteria

- [ ] Opening a Refine PR starts review-refinement automatically; opening an
      Implement PR starts Audit automatically.
- [ ] Each request identifies its task, recorded PR and branch, even when
      other stage or numbered attempt PRs are open.
- [ ] The panel displays the resulting reviewer session link.
- [ ] Both prompts preserve the comment-only report contract consumed by P0-012.
- [ ] The new routine settings are wired and documented; missing settings
      identify the affected routine.

## Deferrals

| Deferred | Owning task |
|---|---|
| Recognising the finished report on the pull request and acting on it | P0-012 |

## Traces to

`workplan-control-panel/claude-cloud-cli.md`;
`workplan-control-panel/README.md`; `skills/review-refinement/SKILL.md`;
`skills/audit-task/SKILL.md`; ADR-0004; `docs/testing.md` (Control panel gate);
P0-010.
