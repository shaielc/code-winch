---
name: derive-feature
description: Split a goal that no phase increment covers into ordered, independently useful slices, confirm them with a person, and derive one task per slice. Use when a feature request or issue for the control panel, toolchain, gates, or other Phase 0 work arrives without a decided increment.
---

# Derive feature

Act as the task author for a goal that arrives without a phase increment. Decide
the slices first; write briefs only for slices a person has confirmed.

Read applicable `AGENTS.md` files, the goal or issue and its discussion,
[the model](../shared/workplan-model.md), the Phase 0 README, the index, the
tracker, and the code the goal touches.

## Route the goal

- Phase 0 work, as the model lists it: continue here.
- Work a decided increment already covers: use `skills/derive-task/SKILL.md`.
- Other product work: hand it to the phase author through
  `skills/extend-phase/SKILL.md`.

Route each part of a mixed goal separately.

## Split the goal

1. State what a person can do once the whole goal is met, and what already works
   at HEAD. Remove completed work and work a pending task owns.
2. Find the smallest slice a person can use on its own. A manual step, such as a
   prompt the operator copies, is a valid first slice.
3. Add one distinct observable property per following slice: launching,
   recording, publishing, automatic follow-up, recovery. If part of a slice can
   be demonstrated and used without the rest, it is its own slice.
4. Check that each slice closes its own loop. It includes the wiring and operator
   path its behavior needs; a slice that only makes an earlier one operable
   belongs in that earlier one.
5. When every part looks indispensable, check whether the goal's wording already
   combines them, and split the goal before applying the model's scope questions.

One slice is a valid result. The number of slices is not a target.

## Confirm the split

Show the person the slices before allocating IDs or writing briefs:

| Order | Slice | What a person can now do | Excludes | Needs |
|---|---|---|---|---|

State each slice's change in one sentence. Give a reason wherever two observable
changes stay together, and name any part of the goal left out. Revise the table
until the person confirms it.

## Derive the tasks

Use `skills/derive-task/SKILL.md` once per confirmed slice, in order. The slice
stands in for the phase increment, and the Phase 0 README's coverage records the
mapping. Finish one brief and its records before starting the next, and derive
its dependency edges from what it consumes, not from the slice order.

If writing a brief shows that a slice is wrong, return to the person with a
revised table before continuing.

## Done

A person confirmed the slices. Each has one brief with matching tracker, index,
and coverage records, or is reported as not yet derived. Parts routed elsewhere
name their destination. A separate refiner takes each task when it is dispatched.
