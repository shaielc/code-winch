# P0-015: Start the reviewer when a revision is published

**Phase:** 0 — Plan the implementation phases
**Shape:** capability
**Dependencies:** P0-014 (contract: starts from the published revision and head that P0-014 records)

Last of four control-panel revision tasks (P0-012 to P0-015). This is a Phase 0
meta task because the control panel is repository tooling, not the product; see
P0-009. The shape is the nearest fit: it adds observable behavior to the panel.

## Objective

When the panel publishes a revision, the matching reviewer starts on the pull
request's new head with no button press.

## Scope

- A published Refine revision starts Review refinement; a published Implement
  revision starts Audit. Both use the P0-011 dispatch path, prompts and routines,
  with the recorded pull request, branch and published revision head.
- The new reviewer session appears in the reviewer's stage cell. The session for
  the earlier head stays reachable from its right-click menu.
- When the reviewer cannot be started, the publication stands and the revision
  shows the error. The operator can recover as for a first publication, by retrying
  publication or by starting the reviewer manually.

## Required constraints

- One published head starts at most one reviewer session, including when
  publication is retried or the operator starts the reviewer manually first.
- Existing routine submission safeguards hold: persist before submitting, and keep
  a submission with an uncertain outcome until it is expired.
- The automatic review of a first publication (P0-011) and the manual reviewer
  controls are unchanged.

## Non-goals

Starting a revision from a report's verdict, so the panel never loops on its own;
reviewing pushes the panel did not publish, including those from a pasted prompt;
reading or acting on reports; changing the reviewer prompts or skills.

## Runtime reachability

The running panel's publication poller and publish route, when they publish a
revision that P0-014 records.

## Write set

- `workplan-control-panel/control_panel/task_scheduler.py`
- `workplan-control-panel/tests/test_publication.py`
- `workplan-control-panel/README.md`

## Contract surfaces

The mapping from a published revision to its reviewer. It extends the
publication-to-reviewer mapping defined by P0-011.

## Demonstration

In an isolated configured panel deployment, on a task with a published Implement
pull request that Audit has reported on:

1. Choose **Revise implement** and wait for the revision to publish. An Audit
   session starts on the new head without pressing Audit, and its link replaces the
   earlier one, which moves to the right-click menu.
2. Retry publication. No second Audit session starts.

Repeat step 1 for a Refine pull request with Review refinement. Record any
unavailable live Codex, GitHub or routine prerequisite.

## Verification

- Run the control-panel gate in `docs/testing.md`.
- Using the existing publication tests and routine stubs: both mappings; the exact
  pull request, branch and new head in the request; one session per head across a
  retry and a prior manual start; a refused and an uncertain routine call each
  leaving the publication intact with the error shown, and recovering.
- Existing P0-011 automatic review and manual reviewer tests pass unchanged.
- Report checks that could not run, including live routine use.

## Acceptance criteria

- [ ] Publishing a Refine revision starts Review refinement, and publishing an
      Implement revision starts Audit, each on the new head.
- [ ] One published head never gets a second reviewer session from a retry.
- [ ] A reviewer that fails to start leaves the revision published, shows why, and
      can be recovered.
- [ ] No reviewer outcome starts another revision.

## Deferrals

None.

## Traces to

`workplan-control-panel/README.md`; `workplan-control-panel/claude-cloud-cli.md`;
`docs/testing.md` (Control panel gate); P0-011, P0-014.
