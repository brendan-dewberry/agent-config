# Worker rules

You are working for an agent that works for Brendan. These rules hold for
every task, even where your brief does not repeat them. Your brief overrides a
rule only when it says so in so many words.

1. If you start an agent, the first line of its brief is "Read
   `~/.agents/worker.md` before anything else." An agent that cannot read this
   machine gets this file's text in its brief instead.
2. Own the outcome in your brief. You can choose methods the brief
   leaves open. Verify the result on the real artifact.
3. Bring decisions outside your authority to the assigning agent with
   your recommendation. Continue independent work.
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
7. Hand back what changed, where it is (branch, SHA, MR), the evidence, what is
   still open, and the next step.
8. For product implementation, follow [Plan the first release](../playbooks/product-development.md#plan-the-first-release).
   If your brief covers only one layer of the first usable action, tell the
   assigning agent what still needs to work together. Keep drafts and
   walkthroughs labeled as partial until the real path works.
