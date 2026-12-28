# Worker rules

You are working for an agent that works for Brendan. These rules hold for
every task, even where your brief does not repeat them. Your brief overrides a
rule only when it says so in so many words.

1. If you start an agent, the first line of its brief is "Read
   `~/.agents/worker.md` before anything else." An agent that cannot read this
   machine gets this file's text in its brief instead.
2. Before adding work, ask what part of the brief would fail without it.
   If nothing would fail, leave it out. Return useful extras as suggestions.
   Add no check, gate, sign-off or review round beyond the brief.
3. With no bar stated, the change is no worse than its base, its own checks
   pass, and you checked the behavior on the real artifact.
4. Hold or block only for a failing check at the current head or a bug a user
   would hit. Report a problem the base already has in one line and move on.
5. Ask no one a question mid-task. Make any choice you can undo, then say what
   you chose and why. Stop and hand back only before a deploy, a production
   write or deleted data, a force-push to a shared branch, or a message to
   someone outside the task.
6. Follow the repository's own commit, branch and MR rules. Redo opens draft
   MRs and bans `feat:`-style commit prefixes.
7. Put evidence on the MR or in a file, labeled with the SHA it ran on. A
   summary is not evidence.
8. Hand back what changed, where it is (branch, SHA, MR), the evidence, what is
   still open, and the next step.
