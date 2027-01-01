# Brendan's Redo rules

Route each task with the rulebook (`~/.agents/AGENTS.md`) and its playbooks in
`~/.agents/playbooks/`. These rules apply in every Redo checkout.

## Execution

- Manage scripts and backfills always run on Brendan's Mac with Waypoint
  access. Follow `~/.agents/playbooks/data-maintenance.md` for local checks
  and execution.
- For other work, run all Bazel commands, builds, type checks, lint, generation,
  application dependency installation and application tests in Cloud. Use the
  [validation playbook](../playbooks/references/validation-and-data.md) to select
  evidence and decide when Cloud Buddy is needed. Docs, skills and config that
  need only static checks stay local.
- Local, bounded, read-only Waypoint queries through `psql` can supply
  database evidence; the commands are in
  `~/.agents/playbooks/references/validation-and-data.md`. PGMask access alone
  does not prove production performance.
- The implementation agent owns the code. Cloud Buddy returns evidence and
  pushes only the small fixes its skill allows. Put the personal rules and the
  validation choice in Cloud briefs, because ignored files do not travel with
  Git. Push with Buddy's helper and its hook switches, never `--no-verify`.
- If Cloud Buddy is needed and absent from the checkout, read the current skill
  from a fetched `origin/main` with read-only Git. Keep the active checkout and
  unrelated work as they are.

## Numbered Coder workers

Brendan authorizes this exception to Redo's single-checkout rule only
on `dew-01` through `dew-05`. A reserved T3 assignment may use one linked
worktree, up to four per host plus the maintenance checkout. Follow
[the slot procedure](../skills/coordinator/references/coder-workers.md#on-the-worker)
before writing. Keep the standard rule everywhere else. Never run local
Bazel or Bazelisk on these workers, including through wrappers or absolute
paths. Preserve Git hooks. If a hook needs Bazel, stop and report it.

Use the [numbered worker validation rules](../playbooks/references/validation-and-data.md#validation-on-numbered-coder-workers)
for changed-file formatting, standalone static checks and CI evidence.

## New worktrees and checkouts

For a numbered T3 slot, treat the prepared checkout as a placeholder.
Fetch `origin/main` before assigning the topic to that checkout. Elsewhere
fetch `origin/main` before creating a checkout. Start from that fresh revision.
Use a different base only when Brendan says so. If the fetch
fails, report the blocker instead of continuing from stale refs. Preserve
existing checkouts and uncommitted work.

## MR follow-through

| Rule | What checks it |
| --- | --- |
| The thread delivering an MR owns CI and review until another owner accepts the handoff. | Before ending the turn, confirm the current head's pipeline and an active T3 MR watch, or verify the accepted handoff. If work is held, record the blocker, owner, and next event. |
| When pre-CI checks pass and CI is the next step, start it on the current head. | For a draft held by `require-ready-for-ci`, add `ready-for-ci` and retry that job in the existing pipeline. Read back the queued or running pipeline, or its result if it already finished. |

## Queries on large tables

| Rule | What checks it |
| --- | --- |
| Prove a new or changed query on a large table before the MR is ready, Mongo-style queries included. Use the `cockroachdb-sql-write` skill, on the store with the most rows. Tests and a clean Bugbot review don't show a slow plan. | ReDONT's `crdb-large-table-query` rule asks for raw SQL plans. For a Mongo-style query, read the MR's evidence for the exact SQL, its production `EXPLAIN ANALYZE`, and the rows read for that store. |

## MR descriptions

- Aim for about 100 words on a straightforward change. Add detail for a
  meaningful risk or tradeoff.
- Leave out conversational history, file-by-file summaries, exhaustive test
  lists and unchanged behavior. Include ticket links and material validation
  limits.
- Keep generated HTML walkthroughs, such as `output/<task>/walkthrough.html`,
  as local review artifacts, out of commits and MR diffs.

| Rule | What checks it |
| --- | --- |
| For a behavior change, show one concrete action or input and what happens before and after. Include the command for a CLI change. Put the main validation result in the description. | Read the saved description by itself. Identify the original problem, the new result, and the evidence that the change works. |

## UI copy checks

| Rule | What checks it |
| --- | --- |
| When moving or rewrapping merchant UI copy, localize static Redo labels in the destination component. Keep merchant-supplied names as given. Use the Redo `internationalization` skill. | ReDONT's `untranslated-ui-copy` rule checks changed JSX, and `bazel run i18n` regenerates the catalogs. |

## Public API first

- Expose new functionality through the public API (`redo/public/v3`) instead
  of new internal RPCs. Redo's own apps call the same public operations an
  outside caller would.
- Add an internal RPC only when the public API cannot serve the need, and give
  the reason in the plan and the MR.
- Before designing a public operation, read `redo/public/v3/AGENTS.md` and load
  `.agents/skills/graphql-public-api/SKILL.md`. Design the data model first;
  the operation follows from it.

## RPC operations

- Prefer one RPC per independently invocable domain operation. Name it with an
  action and a resource, give it only the inputs that operation needs, and
  return an operation-specific result. Use a command or discriminated union
  only when one atomic transaction must accept different kinds of operation.
- Design each RPC as a standalone tool: canonical IDs, an explicit action, and
  enough returned state or identifiers for any caller, person or program, to
  choose the next step without learning another endpoint's command vocabulary.

## RPC files

- Put each RPC handler in its own kebab-case server handler file named for its
  endpoint, and register the lazy handler from that file directly. Never group
  several handlers in a domain-themed module.
- Keep each RPC schema definition in its own schema file too.
- Shared helpers belong in a separate service or utility module the handlers
  reuse. Keep a helper in a feature-local module only when more than one
  endpoint needs it.

## Functions

- Name functions with a clear, active verb phrase in camelCase, descriptive
  enough to show intent without opening the body. Name a helper for the
  operation it performs, not for the caller or feature that uses it: a helper
  that builds a Cockroach `PgClient` for a session is named for obtaining that
  connection, not for assignment capture.
- Keep each function to one responsibility. A workflow function reads as a
  short sequence of named domain steps.
- Extract cohesive decisions or operations into helpers named for their
  purpose. Avoid both long mixed-responsibility functions and tiny pass-through
  wrappers.
- Keep boundaries such as transactions visible: keep related reads and writes
  explicit, and pass the transaction into the helpers that take part in it.
- Return early for terminal cases, and group related inputs in a named object
  when a helper needs several values.

## Repository modules

- Keep database writes in repository modules dedicated to the table they own.
  Reuse an existing repository before adding one. Keep business rules and
  multi-table workflow coordination in services, passing the same transaction
  into each participating repository method.
- Give repository methods concise action names and let the module name the
  entity: `createSession`, `getSession` and `updateReceivingSource`, not
  `createItemProcessingSession`.
- Import repositories directly as module namespaces with descriptive
  PascalCase names:

  ```ts
  import * as ItemProcessingRepo from "./item-processing-repo";

  await ItemProcessingRepo.createSession(input, txn);
  ```

- Export individual functions from repository modules. Call them as static
  members (`ItemProcessingRepo.createSession`) instead of indexing, spreading or
  passing the whole namespace, so bundlers can tell which exports are used.
