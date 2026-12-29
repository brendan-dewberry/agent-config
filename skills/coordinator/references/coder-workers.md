# Coder workers

`dew-team` coordinates. `dew-01` through `dew-05` are interchangeable
implementation workers. Use any available worker, regardless of size.
Each keeps one checkout at `/home/coder/project`. A branch has one writer
across all hosts. Two branches being edited at once need two workers.

## Assign from dew-team

1. Check the project record, existing branch owner and T3 activity. Resume
   the owner when possible. Keep explicit holds, release decisions and
   selected environments. A stopped agent can have unpushed work.
2. Resolve the workspace by name in `t3_environment_links`. Read its machine
   pressure, find the project by checkout path and inspect its threads,
   including delegates. Prefer a reachable, idle worker. For a stopped,
   missing or signed-out worker, follow the [setup guide](../../../tools/coder/README.md#implementation-workers).
   Verify the assigned provider on that worker. Codex and Claude Code
   sign in independently. A missing sign-in blocks only that provider.
3. Reserve the worker on `dew-team` before dispatch. Under
   `~/Documents/coordinators/coder-workers`, use `mkdir` on the worker name
   without `-p` and write the project record path, branch and owner inside.
   If the directory already exists, check its owner and use a different
   free worker for unrelated work. Reconcile an abandoned reservation
   against the thread, checkout and pending checks before reclaiming it.
   Pass the task details in the brief. Worker disks cannot read the
   coordinator's project record.
4. Use `delegate_task` with the worker's environment and project IDs,
   the selected subscription model and shared checkout isolation. Include
   the expected workspace, config revision, branch, base, task record,
   evidence required and remaining authority in the brief. Record the
   returned task and link. Follow the host's completion instructions.
   A full pool means the next independent assignment waits for a free worker.

## On the worker

- Confirm the assigned workspace, personal rules revision and repository.
  Run [check-worker.sh](../../../tools/coder/check-worker.sh) with the
  workspace name and expected config commit on first use or after setup
  changes. Report gaps and continue work that needs no missing access.
  Inspect status, local commits and outstanding work before changing
  branches. Report unexpected changes to the coordinator and preserve them.
  Use the existing checkout only. Fetch the current remote base before
  branching. For resumed work reconcile the existing remote and local heads.
- For Redo product work follow [Keep it local](../../../playbooks/product-development.md#keep-it-local)
  with the `rmr-engineer` skill. Use its single-checkout cloud host rules.
  Brendan selects Cloud Buddy for all application checks, including Bazel
  and generation, even on a Coder host.
  Keep the topic with its MR. Report failed access or a spend stop and
  continue independent work. Keep static instruction checks local.
- Own routine conflicts and CI repairs. Return the branch, commit, MR,
  tested revision, evidence, any gaps, next action and checkout status.
  Identify unpushed commits and any pending Buddy or review work.

## Reuse

The coordinator checks the artifact and records the handoff. Keep ownership
while a writer or pending job can still change the checkout or branch.
Once the checkout is safe to reuse, remove only your own reservation entry
and empty directory. Keep the project record. Let the worker stop on idle.
When resuming, verify the same checkout and current head before writing.
