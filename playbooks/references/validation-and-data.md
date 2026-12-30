# Validation and data access in Redo

Redo's policy for choosing proof depth and database access is
`.agents/skills/rmr-engineer/references/validation.md` in the active checkout.
Use it for proof depth. The [data maintenance playbook](../data-maintenance.md)
overrides its Cloud requirements for manage scripts and backfills. For other
work, follow the Cloud rules in `AGENTS.local.md`. Existing API tools and the
bounded queries below can run locally.

## Validation tiers

For Redo product work, choose the smallest tier that covers the credible
failures before editing. Check it again against the final diff. Combine the
proof for all affected paths. A Billing form that changes prices needs both
the browser and money checks. Increase coverage when the impact is unclear.

| Tier | Change | Evidence to collect | Feedback target |
| --- | --- | --- | --- |
| 0 | Docs or configuration with only static effects | Check links, syntax and the installed or rendered result as applicable | 10 seconds |
| 1 | Isolated logic or copy | Changed-file checks, affected types and focused tests. Include localization and visible UI evidence when applicable | 1 minute |
| 2 | Backend behavior, API or persistence | Affected builds and integration tests for the actual caller, including error cases and stored results | 3 minutes |
| 3 | UI or interaction | Exercise the changed screen and inspect captures. Use mocks only for presentation. Prove saves with a real service and reload or readback | 5 minutes |
| 4 | Money, migrations, authorization or isolation | Reproduce the specific risk, such as stale approval, cross-tenant access or migration replay. Verify allowed and rejected cases and resulting data where relevant | 10–15 minutes |

These targets measure time to useful feedback. Keep all repository checks,
including required generation, downstream coverage, pre-push checks and
approval gates. A fast result never waives missing proof.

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

1. For code needing Cloud, warm the required targets and runtime while
   implementing when the branch is available. Use one topic per MR, reuse
   its VM for fixes, and run independent MRs concurrently. Use `Runtime: none`
   for checks without an app. Static-only work needs no Buddy.
2. During iteration, use local checks allowed on that host and ask for a
   focused Cloud check when its answer changes the implementation. Keep
   the full round for the reviewed candidate. A quick round is partial.
3. Self-review the diff, batch fixes and commit. Send one request for that
   candidate using the [push rules](../product-development.md#keep-it-local). Include the
   standing checks and the worker's cases together. Send corrections to
   the active round with `buddy.sh steer`. Each `ask` queues another round.
   Check progress through status and logs. Avoid superseding a useful run.
4. Verify each result against the actual command, exit status, expected
   tests executed, observed behavior and [MR evidence](../product-development.md#evidence-on-the-mr).
   A zero-test run leaves the case open. After a fix, rerun affected and
   invalidated checks and the required final suite. Require `buddy.sh verify`
   on the final tree when using Buddy. Keep stale results labeled by SHA.

## Validation timing

Measure from Buddy submission, including queue time. Use the existing
watch and logs for these checkpoints while work is pending. Hand off the
original start time when the coordinator takes over.

| Elapsed | Action |
| --- | --- |
| 2 minutes | Confirm the candidate started or identify the queue and what runs ahead of it. |
| 5 minutes | Check the latest command, elapsed time and first useful result. |
| 10 minutes | If progress stalled, inspect cache access, service readiness, fixtures and competing commands. Fix the cause before retrying. |
| 15 minutes | Report abnormal delay to the coordinator with the last progress, evidence, recovery action and next check. |

Let progressing checks finish. Elapsed time alone never passes, cancels
or retries a check. Record time to first result, total elapsed time and
any retries with the final verdict.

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
