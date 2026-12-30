# Validation and data access in Redo

Redo's policy for choosing proof depth and database access is
`.agents/skills/rmr-engineer/references/validation.md` in the active checkout.
Use it for proof depth. The [data maintenance playbook](../data-maintenance.md)
overrides its Cloud requirements for manage scripts and backfills. For other
work, follow the Cloud rules in `AGENTS.local.md`. Existing API tools and the
bounded queries below can run locally.

Brendan's additions follow.

## Validation on numbered Coder workers

Choose a check that directly proves the intended result. On `dew-01` through
`dew-05`, run dependency-free static checks locally. For example, use
`git diff --check`, shell syntax checks, or a short standard-library script
that checks the actual diff or generated files.

For changed-file formatting, run Redo's existing
`bash tools/lint/fast-lint.sh --check -- <paths>` from the assigned checkout.
Pass only the changed paths. The command also runs the applicable static
lint checks and can populate the repo's pinned tool cache. To apply fixes,
use `--fix` on files you own and review the resulting diff. If a check
needs a missing application dependency or Bazel, run it in Cloud.

Reuse GitLab CI evidence when the required job or test ran on the current
candidate and covers the change. Use Cloud Buddy for required pre-push
checks beyond the local checks above, missing CI evidence, and runtime
proof that needs its own environment. Verify the actual job or test result.
Record the command or CI job, tested revision, result and any remaining
check. Keep Git hooks and all required checks, reviews and release gates.

## Cloud Buddy

- For local implementation, start or reuse the buddy when code needs Cloud
  checks or execution. A buddy does not imply a Dev Store or a browser. Docs and
  skills that need only static checks need no buddy.
- Give each MR its own buddy topic and send that MR's later pushes to the same
  topic. When several MRs are ready at once, such as a stack, start one buddy
  per MR so their checks run side by side.
- Start a round only on a final head: self-review done and its fixes
  committed. A push during a round supersedes it and discards its results, so
  wait for the report and batch fixes into one push.
- Record the validation choice, its reason, the required checks, the data
  source and the expected result in the task plan or brief. This adds no
  approval gate and waives no repository requirement.

## Environments

- The regular environment `Gitlab Redo Repo Local Dev` does not start the app
  stack on boot. Check its current availability before dispatch. A Dev Store
  environment may start services during boot even under `Runtime: none`.
- When live proof needs a Dev Store and none was selected, use
  `Dev Store: dewberry-dev (brendan, shared)`. Look up its exact name in the
  Redo Agents workspace catalog, even when the personal-default lookup returns
  nothing. Ask only if it is unavailable or inaccessible.
- Preserve selected environments, stores and running stacks. Never switch
  stores, restore data or stop another stack to save cost.

## Waypoint query

On Coder, run `waypoint-query '<query>'`. It sets read-only mode and a
20-second statement timeout. If the workspace lacks access, report that
limit. The [Coder guide](../../tools/coder/README.md#waypoint) covers setup.

Brendan's Mac reaches Waypoint over Tailscale with the local `psql`. Take the
DSN from the checkout's `conf.sh` (`CRDB_URL` or `CRDB_UPSTREAM_URL`, whichever
points at `waypoint-db`) and run each lookup read-only:

```sh
psql "$DSN" -c "SET default_transaction_read_only = on" -c "SET statement_timeout = '20s'" -c "<query>"
```

`pgmask-query`, `~/.pg_service.conf` and the MongoDB MCP do not reach Waypoint
from the Mac, so start with `psql`. Collections served by CongoDB (listed in
`data-sys/congodb/collection-settings/src/production-values.ts`) are CRDB
tables here. Find the table and columns in
`data-sys/congodb/schema/src/schema-registry.ts`, and match a BYTES `team` or
`mongo_oid` with `decode('<24 hex>', 'hex')`.
