# Product development

New or changed app behavior, APIs, UI, schemas or infrastructure, RMR public
API v3 work included. The work is shaped here with Brendan, then built by RMR
Lead's team.

## 1. Shape it with Brendan

Work still being designed stays in this thread until Brendan agrees the design
and has seen a mock. A deadline does not skip this step.

- Name the data shape first: entities, keys and which module owns each write.
  In Redo, design the public operation in `redo/public/v3` before any internal
  RPC (see `AGENTS.local.md`).
- For UI, show mock variations before building, with minimal text on screen.
- Settle open decisions with the `grilling` skill. When the change spans more
  than one owner or flow, draw it with Redo's `architecture-review` skill.

Done when Brendan has agreed the design and seen the mock.

## 2. Hand it to RMR Lead

RMR Lead is the Redo agent `rmr-factory`. It hands work to its members, such as
RMR Engineer for product changes and Porter for public API migration work.
Load the `rmr-factory` skill and start the run with its `relay.py start`.

The brief carries the outcome, the acceptance requirements, the evidence
already gathered and the decisions Brendan made: approvals, environment, Dev
Store, the agreed mock. When an investigation in this thread found the bug, put
its findings in the brief. The members' own instructions on Redo Agents set the
architecture, proof, approval and merge rules, so the brief does not restate
them.

Porter works from the RMR public API migration board and skips anything
another agent has claimed. A thread that hands v3 work to RMR Lead leaves the
board to RMR Lead and its members. A thread that implements v3 work itself
follows [the board's rules](references/rmr-public-api-board.md): claim the MR
or capability when you start, post your question before you stop to wait for
Brendan, clear it once he answers, and release the claim when the work merges
or is dropped. Only the thread that owns the work posts, never its subagents.
This applies to threads that started before the rule too.

Done when RMR Lead has the run and this thread handles its events through the
`rmr-factory` skill.

## Keep it local

Product work stays in this thread when it continues an established local task
or when Brendan chooses local implementation. Use the active Redo checkout's
`.agents/skills/rmr-engineer/SKILL.md`, its `cloud-buddy` skill for every
build, test and runtime check, and its `architecture-review` skill for the
plan and the implementation walkthrough. Keep the walkthrough local unless
Brendan asks to publish it.

- If the active branch predates the skill, read it and its references from a
  freshly fetched `origin/main` with read-only Git. Keep the task's checkout,
  branch and environment.
- Brendan's Cloud Buddy and environment rules are in
  [validation and data](references/validation-and-data.md).
- While a branch is shared, merge only and never force-push: fetch and merge
  remote commits first. `buddy.sh push` uses `--force-with-lease`, so on a
  shared branch push normally with its hook switches
  (`REDO_FAST_HOOK_PRETTIER=0 REDO_FAST_HOOK_ESLINT=0`), then request the
  standing checks on the new SHA with `buddy.sh ask`.
- If the selected Dev Store cannot be restored or reached, mark the dependent
  checks blocked. Never swap in seeded data and call the original case passed.
- A change to a shared skill or playbook needs its own authorized MR. Change a
  memory folder only on an explicit request.

## Evidence on the MR

This applies to every MR Brendan reviews, local or from RMR Lead's team.

- Put the validation results and evidence on the MR before handing it off for
  review. For visible UI, upload inspected screenshots or a short recording,
  with before and after captures of the same input when they help, and label
  mocks as mocks. For backend, query or script changes, attach regression
  results, script output, database readback and any required plans or
  measurements. Start no UI to capture behavior a screenshot cannot prove.
- Include the tested SHA, runtime, fixtures, commands, expected versus observed
  behavior, and remaining gaps. Put long evidence in a linked comment. Label
  older evidence with the revision it ran on and never imply it was rerun on the
  current head.
- For a hands-on demo, give verified access steps without credentials and when
  access was last verified, and keep durable captures on the MR as well.
- Reopen the saved MR and check that its attachments and links render.

Posting evidence does not authorize CI gates, ready state, merge or deploy.
