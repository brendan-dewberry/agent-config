---
name: shopify-investigate
description: Investigate a Redo merchant's live Shopify store, read-only, through the `shopify__graphql_query` MCP tool. Use to see what Shopify currently holds (orders, fulfillment orders, products, inventory), which permissions or webhooks Redo has on a store, or why Shopify and Redo disagree.
---

# Shopify investigation

Compare three records of the same thing. The cause is usually where two of
them disagree.

| Record | Answers | Read it with |
| --- | --- | --- |
| Live | What Shopify holds now | `shopify__graphql_query` |
| Saved | What Redo believes | Waypoint through `psql` |
| Activity | What Redo did | Datadog and Temporal |

Name the record behind every finding. A saved value is evidence of what Redo
believes, never of what Shopify holds.

## The live tool

`shopify__graphql_query` belongs to Redo Admin Tools and is reached through
the Redo Unified MCP server, `https://mcps.redo.builders/mcp/unified`. It
takes `teamId` (Redo's Mongo team ID), `query` and optional `variables`, runs
against Admin API version 2025-10, and rejects mutations.

- It is the only route for live reads from a laptop. Direct calls with a saved
  token get a 403, because Shopify accepts the app's tokens only from listed
  addresses. Calling the Shopify proxy yourself needs the production signing
  secret, which also signs Redo's logins and allows writes to every store.
- The same server carries tools that change merchant data. During an
  investigation, call only the ones that read.
- Results are unmasked. Request customer fields only when the question needs
  them, and keep them out of reports.

## Steps

1. **Find the team.** Look the store up in Waypoint with the query under
   Recipes. A brand can have several teams, such as KURU Footwear and KURU
   RENEW, so match the store domain. Done when one team ID and its
   `myshopify.com` domain are confirmed.
2. **Read the live record.** Ask for the specific IDs and fields in question,
   with small `first:` limits. Done when Shopify's current state is quoted
   from a response in this session.
3. **Read the saved record and the activity.** Take the same IDs to Waypoint,
   Datadog and Temporal. Done when each record is read or named as
   unavailable.
4. **Run a control.** For a setup problem, repeat the live query on a store
   where the feature works, then on the other stores that share the suspected
   cause. Pick the control from its activity, such as a workflow that ran, or
   failing that from a saved list that holds the permission. Done when live
   responses show the suspected cause in the failing stores and not in the
   control.
5. **Report.** Give the cause, the affected stores, and who has to act: Redo,
   or the merchant.

## Recipes

Find a team and its saved permissions. Select only these columns, because
`admin_api` also holds the store's access token in plain text. The connection
and read-only settings are in
`~/.agents/playbooks/references/validation-and-data.md`.

```sql
select encode(t.mongo_oid, 'hex') as team_id, t.name, s.shopify_domain,
       s.enabled, s.admin_api->'scopes' as saved_scopes
from integrations_kind_shopify s
join integrations i on i.mongo_oid = s.integrations__mongo_oid
join teams t on t.mongo_oid = i.team
where t.name ilike '%STORE NAME%';
```

Live permissions and webhooks. Set `topics` to the event in question:

```graphql
query {
  currentAppInstallation { accessScopes { handle } }
  wanted: webhookSubscriptions(
    first: 5
    topics: [FULFILLMENT_ORDERS_CANCELLATION_REQUEST_SUBMITTED]
  ) { nodes { topic createdAt } }
  all: webhookSubscriptions(first: 100) { nodes { topic } }
}
```

An order by name, with variables `{"search": "name:2816K"}`:

```graphql
query OrderByName($search: String!) {
  orders(first: 5, query: $search) {
    nodes {
      id name createdAt cancelledAt displayFulfillmentStatus
      fulfillmentOrders(first: 10) {
        nodes { id status requestStatus assignedLocation { name } }
      }
    }
  }
}
```

Activity:

- Datadog logs: `@teamId:<team id>` or
  `@fulfillmentOrderId:"gid://shopify/FulfillmentOrder/<id>"`.
- Temporal, namespace `temporal-oms`: `WorkflowId STARTS_WITH
  '<workflow prefix>-<team id>'`, for example
  `cancellation-request-submitted-<team id>`. History reached back about ten
  days in December 2026, so an empty result for an older date proves nothing.

## Reading the results

- **Permissions.** Shopify's `write_x` includes `read_x`. The live list spells
  out both, while Redo's saved list can hold only `write_x`, and Redo code that
  looks for the literal `read_x` then acts as if it were missing. A permission
  absent from the live list needs the merchant's approval. One that is live but
  not saved is Redo's to fix.
- **Webhooks.** The list holds only the Redo app's own subscriptions. When the
  permission is live and the topic is missing, Redo never subscribed. The
  conditions for each topic are in `shouldSubscribe`, in
  `redo/shopify/webhooks/src/install/install-webhooks.ts`.
- **Webhook delivery.** Datadog searches by webhook topic returned nothing even
  for stores that work. Judge delivery by whether the workflow it starts ran.
- **The second path.** Shopify also sends fulfillment and cancellation requests
  to Redo's fulfillment-service callback, so a missing webhook does not prove
  Redo was never told. Search Datadog for `@teamId:<team id> "fulfillment
  service"`. For cancellations in December 2026, 112 of 113 callbacks found no
  order, so stores without the webhook had no working path.

## When a call fails

| Response | Meaning |
| --- | --- |
| `not_connected`, `reauth_required` | Brendan has to sign in. Give him the `connectUrl` from the response and stop live reads until he has. |
| `Invalid Shopify domain` | The team has no valid Shopify address. Recheck the team ID. |
| `bucket ... is throttled` | Production traffic has priority on this store. Wait, then retry with a smaller query. |
| `errors` in the response | Usually a missing permission or a field that 2025-10 lacks. Quote the message. |

If the tool is missing, the chat loaded its servers before `redo-unified` was
added, or the host lacks it. A new chat loads it. To continue in this one,
write the exact inputs to a file and run a single-purpose Claude, which reads
the raw tool result instead of a model's summary:

```bash
claude -p --model haiku --permission-mode dontAsk --strict-mcp-config \
  --mcp-config '{"mcpServers":{"redo-unified":{"type":"http","url":"https://mcps.redo.builders/mcp/unified"}}}' \
  --allowedTools 'ToolSearch,mcp__redo-unified__shopify__graphql_query' \
  --output-format stream-json --verbose < prompt.txt \
  | jq -r 'select(.type=="user") | .message.content[]? | select(.type=="tool_result") | .content | if type=="string" then . else (.[]? | .text? // empty) end'
```

The prompt names the tool, gives `teamId`, `variables` and `query` verbatim,
and says to call it once per team, call nothing else and not retry errors.

## From diagnosis to repair

Reinstalling webhooks, syncing saved permissions and starting a workflow are
production writes, so they go through the data maintenance playbook. Before
anyone runs `install-webhooks` from a laptop, check `SHOPIFY_WEBHOOK_URI`.
`conf.sh` points it at a development address, and the script would replace the
store's production webhooks with ones that deliver there.
