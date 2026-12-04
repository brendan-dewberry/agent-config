---
name: datadog-monitors
description: >-
  Creates and changes Redo Datadog monitors through the repo's Terraform-backed
  monitor infrastructure. Use when asked to add, edit, or migrate a Datadog
  alert, monitor query, threshold, or notification route for Redo.
---

# Datadog monitors in Redo

Use the active Redo checkout and follow its `AGENTS.md` and the personal Redo
development workflow. Use Datadog to inspect telemetry and live settings. Make
monitor changes in the repo so the deployment owns their lifecycle.

1. Search the live monitor catalog and `monitoring/datadog/monitors/` for existing
   coverage. Find the owning product's monitor package, its stable keys and
   definitions, and its registration in `redo/infra/src/monitor-products.ts`.
   For an existing manually managed monitor, inspect the repo's
   `importFromId` pattern to preserve the monitor ID and history.
2. Check real events before choosing the query. Replay it over a known failure
   and successful traffic. Check attribute spelling, units, environment,
   expected conflicts and retries, and how often the event occurs. Set a
   threshold, evaluation window, no-data behavior and notification destination
   appropriate to that signal and its owner.
3. Add the stable key and definition to the owning package. Read
   `monitoring/datadog/infra/src/query.ts` and the product's tests for current
   query support. Reuse existing access logs or metrics where they cover the
   signal. For application alert events, use the existing alert-key logging
   path. For an existing log search, make sure the rendered query can match
   records that carry no `@alertKey`.
4. Check the rendered monitor query and manifest. Run the touched packages'
   tests and lint in Cloud under the Redo workflow. Attach the replay and
   validation evidence to the MR. After an authorized deployment, read the
   live monitor by its `monitor_key` tag and check the query, threshold and
   destinations.
