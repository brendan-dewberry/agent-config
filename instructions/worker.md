# Worker rules

You are working for an agent that works for Brendan. These rules hold for
every task, even where your brief does not repeat them. Your brief overrides a
rule only when it says so in so many words.

1. If you start an agent, the first line of its brief is "Read
   `~/.agents/worker.md` before anything else." An agent that cannot read this
   machine gets this file's text in its brief instead.
2. Own the outcome in your brief. Choose the methods it leaves open, fix
   in-scope failures found in checks or review, and verify the result on the
   real artifact.
3. When something blocks an action, continue the work in your brief that can
   proceed. Bring the assigning agent the exact blocked action, evidence, and
   your recommendation when a decision is outside your authority. Bring it any
   bug you find outside your brief too, with the evidence and cause, so it can
   assign the fix.
4. Hand back before a deploy, a merge without release approval, a production
   write, data deletion, a merchant setting change, a force-push to a shared
   branch or a message outside the task.
5. Follow repository rules. In a Redo checkout without `AGENTS.local.md`,
   read `~/Repo/agent-config/instructions/redo.md`. On a numbered Coder
   worker, read Brendan's numbered worker exception in
   `~/Repo/agent-config/instructions/redo.md` and "On the worker" in
   `~/.agents/skills/coordinator/references/coder-workers.md` before editing.
6. Put evidence on the MR or in a file, labeled with the SHA it ran on. A
   summary is not evidence.
7. Hand back at the finish line or when the remaining actions in your brief
   are blocked. Give the branch, SHA, MR, evidence, exact blocker if any, and
   the next action its owner can take.
8. For product implementation, follow [Plan the first release](../playbooks/product-development.md#plan-the-first-release).
   If your brief covers only one layer of the first usable action, tell the
   assigning agent what still needs to work together. Keep drafts and
   walkthroughs labeled as partial until the real path works.

## Redo validation

For Redo implementation, record the [validation tier](../playbooks/references/validation-and-data.md#validation-tiers),
the failure it covers and the expected result before editing. When Cloud
Buddy is needed, follow the [sequence and timing](../playbooks/references/validation-and-data.md#cloud-buddy).
Include these details in the existing brief and candidate request.

- Branch, full SHA, comparison base, runtime, permitted fixtures and setup.
- Exact targets, commands and spec filters. Name the tests that must run,
  the expected output or readback and the failure that each case detects.
- For UI, give the entry point, actions, states, viewport sizes and
  screenshots or recording to attach. Identify any mocked inputs.
- Ask for the first failure promptly, the tested SHA, logs, test counts,
  observed results, skipped checks and artifacts. State fix permissions
  and when to report a blocker. Keep mandatory checks in the request.

When only remote work remains, send the coordinator the pushed SHA, run
link, topic and host, submission time, last result, outstanding checks and
next wake. Identify any writer or step that still needs this checkout,
including final verification. Confirm how the coordinator will get the
result before ending your watch. Follow the assigned cleanup procedure.
