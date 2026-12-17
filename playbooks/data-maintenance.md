# Data maintenance

A bounded operational repair: cancelling obsolete records, repairing
inconsistent rows, backfilling an existing field. It covers the manage script
and its script-specific helpers. Reusable changes to application behavior are
product development and ship separately.

1. **Set the repair scope.** Trace the current behavior and reuse the existing
   manage tools, domain services and repositories. Load the checkout's
   `manage-script-write` skill for a mutation script, plus any query or domain
   guidance that applies. Give a short plan in chat or the task record: target
   environment, selection rule, exclusions, intended effects and verification.
   No architecture approval or walkthrough comes before coding.
2. **Run manage scripts and backfills locally.** Use Brendan's Mac for the
   entire run, including Bazel builds, type checks, lint, generation, tests,
   dry runs, authorized writes and verification. The Mac has Waypoint access.
   Keep the work local without a Cloud Buddy push or a one-time exception.
   If local access fails, diagnose it here. See
   [validation and data](references/validation-and-data.md) for proof depth
   and connection details.
3. **Prove the real risk.** Run the touched package's build, type and lint
   checks, then exercise the selection and exclusions read-only against the
   intended data. Prefer existing checks and small scratch probes. Add a
   focused test only when it would catch a plausible repair-logic failure that
   types, existing tests and the dry run miss. A dry run proves selection, not
   that writes work; prove the mutation on a small disposable fixture when it
   matters. Repository-mandated checks still apply.
4. **Make the run reviewable.** Default to report-only and give mutation
   scripts a `--readonly` mode. Produce counts and record IDs, explain
   ambiguous exclusions, and limit apply mode to the reviewed scope. Recheck
   eligibility before each write, inside the same transaction or locks as the
   existing domain operation when concurrent work matters. Record an actor and
   reason, show progress and print a result report. Make retries and partial
   runs safe, with a recovery or rollback path where one exists.
5. **Apply the authorized repair and verify it.** A production write needs
   authorization for its specific target and effects; approval to investigate
   or to build the script does not cover applying it. An existing cleanup
   authorization carries forward when the dry run matches its scope, so routine
   batches need no new ask. Ask again only when effects are ambiguous or the
   repair grows past that scope. After applying, read back the affected records
   and check both the intended result and the protected exclusions. Report
   changed, skipped and failed counts and any remaining work.

A cleanup request for some records never implies permission to change merchant
settings, contracts, schedules, inventory or billing policy elsewhere. Keep the
selected environment, and start, seed, restore or replace a service stack only
with the repository's required authorization.

This path needs no product-development architecture approval, hands-on demo or
full application validation, and an authorized repair runs without a draft MR,
deploy or release pipeline. A script that gets committed or shared follows the
repository's normal version-control and review rules.

Done when the read-back confirms the intended result and the exclusions, and
the counts are reported.
