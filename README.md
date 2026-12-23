# Agent configuration

How Brendan's agents work, for Claude Code, Codex and Cursor, on his Mac and
on the Coder workspace `dew-team`. Every agent answers four questions in
order, and this repository follows the same order.

| Question | Answered by |
| --- | --- |
| What is the bar? | `instructions/AGENTS.md`, the rulebook, loaded in every chat |
| What kind of task is this? | `playbooks/`, one file per kind of task, read when the rulebook routes there |
| Who does it? | The `coordinator` skill for projects, and `instructions/worker.md` for every agent an agent starts |
| How does Brendan hear back? | The `catch-up` skill |

## Layout

| Path | Holds | Installed at |
| --- | --- | --- |
| `instructions/AGENTS.md` | The rulebook: the bar, autonomy, routing, delegation, reporting | `~/.agents/AGENTS.md`, `~/.codex/AGENTS.md`, `~/.claude/CLAUDE.md` |
| `instructions/worker.md` | Rules for agents started by other agents | `~/.agents/worker.md` |
| `instructions/redo.md` | Redo-only rules: Cloud execution, MRs, code structure | `~/Repo/redo/AGENTS.local.md`, when that checkout exists |
| `playbooks/` | Investigation, data maintenance, product development, instructions and configuration, plus their references | `~/.agents/playbooks` |
| `skills/<name>/` | One folder per skill | `~/.agents/skills`, `~/.claude/skills`, `~/.cursor/skills` |
| `tools/` | Programs other apps run by path. `redo-agents-acp` shows Redo Agents Works as T3 threads. | Not installed |
| `tools/coder/startup.sh` | Restarts a Coder workspace's services at each start and pulls this repository there every 10 minutes | `~/startup.sh`, on a Coder workspace |
| `config/` | Settings to paste by hand, such as the Cursor user rule | Not installed |

## Skills

| Skill | Use | Needs |
| --- | --- | --- |
| `coordinator` | Run a project through agents that report back | `rmr-factory` for RMR work |
| `figure-it-out` | Drive long or unattended work to a checkable finish line | None |
| `catch-up` | Report what changed and what waits on Brendan | GitLab CLI for MR checks |
| `rmr-factory` | Message RMR Lead's runs through `relay.py` and route their events | Redo Agents API key, state in `~/Documents/rmr-factory` on `dew-team`, the bridge `~/startup.sh` starts there |
| `weekly-report` | Draft the Friday RMR update | Redo unified MCP |
| `grilling` | Interview Brendan to settle a plan, a round of questions at a time | `domain-modeling` when notes are wanted |
| `domain-modeling` | Sharpen domain terms and record decisions in local notes | None |
| `reflect` | Turn a session's lessons into proposed skill and playbook edits | `writing-for-agents` |
| `unslop` | Cut AI patterns from prose | None |
| `writing-for-agents` | Write skills, instructions and playbooks | None |
| `redo-agents-api` | Inspect and manage Redo Agents over its HTTP API | Redo Agents API key |
| `launchdarkly` | Read and change Redo flags | AWS production profile or a LaunchDarkly token |
| `shopify-investigate` | Read a merchant's live Shopify store and compare it with Redo's records | Redo unified MCP signed in to Redo Admin Tools, Waypoint |
| `datadog-monitors` | Change Datadog monitors through Redo's Terraform | Redo checkout |

Imported skills keep a `SOURCE.md` with the upstream revision and their local
changes, plus the upstream `LICENSE`. They never update themselves; review
upstream changes before importing them.

## Install

```bash
gh repo clone brendan-dewberry/agent-config "$HOME/Repo/agent-config"
cd "$HOME/Repo/agent-config"
./install.sh --dry-run
./install.sh
```

The installer stops before changing anything if a file already occupies an
installation path. `--backup` moves such files to
`~/.local/state/agent-config/backups/<timestamp>/` and links in their place.
Links that already point here stay as they are. In a Redo checkout, the
installer also adds `AGENTS.local.md` to the checkout's `.git/info/exclude`
and refuses to replace a tracked file. For Cursor's instructions, follow
`config/README.md`.

## Change something

Edit the files here; the links pick up edits at once, and a new chat loads
them. Run `./install.sh` after adding a skill. Commit and push to `main`, then
pull and rerun the installer on other machines. The installer never removes a
link, so delete the old links by hand when a skill is removed or renamed.

To restore a backed-up file, remove the link at that path and move the
original back from the backup folder the installer printed.
