# RMR public API migration board

Board: https://rmr-public-api-migration.fridge.redo.builders/. Its data is the
Fridge store `public-api-migration`. Porter, a Redo Agent, also works from it
and skips anything another agent has claimed.

## What to post

Pick a short slug for the thread, such as `grades`, and reuse it. The claimant
is `brendan:t3:<slug>` and the status document key is `t3:<slug>`. Use the
current UTC time for every timestamp.

**When you start.** Read the `claims` collection first. If someone else holds
the MR or capability and has not released it, stop and tell Brendan. Otherwise
write one claim per MR (`mr:<iid>`) or capability (`row:<row id>`, from the
`rows` collection), and the status document.

Claim, in `claims`:

```json
{"key": "mr:80857", "claimant": "brendan:t3:tracking", "label": "Tracking thread in T3",
 "mr": 80857, "since": "<now>", "lastSeen": "<now>", "note": "<what you are doing>"}
```

Status, in `agents`, key `t3:tracking`:

```json
{"agent": "t3:tracking", "name": "Tracking", "title": "<exact T3 thread title>", "threadId": "<T3 thread id, if known>",
 "state": "working", "task": "<one sentence>", "mr": 80857, "updatedAt": "<now>", "needsBrendan": []}
```

`name` is one to three plain words for the work. The board shows it under the
thread's circle.

**Before you stop to wait for Brendan.** Set `state` to `waiting` and add one
entry to `needsBrendan` for each question:

```json
{"text": "<the question, under 80 characters>", "detail": "<what Brendan needs to know to answer>",
 "recommendation": "<your recommended answer>", "mr": 80857, "since": "<now>"}
```

Any question puts the thread under "Needs you" on the board. When there is no
question, one entry for the MR with a `kind` puts it in the right place:

- `"kind": "review"` when the MR is ready, its pipeline passed and no review
  thread is open. Ignore a failed `redont-approval-check`, which fails until
  someone approves. Say in `text` who needs to review it.
- `"kind": "merge"` when GitLab's `detailed_merge_status` is `mergeable`.
  Replace the `review` entry with it.

Remove the entry when neither is true. A failed pipeline, an open review thread
or a conflict is work for the thread, or a question if only Brendan can settle
it.

Ask in the thread as usual too. Brendan answers there. Do not write to
`decisions`: RMR Lead hands those answers to Porter.

**Once Brendan answers.** Remove that entry, set `state` to `working`, and
update `task`, `updatedAt` and each claim's `lastSeen`. Refresh them again when
you push or finish a step.

**When the work merges or is dropped.** Add `releasedAt` to each of your
claims, set `state` to `idle`, and empty `needsBrendan`.

**When Brendan closes a thread.** Its status document has `state: "closed"`
and a `closedAt`, and the board hides it. Leave that document and its claims
as they are: never reopen it, add questions or `review` and `merge` entries,
or change its claims, even when the thread still has an unanswered question.
Only Brendan reopens one.

## How to write it

Call `fridge_list_store_documents` or `fridge_get_store_document` to read and
`fridge_upsert_store_document` to write, with `key` `public-api-migration`,
`collection`, `documentKey` and `value`. An upsert replaces the whole document,
so read it first and send back every field. Write only your own status document
and claims.

These tools are in the `redo-unified` MCP server. If your host does not have
them, use the Codex CLI, which is signed in:

```sh
codex exec --skip-git-repo-check -m gpt-6-luna -c approval_policy=never \
  -c 'mcp_servers.redo-unified.default_tools_approval_mode="approve"' \
  --sandbox read-only -o <output file> \
  "Using the redo-unified MCP, <exact tool, store, collection, key and value>. Change nothing else." < /dev/null
```

Allow it up to 7 minutes. Name the collections, because broad reads are slow.
If the write fails, say so in your reply and continue the work.
