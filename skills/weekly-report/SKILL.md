---
name: weekly-report
description: Draft Brendan's Friday RMR weekly update for Paul and Jesse from the month's metrics board, Slack and Factory data. Use when he asks for his weekly report or weekly update.
---

# Weekly report

Brendan posts an RMR weekly update every Friday evening, Mountain time, in
the Slack group DM with Paul and Jesse (`C0A78BJAHGR`). You draft it. He edits
and posts it himself, so never post, schedule or send it.

## Steps

1. **Read the last report.** Search Slack with `slack_search_messages`
   (query `"Weekly Update" "Plan next week"`, sort newest) for Brendan's latest
   post in that DM. It sets the format, the numbers to compare against, and the
   plan items this week must answer. The window runs from that post to now.
2. **Read the metrics board.** The last report links the month's board
   (`rmr-<month>-<year>.fridge.redo.builders`). Read its store, not its
   JavaScript files, as [Board data](#board-data) describes.
3. **Read the team's week.** For each person in [Team](#team), search
   `from:<@id>` since the window start and read the listed channels. Open the
   thread behind every incident, launch and decision you use. Brendan's own
   work is also in `~/Documents/rmr-factory/task-record.md` and in memory files
   modified during the window
   (`~/.claude/projects/-Users-brendan-Repo-redo/memory/`).
4. **Draft** in the [format](#format).
5. **Edit the prose** with the `unslop` skill. Keep the format's Slack emoji.
6. **Deliver** the report in one fenced block he can paste. After it, list:
   what he must confirm, last week's plan items with no visible progress, and
   what you left out.

The draft is done when every item in last week's "Plan next week" has a
status in the draft or the notes, every number comes from a source read in
this run, and every claim you could not verify carries a `[confirm: ...]`
marker instead of a guess.

## Format

```
Weekly Update

Highlights :rocket:

1. <Headline> @<Owner>
    ◦ <Outcome with a number and its comparison>

Worst of the week
• <What happened, its size, and what is being done>

Plan next week
• <Items> @<Owner>
```

- Four to seven highlights. Rank merchant-facing launches and movement on the
  month's goals first, then Factory output.
- Each sub-bullet states an outcome: what merchants, operators or the team can
  now do, with a number compared to last week or to the goal. Leave out MR
  numbers and titles.
- Tag the owner of every highlight and plan item as `@Full Name`.
- Worst of the week holds incidents, misses against the month's goals and new
  risks.
- Plan next week has one line per person.
- Leave out agent internals (instruction edits, evals, agent costs) unless
  they changed what the team shipped.
- Add a short shoutouts section when someone earned one this week.

## Board data

Store key `rmr-<month>-metrics`, collection `metrics`, read with
`fridge_list_store_documents`. Month-specific keys start with the month
(`december-...`).

- **`merged-mrs`**: `daily[]` holds `{date, agent, total}` per Denver day, and
  the last entry is today. The report's Factory number is the sum of `agent`
  over the last seven entries, shown against the sum of `total`. The board's
  goal is a 50% agent share. For a per-agent split of the week, parse
  `merged-mrs-collector-state.rows` (`date|agent|flag|MR ids`; an empty agent
  means a person opened it). `factory.verified` counts Sophie's verified
  Factory MRs toward her monthly goal of 50.
- **`<month>-intercom-tickets`**: RMR support conversations. Compare the
  month-to-date `count` with last month through the same day and with the
  target pace (`target × day ÷ days in month`). Last month's daily counts are
  hard-coded in the board's `intercom-tickets.js`; read that one file with
  `fridge_read_deployed_file` only when you need them.
- **`<month>-rmr-alerts`**: alerts per day against a daily `goal`.
- **`<month>-scan-hours`**: `runRate.hours` is the projected hours saved this
  month by faster scan lookups (Josh's goal is 168). `netMs / 3,600,000` is
  the hours saved so far.
- **`<month>-product-milestones`**: `cards.<goal>.estimate.percent`, `status`
  and `summary`. `operators` is Josh's, `fleetfeet` is Sophie's, and `listing`
  and `onboarding` are Ben's.
- **Public API**: store `public-api-migration`, collection `jobs`. Count
  approved jobs whose `scenario.result` is `pass`.

## Team

| Person | Slack id | Owns |
| --- | --- | --- |
| Brendan Dewberry | `U08UDE47HEK` | Public API, new warehouses on RMR, RMR Factory |
| Sophie Van Pelt | `U0AD6KC2QNA` | Inventory, warehouse requests, Factory MR goal, FleetFeet |
| Joshua Bosley | `U0853J18MNE` | Warehouse automation, RedoPulse, operator time savings |
| Ben Tatsuoka | `U0C82KK8U7Q` | Resale and Redo Marketplace |

Channels: `#rmr-eng` (`C0938J181B8`), `#rmr-general` (`C08R51QJGAU`, launch
announcements), `#rmr-support` (`C0AMBFRJS2G`, incidents),
`#warehouse-automation` (`C0CAQ1EJP0V`, Josh's reports), `#shoutouts`
(`C05TC8ZU5LH`), and a launch channel for each new warehouse, such as
`RMR - East Launch` (`C0CLKNGDWCF`). Update this section when the team or its
areas change.

## Gotchas

- `slack_search_messages` cuts results past 40,000 characters. Josh's search
  fills with long hourly `#trynow-ops` reports, so read his channels instead,
  and keep `limit` at 15 or less.
- `fridge_read_deployed_file` returns each file twice (base64 and text). Read
  store documents for numbers.
- Sophie's `rmr-factory-mrs` store refuses access. The board's
  `merged-mrs.factory` carries the same counts.
- Work out weekday names from the date before writing "on Tuesday".
