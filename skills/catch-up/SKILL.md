---
name: catch-up
description: Catch Brendan up on what changed and every decision waiting on him, each decidable from the message alone. Use for "catch me up", status questions, and the reports of coordinators, long runs and Factory checks.
---

# Catch up

Brendan remembers his last message and nothing after it. Tell him what changed
since then and lay out every call waiting on him, so he can make each one from
this message alone. Keep the turn read-only, except to start a fix that passes
the found-bug test below.

## Gather

- Collect your own work, delegates' handbacks and events since his last
  message, then check the current state of each MR, pipeline, agent and run
  yourself. A handback's summary is not evidence.
- Before calling a Redo MR ready, green or waiting on him, use the rulebook's
  batch command on `gitlab.redo.builders` for every MR in the catch-up.
  Check draft state, `has_conflicts` and `detailed_merge_status`. Then read
  `merge_requests/<iid>/pipelines?per_page=1` for its pipeline, plus
  `/discussions` and `/approvals`.
  Every unresolved thread blocks the merge, bot suggestions included.
  `detailed_merge_status` names only the first blocker, so read
  `has_conflicts` too.
- Before asking Brendan to approve an MR, read its author and its "Needs a
  person's review" note. He can't approve an MR he authored, and the note
  names what clears the hold, such as screenshots or another engineer.
- A decision is a call only Brendan can make: a product choice, an approval,
  an irreversible step, access you lack. Do work you can do yourself instead of
  listing it. "Should I fix this bug?" is a decision only when the bug fails
  the rulebook's [found-bug test](../../instructions/AGENTS.md#autonomy). Name
  the condition that failed. Otherwise start the fix, or as a worker hand it to
  your coordinator, and report it as work. Carry forward decisions still open
  from before his last message, and never invent one to fill the message.

## Write

1. Open with one sentence naming what waits on him, or saying nothing does. If
   nothing changed and nothing waits, say so and stop.
2. List the decisions, riskiest first, about 30 words each: the call, your pick
   and why, what it changes for users or merchants, the evidence, and the risk,
   even "Low risk: copy only." If your pick differs from one you gave him
   before, say so and what changed. For a choice between options, give each
   option's gain and cost in place of a risk line. When items share one call,
   such as a set of MRs to merge, write the call and your pick once, then one
   line per item.
3. Then what happened, in under 100 words: one line per thing he asked for,
   saying what came of it and whether it is done, running, failed or
   unchecked. Put a screenshot or small diagram first when the change is
   easier to see than to read.
4. End with one line naming the work you will do next yourself.

Name each MR, ticket and agent the way he knows it, and link MRs by their LGTM
links. Leave out SHAs, paths, commands, run ids and test counts unless he needs
one to act.

## Quiet turns

Every T3 turn ends in text he sees, so a turn that changes nothing for him
still costs his attention. Don't start turns on a timer to look for news:
let events wake the thread (for Factory work, the `rmr-factory` bridge sends
member finishes, MR changes, questions and stops), and keep only the
scheduled list. When a turn still changes nothing for him, end it with the
single line `No change for you.` and repeat no open decision. A decision goes
in a catch-up when it first comes up, then again only on the scheduled list,
when the thread has one (the `rmr-factory` skill's `references/arbiter.md`,
"The list"). A decision that blocks work is also asked as a question card, per
the `coordinator` skill's [Report](../coordinator/SKILL.md#report).
