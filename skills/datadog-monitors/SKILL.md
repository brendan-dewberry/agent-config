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
   query support. For log monitors on application events Redo controls, emit
   `alertKey` at the log call using the shared constant from the owning
   `*-monitor-keys` package. Keep the default query behavior so the monitor
   builder adds the `@alertKey` filter. Use structured fields for any further
   filtering. Keep the message text free to change.
4. Emit the key on the event the monitor counts. For a failure monitor, tag
   the failure. For a monitor that alerts when successful runs stop, tag the
   successful completion. Include an explicit no-work outcome only when it
   counts as healthy. Check rollout order so the monitor has keyed events
   available when it starts evaluating missing data.
5. Reuse existing metrics or structured access logs where they cover the
   signal. For logs without an application alert key, use
   `requireAlertKey: false` and match stable fields such as service, route,
   and status code.
6. For keyed monitors, test that the emitter uses the shared key for the
   intended outcome and that the rendered query matches it. Check the manifest.
   Run the touched packages' tests and lint in Cloud under the Redo workflow.
   Attach the replay and validation evidence to the MR. After an authorized
   deployment, read the live monitor by its `monitor_key` tag and check the
   query, threshold and destinations.
