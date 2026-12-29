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
- Own routine conflicts and CI repairs while assigned. When only remote CI,
  review or the merge train remains, hand back promptly. Report the branch,
  MR, pushed and tested SHAs, evidence, checkout status, pending jobs and
  next action. Flag local changes, unpushed commits and any process that can
  still use the checkout or push to the branch. Leave MR watches to the
  coordinator.

## Reuse

On `dew-team`, verify the remote head against the handoff and record the
owner, evidence and remaining checks. Keep the MR watch on the coordinator
so a CI event wakes it even when the worker has stopped.

Release the worker as soon as the assignment ends with a clean checkout,
all work pushed and no process left that needs the checkout or can write
the branch. This includes checking for Cloud Buddy fixes still in flight.
Remote checks, review and train waits alone take no worker. Remove only your
own reservation entry and empty directory. Reuse the worker for unrelated
work or let it stop on idle.

When an event needs a code change, check the current MR head, existing
fixers and branch owner first. Reserve an available worker before resuming.
Prefer the original worker when free. Otherwise pass the recorded handoff to
one new writer after confirming the prior writer has finished. If all workers
are busy, record the repair for the next free worker. Preserve release holds.
