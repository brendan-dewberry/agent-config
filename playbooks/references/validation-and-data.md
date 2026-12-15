# Validation and data access in Redo

Redo's policy for choosing proof depth and database access is
`.agents/skills/rmr-engineer/references/validation.md` in the active checkout.
Read it when planning checks. All Bazel commands, builds, type checks, lint,
generation, dependency installation and application tests run in Cloud, quick
checks and manage scripts included. Local work is source editing, Git, static
document and config checks, existing API tools and the bounded queries below.

Brendan's additions follow.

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
`mongo_oid` with `decode('<24 hex>', 'hex')`. When a manage script needs Bazel,
run it in Cloud and export its exact SQL and parameters for the local check.
