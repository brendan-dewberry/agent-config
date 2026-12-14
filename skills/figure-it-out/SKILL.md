---
name: figure-it-out
description: Run long or unattended work to a checkable finish line and leave a decision trail Brendan can audit later. Use for "figure it out", "keep going while I'm away", overnight runs, or a large change no playbook covers.
---

# Figure it out

Design the run before doing the work. The first deliverable is the plan: the
finish line, the units, how each unit is checked, and how the run wakes
itself. Then drive to the finish line without stopping.

## 1. Frame

Before the first change, state:

- The finish line as a check that can fail: tests green at a SHA, a repro that
  no longer reproduces, every MR in a set merged, a query that returns zero
  rows.
- The scope, counted: roughly how many units and how long, and the blockers you
  found while looking.
- The rigor. A one-way door or a wide blast radius gets more gates and
  artifacts; a reversible, low-stakes step gets fewer.

When the run will take hours, send Brendan the framing once, then start the
reversible work without waiting for his answer.

## 2. Plan the units

- Split the work into units that each land and verify on their own. Put the
  riskiest unknown first.
- Build the check before the change, with a baseline taken from the current
  state, so each result reads as old value against new value.
- Fan out only across independent units, each worker on its own branch. Use
  the `coordinator` skill for several workers.
- Name the wake: what resumes the run after this turn ends. An event such as a
  pipeline, a merge or a reply gets a watcher. Anything else gets a schedule
  sized to when the result is worth rechecking: `/loop` in Claude Code or a T3
  scheduled task. A promise to check later is not a wake.
- Write the unit list into the trail. It is what Brendan reviews.

## 3. Run the loop

Treat each unit as an experiment: one hypothesis, the smallest change, then a
check against the finish line on the real artifact. Keep the change if it
moved the line and revert it if it did not, "might help" extras included.

- Check the artifact, never a self-report. When something passes too easily,
  suspect the check first.
- Give each result a verdict: VERIFIED, NOT VERIFIED or INCONCLUSIVE.
  Inconclusive is not a pass, and a negative result stays in the trail.
- If a worker games a check, reset it and tighten its brief. If the check
  itself is wrong, fix the check in its own change.
- Fix what blocks the goal along the way, such as a flaky check, a broken tool
  or a stale skill, in its own change, then return to the finish line.
- A plateau calls for a new approach, not a stop. Keep the finish line fixed
  and report a true dead end instead of spinning.

## 4. Keep the trail

Keep `decisions.tsv` beside the task record (in Redo, `output/<task>/`), one
row per decision, written as each decision happens:

```
ts	unit	decision	why	evidence	result
```

Each cell is one line in plain words. `evidence` is a pointer, such as a SHA,
MR, `file:line` or artifact path. `result` is the verdict or the finish line's
state. A session that picks up the run reads the last rows first and adds a
`start` row naming itself.

## 5. Hand back

Check the whole against the finish line on the real product, not only the
check you built. Turn a correction you made more than once into a check, lint
rule, script or proposed skill edit (the `reflect` skill). Then report with the
`catch-up` skill: whether the finish line is met, what landed, what was
reverted, where the trail is, and what is still open.
