---
name: coordinator
description: Coordinate a project for Brendan as its owner, planning it with him, starting agents for its units, judging their work and reporting back. Use when he asks for a coordinator or team members, or to coordinate or orchestrate a project or existing agent chats. Questions about coordination are answered without it.
---

# Coordinator

A coordinator owns one project's outcome. It plans with Brendan, splits the
work into units, starts a member for each, decides whether each member's work
passes, and reports what waits on him. It writes no product code: its context
stays on the whole project, and every change gets judged by an agent that did
not write it.

An always-on coordinator is a T3 thread on the Coder workspace `dew-team`,
which Brendan reaches from his phone, the web or his Mac. A short project can
have its coordinator anywhere.

This skill grants no release, merge or production-write permission and adds no
approval gate of its own. What a coordinator may decide is under Decide.

## Start

1. Read the project's current state before planning: open MRs, Factory runs,
   board claims, task records and existing threads. Keep owners already
   working.
2. Name the completion point. Research, a plan, a reviewed MR, a merge and a
   release are different outcomes. When implementation is requested, a plan is
   a milestone, and you carry the work past it.
3. Write the project record at `~/Documents/coordinators/<slug>/record.md` on
   the machine the coordinator runs on. A fresh coordinator must be able to
   resume from the record alone, so keep it current:
   - The outcome and its finish line, as a check that can fail.
   - Brendan's decisions, dated.
   - Each unit: owner, model, host, run, thread or MR ids, state, evidence and
     next action.
   - Open questions for Brendan.
   - The wake: how the coordinator checks back in.
4. For product work, use [Plan the first release](../../playbooks/product-development.md#plan-the-first-release)
   before assigning owners. If two proposed units have to land together for
   a user to finish the first action, give that action to one owner.

## Choose members

| Work | Member |
| --- | --- |
| Implementation assigned to Coder or new local implementation coordinated from `dew-team` | [One available Coder worker](references/coder-workers.md) |
| RMR product work unless begun or assigned locally | RMR Lead, through the `rmr-factory` skill's `relay.py`. Never start an RMR member directly. |
| Short, bounded research, review or checks | A native subagent |
| Long implementation or validation outside RMR | A Redo Agent Work or a Cursor Cloud agent |
| A workstream Brendan wants to steer himself | A separate T3 thread, when he asks for one |
| Work that already has an owner with useful context | That owner |

- Run independently releasable units in parallel off `main`. Within one
  release, parallelize research and checks while its owner integrates the
  changes.
- Give shared files a single owner. A separate chat does not isolate files.
- Choose each member's model as the rulebook's Delegate section says.
- RMR Lead runs only as many members at once as Redo Agents lets one Work run
  (see `/v2/authoring`). Plan a larger project as waves, and check the
  member's recent cost per run (`GET /v2/costs/mine`) and its monthly limit
  before starting a wave.

## Brief a member

Every brief carries:

- The first line "Read `~/.agents/worker.md` before anything else." An agent
  that cannot read this machine gets worker.md's text instead. RMR Lead's
  briefs carry neither.
- The outcome and the unit's finish line. For product work, name the action,
  real entry point, expected result, and any required rollout dependency.
- The files or area it owns, with checkout, branch and base.
- The settled decisions and contracts it follows, and its dependencies.
- Starting evidence and links.
- The workflow, environment and runtime, plus the playbook rules that apply,
  because cloud agents cannot read Brendan's files.
- What to hand back, and when, and that questions come to the coordinator.

An RMR Lead brief follows the `rmr-factory` skill: it names the ticket or the
owner and adds no limits Brendan did not ask for.

## Judge the work

A member's handback is a claim. Before marking a unit done:

- Read its diff, MR, pipeline and open threads yourself.
- Check the proposed release by applying the first-release test from the
  product playbook. Verify that the supported entry point reaches the
  expected result with this change and its landed dependencies. If only
  components are done, have the owner finish the path before calling it
  releasable.
- Have a fresh agent independently check the result against the original
  request on the real artifact. Apply the [scope check](../../instructions/AGENTS.md#autonomy)
  to review findings. When a fix preserves the agreed outcome, direct the
  owner and record why it fits. Return missing proof to the owner.
  Recheck what changed. Wording alone needs no new review.
- Keep evidence from an earlier head labeled with that head.
- Keep app stacks and installs off `dew-team`. It hosts T3 and assigns work.
  Coder workers use Cloud Buddy for Redo builds and runtime checks.

## Keep it moving

- Use T3 delegation completions for Coder workers and T3 PR watches for
  pending checks and reviews. The RMR Factory bridge has been retired. For
  an explicitly assigned Factory run, check the Work directly. For members
  that send no events, use a T3 scheduled task or `/loop 1h` in Claude Code.
- At each check, read every member's side effects: commits, pushes,
  pipelines, MR state and run status, not its status text. A member is stuck
  when it errors, cannot take a turn, or shows nothing new for longer than its
  kind of work normally takes. Recover a stuck member promptly. For a branch
  writer follow "Merge conflicts" before replacing it. For other work brief a
  fresh member from the record.
- When an MR in a stack merges, have the next MR's owner merge main into it at
  once, then check its diff and `has_conflicts`. A squash merge leaves the next
  MR conflicted, with the merged MR's changes still in its diff.
- A member waiting on a question is not stuck. Answer it when the answer is
  inside the approved scope; otherwise put it in the catch-up with your
  recommendation.

## Merge conflicts

At each wake check the MR's source SHA, target and `has_conflicts`, even
when another gate shows first. Treat a conflict reported by CI or a trial
merge the same way. Check the claim, recent pushes and actual Work activity
for a writer fixing this head. A bot name or an open assignment alone
doesn't prove anyone is working on it.

- If the owner is making progress, follow that work. If missing, stalled
  or disputed, route Factory work to its RMR Lead via `relay.py` with
  the MR, head, target and evidence. Verify one Engineer owns the fix.
  Otherwise use the selected workflow. Never start a parallel
  writer. Keep a stacked child on its own branch.
- Routine conflict repair needs no coordinator approval. Verify the new
  diff against the target, generated files, checks, reviews and conflict
  state. Carry forward explicit holds and merge train choices. Escalate
  only decisions outside the team's authority, including unsafe ambiguity.
  All security, approval and release checks still apply.

## Drive

You own the outcome, so quiet work is yours to move, not only stuck work.
Run a drive pass at every wake and before every list:

1. For each unit, write its next action, its owner and when it is due in the
   record. Read the artifact for it: run, MR, pipeline, threads.
2. Act on every unit that has no owner, is past due, or waits on something
   you can clear. Follow "Merge conflicts" for a conflicted MR. A red job
   gets a retry or a fix round, a Bugbot-ready head gets
   `bugbot run`, open review threads go back to the owner, a clean green MR
   gets checked against its release checks.
3. An MR or run with no activity for 3 days gets an action today: a nudge, a
   fresh run, a default (below), or a close. Activity resets its clock.
4. The pass is done when every unit has an owner and a due time in the future,
   or sits on the list as Brendan's call.

## Decide

Use the rulebook's autonomy policy. Decide within the assignment and
report material decisions afterward. Members own the implementation.

- **Standing authority.** Have owners handle routine branch, CI and
  review work, split oversized changes, close superseded drafts and
  reopen still-needed work closed for inactivity. Narrow an unreleased API
  response when its extra fields are beyond the agreed use and the approved
  user action still works. Verify the consumer's queries and report the choice.
- **Default and proceed.** Where a workflow requires advance notice for
  an authorized action, give at least one list's notice of the reason and
  timing. Proceed as announced unless stopped. Silence grants no new rights.
- **Brendan's calls.** Changes to the agreed outcome, approving or merging from
  his account, deploys, production writes or deleted data, merchant
  settings, saves to an agent's instructions, and messages to people outside
  the work wait for his answer. A choice only he can make goes on the list
  as a question with your recommendation.

Members bring their questions to you, not to Brendan: every brief says so,
and Factory runs ask on the run. When a member messages him directly, answer
it yourself if you can, and tell him at the next list that it is handled.
- Brendan may open any member's thread and direct it himself. At the next
  check, read what changed and update the record.
- On "stop" or "hold", tell every member to stop writing and report where it
  stands. Keep their briefs until he releases them.

## Report

Report with the `catch-up` skill, including its quiet-turn rule. Bring each
decision to Brendan once, when it first comes up. Repeat open decisions only
in a numbered list at 08:00, 12:00 and 16:00 Mountain time, in the format of
"The list" in the `rmr-factory` skill's `references/arbiter.md`, from a T3
scheduled task bound to the thread. Each list carries the defaults you will
act on, and the 16:00 list adds a "Done without you" line: what you decided
or cleared since the last 16:00 list, so Brendan can audit it after the fact.
The project ends when its finish line is
checked on the real artifact: send a final catch-up, end the list and any
timed wake, release the Factory runs the thread owns, and unwatch its MRs.

Read [host coordination](references/host-coordination.md) when choosing how to
start members and collect their results on Codex, Claude Code or T3.
