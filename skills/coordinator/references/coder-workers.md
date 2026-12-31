# Coder workers

Only `dew-team` assigns the numbered pool. Each of `dew-01` through
`dew-05` has one maintenance checkout at `/home/coder/project` and
up to four linked T3 worktrees for implementation. Keep one writer per
branch across all hosts. A task keeps its slot until its head is
validated, then releases it while waiting on a merge or a person.

## Provider

Use Brendan's **Claude Code subscription** for new assignments on the numbered
workers unless he specifies another provider. Apply the rule to the remote
dispatcher, its local implementation child and maintenance tasks. For each
`delegate_task`, set `target.providerInstanceId` to `claudeAgent` and
`target.model` to the destination's Claude model ID for the role in
[Delegate](../../../instructions/AGENTS.md#delegate). Include both selections
in the dispatch brief. Record the provider and model T3 actually ran.

If Claude is unavailable, use another available Claude worker or report the
blocker. Switching to Codex requires Brendan's explicit choice. Keep running
assignments and separately selected Cloud Buddy models unchanged.

## Assign from dew-team

1. Read the project record, existing owner, current MR head and holds.
   Check `workers status` on dew-team for reservations, including previous
   whole-host claims. An empty reservation list alone proves nothing about
   availability. Resolve the host in `t3_environment_links`, check pressure,
   current threads including delegates and the T3 project at the primary
   checkout. Prefer an idle host before filling a second slot. Stagger
   checkout creation on a busy disk. Verify the selected subscription. For missing access, see the
   [setup guide](../../../tools/coder/README.md#implementation-workers).
2. Before using a host, reconcile its physical inventory with reservations.
   Get `workers reconcile` on the host via a shared, read-only maintenance
   task at the primary checkout. Reuse that inventory within a dispatch
   wave, counting pending starts. Include detached and stale entries.
   If an assignment, checkout or writer is unexplained, recover it first.
   With four linked trees or reservations, pick another host. If all slots
   are busy, put the task in the project record for the next handoff.
   If a stopped worker with usable capacity is blocking ready work, follow
   [Start for capacity](#start-for-capacity).
3. Run `workers claim HOST BRANCH OWNER RECORD` on dew-team. Supply the
   coordinator thread and absolute project record path. Save the returned
   id and slot. The [CLI](../../../tools/coder/workers) serializes claims
   and rejects duplicate branches. Reserve before launching, even on retries.
4. T3 rejects worktree isolation on a cross-machine delegation. Send
   a shared `delegate_task` to the numbered worker's environment and
   primary project to dispatch the assignment. Authorize the dispatcher
   to start the local implementation child. Verify the claim is active in
   `workers status` on dew-team and include that one reservation in the
   brief. Include the provider and model, config revision, base, evidence,
   validation plan and authority. Supply a Cloud Buddy topic when needed.
   Point to the numbered worker exception
   in [Brendan's Redo rules](../../../instructions/redo.md#numbered-coder-workers).
   Run `workers attach ID TASK` with the returned remote task id.
   Record the task and child links in the project record.
5. The dispatcher keeps the primary checkout read-only.
   [Verify the dispatch](#verify-a-dispatch) before starting the child.
   Check the supplied host and slot against local `workers reconcile`.
   Return to the coordinator if the claim is missing or closed, the host
   differs, the slot is taken or a worktree is unexplained. Use
   `delegate_task` locally on that worker with `isolation: "worktree"`,
   omitting the environment id. Pass the reservation, the numbered worker
   rules path and the implementation brief to exactly one child. Only T3
   prepares a checkout. Follow T3's completion instructions and return
   the child's evidence. If dispatch fails at either step, verify whether
   a tree or task exists before release. Never fall back to writing in
   the shared checkout.

## Start for capacity

A dew-team project coordinator can start one of Brendan's numbered Coder
workspaces when ready work has no usable slot, including when merged slots
must be reclaimed to meet demand, or when an assigned writer needs its
original workspace. The Factory Butler identifies capacity blockers and hands
them to the coordinator who owns that work. That coordinator owns the start.

Check the exact `brendan/dew-0N` workspace with authenticated Coder access.
Start only after Coder confirms it is stopped and the start complies with any
hold, template requirement and budget. Record the reason and stopped build ID
before starting. A pending or in-progress start is already owned.

On dew-team, use the shared credential at
`~/.config/factory-butler/coder-worker-token` and the worker UUIDs in
`~/.config/factory-butler/coder-worker-ids.json`, keyed by worker name. Read the
token inside the command and send it in the `Coder-Session-Token` header to
`https://code.redo.run`. Keep the value out of command arguments and output.
Use the build endpoints because workspace lookup fails with scoped credentials
on this Coder version.

1. Read `GET /api/v2/workspaces/<uuid>/builds?limit=1`. Match the build's
   workspace ID, name and owner to the recorded UUID and `brendan/<worker>`.
   Confirm the latest build has status `stopped` and transition `stop`.
2. Recheck that build immediately before starting. Send one
   `POST /api/v2/workspaces/<uuid>/builds` with `transition: "start"` and
   `template_version_id` from the stopped build. Leave the existing parameters
   in place. A budget or template rejection blocks the start. If the request
   times out or returns a conflict, read the current build before deciding
   whether another attempt is needed.
3. Verify the returned build ID is the current running build, confirm T3
   answers, and reconcile the original checkouts before dispatching or resuming
   work. A start alone frees no reservations. An interrupted branch stays
   with its recorded sole writer.

If the shared credential is unavailable, one bounded Claude Haiku maintenance
delegate on Brendan's linked Mac may use its existing login and
`coder start brendan/<worker>` after the same eligibility checks. An
unreachable T3 tunnel alone leaves build state unknown. Preserve reservations
and record any access gap in the project record.

## Verify a dispatch

Only dew-team reads the reservation database. On the worker, use the
local T3 thread list to find your current thread. Read its T3 metadata.
For a local child, follow its parent to the dispatcher on this host.
The dispatcher's `delegatedFrom.environmentId` must match dew-team
(`5d3bac2b-e7bf-4f82-8f0e-2ba2b3ce1f5b`) and `delegatedFrom.threadId`
must match the reservation owner. A reverse T3 link is unnecessary.

If either value is missing or differs, return the discrepancy to the
coordinator. A matching dispatch and local inventory allow the reserved
slot procedure under [the numbered worker rules](../../../instructions/redo.md#numbered-coder-workers).
The assignment grants no extra release or other permissions.

## On the worker

- Read [Brendan's Redo rules](../../../instructions/redo.md) in every
  linked checkout. Brendan's exception covers only numbered pool assignments
  created by T3. Keep the primary checkout for read-only maintenance.
  Verify your workspace and config. Run
  [check-worker.sh](../../../tools/coder/check-worker.sh) with host and
  config SHA on first use and after setup changes. Report access gaps.
- From the linked worktree root run `workers bind ID HOST SLOT BRANCH`
  before editing. Stop if it fails. Use only that path. Check branch, status,
  local commits and current remote base. For an existing branch reconcile
  the remote head with local work first. T3 may generate a branch name.
  Fetch the base as directed in the Redo rules. Confirm the intended topic
  and base before editing. Preserve unexpected work and report any
  mismatch to the coordinator. No shared Git config
  changes, global cleanup, or switches in another checkout.
- Follow [Keep it local](../../../playbooks/product-development.md#keep-it-local).
  Use the [numbered worker validation rules](../../../playbooks/references/validation-and-data.md#validation-on-numbered-coder-workers)
  for formatting, static checks and CI evidence. When Cloud Buddy is needed,
  include the assignment id in its topic because topic state is shared across
  worktrees. Keep Git hooks intact. Report any check you cannot run.
- Checkpoint cohesive changes on the task branch and push recoverable work
  early under the usual validation and review rules. Only pushed commits
  are recoverable from GitLab. Never assume a restarted worker preserved
  the tree. Keep the normal stop and pause rules.
- Hold the slot while implementation or validation needs the checkout.
  Use `wait-pipeline` and fix conflicts, CI failures and Bugbot findings in
  the same tree. Hand back when the current head passes its implementation
  checks, Bugbot has no unresolved finding, and only a merge, approval or
  decision outside the task remains. If a prerequisite blocks further work,
  the coordinator can agree to park a pushed checkpoint and finish its
  remaining checks when work resumes.
- End local and Cloud Buddy work before handing back. Give the reservation
  ID, path, branch, MR or stack, full pushed and validated SHAs, check
  evidence, clean status including ignored files, and any remaining work
  or writer that needs this checkout. For a parked branch, give the full
  pushed SHA and pending checks. The coordinator keeps the T3 MR watch
  and can resume from the pushed branch in another slot if needed.

## Reuse

On dew-team verify the handoff and remote head. Record remaining checks and
own the MR watch. Confirm the implementation task ended and no process,
including a Buddy fix, still needs the checkout or can write the branch.

1. Run `workers cleanup ID FULL_SHA` on the worker through a shared
   maintenance task outside the linked checkout. This removes only the
   registered clean tree after verifying its branch and live remote SHA.
   For a merged Redo MR, pass `--merged-mr IID` and use its full **source** SHA.
   The worker verifies the merged MR, registered branch and SHA with GitLab.
   If the source branch still exists, its head must match as well. GitLab's
   merged MR can prove the source head after automatic branch deletion.
   If interrupted after removal, retry with the same id and SHA.
   For a never-used tree only, `--unused` requires the original HEAD in
   both local main and the last fetched origin/main. It leaves the branch
   intact. Never force removal.
2. Check the returned id, path and SHA against the project record. Run
   `workers release ID EVIDENCE` on dew-team with the cleanup proof, or
   the verified absence of any checkout and writer after failed dispatch.
   Save the history in the project record. Assign queued repairs first.
3. On interruption or restart, compare `workers status`, T3 activity,
   `workers reconcile`, Git status and pending writes. Preserve uncertain
   local work. Reservations never expire by age. Resolve a missing checkout
   against the remote and last handoff. Reassign a repair to one available
   slot only after the earlier writer has stopped. Keep release holds.

### Factory Butler slot cleanup

The scheduled Butler reclaims numbered slots on the next pass after a
verified handback, including while an MR waits for approval or merge. A
coordinator can still clean up promptly at handoff. Skip cleanup the
coordinator already owns or has started.

1. Match the reservation, project record, worktree and its T3 writer. Verify
   the handback for the current full SHA and all branches and MRs covered by
   the reservation. Confirm the original writer and Cloud Buddy have
   finished, and that the coordinator and other agents have no pending use
   of the checkout. A preservation hold, local-only change, uncertain
   writer or unexplained checkout keeps the slot reserved.
2. Choose the proof for the bound branch. Use `workers cleanup ID FULL_SHA`
   for a validated handback before merge or a coordinator-approved parked
   checkpoint. Verify that the live remote branch tip matches the full
   handback SHA. For merged cleanup, verify every MR still covered by the
   reservation merged and use `workers cleanup ID FULL_SHA --merged-mr IID`
   with the bound MR's full source SHA. The MR proof covers a source branch
   deleted after merge. The coordinator keeps the MR watch and any release
   decision.
3. After two hours without a local edit, commit or checkout-dependent check,
   review any remaining reservation. When the handback is missing or
   ambiguous, record the last work, the exact blocker and the coordinator's
   next action. Ask that coordinator for a handback or preservation reason
   once per material change. Each preservation hold records a reason, owner
   and next review time. A missing or elapsed review time calls for a check
   with the owner. Elapsed time grants no cleanup or hold-release authority.
4. Recover any saved cleanup receipt before dispatching. Batch eligible
   reservations in one shared maintenance task per reachable host. Require
   the registered branch, inode, exact HEAD and clean status including
   ignored files. Match each receipt to the reservation, path and full
   source SHA before `workers release`. Read back the closed row and record
   the released slot and waiting owner in the Butler and project records.
   A missing checkout on its own leaves the reservation open. Notify the
   coordinator when the slot unblocks recorded ready work. The coordinator
   assigns the next writer.

### Interrupted before bind

If a child stops before `workers bind`, keep its reservation. Match the
finished child's T3 path and generated branch to the unassigned tree.
Verify the original SHA, a clean checkout including ignored files and no
remaining writers. Only for that verified unused checkout, have the
dispatcher bind the original reservation from its root, then run the
usual `--unused` cleanup from the primary checkout.
