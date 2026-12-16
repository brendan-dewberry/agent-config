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
approval gate of its own.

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
4. Shape before dispatching. A design that is still open goes through the
   shaping step of `~/.agents/playbooks/product-development.md` with Brendan.
   For a large project, have members inspect their areas and propose their
   approach first, then reconcile the proposals into one plan and settle shared
   contracts and order before dependent work starts.

## Choose members

| Work | Member |
| --- | --- |
| RMR product work in Redo | RMR Lead, through the `rmr-factory` skill's `relay.py`. Never start an RMR member directly. |
| Short, bounded research, review or checks | A native subagent |
| Long implementation or validation outside RMR | A Redo Agent Work or a Cursor Cloud agent |
| A workstream Brendan wants to steer himself | A separate T3 thread, when he asks for one |
| Work that already has an owner with useful context | That owner |

- Run units in parallel off `main` unless one depends on another's merge.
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
- The outcome and the unit's finish line.
- The files or area it owns, with checkout, branch and base.
- The settled decisions and contracts it follows, and its dependencies.
- Starting evidence and links.
- The workflow, environment and runtime, plus the playbook rules that apply,
  because cloud agents cannot read Brendan's files.
- What to hand back, and when.

An RMR Lead brief follows the `rmr-factory` skill: it names the ticket or the
owner and adds no limits Brendan did not ask for.

## Judge the work

A member's handback is a claim. Before marking a unit done:

- Read its diff, MR, pipeline and open threads yourself.
- Have a fresh agent that did not write the code check the code-ready head
  against the unit's finish line on the real artifact. A rebase or small fix
  needs one re-check; a wording-only change needs none.
- Block only for a failing check at the head or a bug a user would hit. Send
  fixes back to the owner, and file a problem `main` already has as a
  follow-up.
- Keep evidence from an earlier head labeled with that head.
- Run app stacks and installs on a member's own environment. `dew-team` hosts
  T3 and the bridge, and a full stack there exhausts its memory and restarts
  the workspace.

## Keep it moving

- Set the wake before ending a turn while members are working. For Factory
  runs it is the `rmr-factory` bridge: own the run with `relay.py` and watch
  each of its MRs with `relay.py watch-mr`, and the bridge wakes the thread
  when something changes, so add no timed wake. For members that send no
  events, use a T3 scheduled task, or `/loop 1h` in Claude Code. A promise to
  check later is not a wake.
- At each check, read every member's side effects: commits, pushes,
  pipelines, MR state and run status, not its status text. A member is stuck
  when it errors, cannot take a turn, or shows nothing new for longer than its
  kind of work normally takes. Replace a stuck member at once with a fresh one
  briefed from the record.
- When an MR in a stack merges, have the next MR's owner merge main into it at
  once, then check its diff and `has_conflicts`. A squash merge leaves the next
  MR conflicted, with the merged MR's changes still in its diff.
- A member waiting on a question is not stuck. Answer it when the answer is
  inside the approved scope; otherwise put it in the catch-up with your
  recommendation.
- Brendan may open any member's thread and direct it himself. At the next
  check, read what changed and update the record.
- On "stop" or "hold", tell every member to stop writing and report where it
  stands. Keep their briefs until he releases them.

## Report

Report with the `catch-up` skill, including its quiet-turn rule. Bring each
decision to Brendan once, when it first comes up. Repeat open decisions only
in a numbered list at 08:00, 12:00 and 16:00 Mountain time, in the format of
"The list" in the `rmr-factory` skill's `references/arbiter.md`, from a T3
scheduled task bound to the thread. The project ends when its finish line is
checked on the real artifact: send a final catch-up, end the list and any
timed wake, release the Factory runs the thread owns, and unwatch its MRs.

Read [host coordination](references/host-coordination.md) when choosing how to
start members and collect their results on Codex, Claude Code or T3.
