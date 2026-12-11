# Agent configuration

Brendan's shared agent instructions, skills, and personal scripts. Edit the
files in this repository and use Git to track changes over time.

## Contents

- `instructions/AGENTS.md`: shared personal instructions, initially copied from
  the existing Codex configuration.
- `instructions/redo.md`: personal Redo instructions installed as
  `AGENTS.local.md` in the local Redo checkout.
- `workflows/redo-development.md`: canonical personal Redo development workflow.
- `skills/`: reusable skills. Each imported skill includes its source and
  license so upstream updates can be reviewed deliberately.
- `scripts/`: personal command-line tools. Executable files are installed into
  `$HOME/.local/bin`.
- `tools/`: programs other apps run by path, not installed on `PATH`.
  `tools/redo-agents-acp/` connects T3 Code threads to Redo Agents Works.
- `config/`: selected agent settings and setup notes.
- `install.sh`: creates links from agent configuration locations to this repo.

## Installed skills

| Skill | Purpose | Dependencies |
| --- | --- | --- |
| `unslop` | Remove AI writing patterns from prose | None |
| `reflect` | Turn lessons from a conversation into proposed skill edits | `writing-for-agents` |
| `writing-for-agents` | Write and edit skills, `AGENTS.md`, `CLAUDE.md` and other documents agents read | None |
| `grill-me` | Interview you to sharpen a plan or design | `grilling` |
| `grill-with-docs` | Interview you while capturing glossary terms and architectural decisions | `grilling`, `domain-modeling` |
| `grilling` | Shared interview procedure | None |
| `domain-modeling` | Clarify domain terminology and document decisions | Bundled glossary and ADR formats |
| `redo-agents-api` | Inspect and manage Redo Agents through its authenticated HTTP API | Local Redo Agents API key |
| `launchdarkly` | Read, evaluate and update Redo flags through the LaunchDarkly REST API | AWS CLI production profile or exported LaunchDarkly access token |
| `datadog-monitors` | Create and change Datadog monitors using Redo's repository infrastructure | Redo checkout and Datadog read access |
| `orchestrator` | Coordinate shared planning, delegated work, integration and completion | Host agent tools; chat tools when separate chats are requested |
| `rmr-factory` | Run RMR Factory from T3: message Factory runs through `relay.py`, route their updates to the thread that owns them, catch-ups and standing approvals | Local Redo Agents API key; state in `~/Documents/rmr-factory`; the "RMR Factory check" T3 scheduled task |
| `weekly-report` | Draft the Friday RMR weekly update from the metrics board, Slack and Factory data | Redo unified MCP (Slack, Fridge) |

Use `Use an orchestrator for this task`, `Act as the orchestrator for these
chats`, or `$orchestrator` to select the orchestration workflow. The orchestrator
owns the combined plan and collects results; delegates plan and execute their
assigned areas. Native subagents are the default for bounded work. Separate
chats are used for independent workstream ownership when requested. Conceptual
questions about orchestration do not activate the workflow.

New Redo product-development chats use Redo's repository-managed RMR Engineer
skill at `.agents/skills/rmr-engineer/SKILL.md`. Investigations, data
maintenance, manage scripts and instructions/configuration keep their own
paths. Explicitly selected workflows and established tasks retain their workflow.

Use `$grill-me` or `$grill-with-docs` in Codex. In Claude Code and Cursor,
select the matching skill from the slash-command menu. Both entry points are
explicitly invoked; their dependencies retain the upstream activation settings.
`grill-with-docs` stores personal glossaries and architectural decision records
under `<repo-root>/.agent-notes/domain-modeling/`. Before writing, it adds
`/.agent-notes/` to the repository's local `.git/info/exclude` and verifies the
output paths are ignored. These notes stay out of project commits and merge
requests. Existing tracked team documentation remains reference material.

The skills are editable copies, linked from this repository. They do not update
themselves from upstream. Each `SOURCE.md` records the imported revision.

## Install

Clone this private repository using your authenticated GitHub account:

```bash
gh repo clone brendan-dewberry/agent-config "$HOME/Repo/agent-config"
cd "$HOME/Repo/agent-config"
./install.sh --dry-run
./install.sh
```

If files already occupy an installation path, the installer stops before
changing any files. To back them up and replace them with links:

```bash
./install.sh --dry-run --backup
./install.sh --backup
```

Backups are stored under `$HOME/.local/state/agent-config/backups/`, preserving
the original relative paths. The installer prints the backup directory.
Existing unrelated skills stay in their own directories.

## Installed paths

| Path | Repository source |
| --- | --- |
| `$HOME/.agents/AGENTS.md` | `instructions/AGENTS.md` |
| `$HOME/.codex/AGENTS.md` | `instructions/AGENTS.md` |
| `$HOME/.claude/CLAUDE.md` | `instructions/AGENTS.md` |
| `$HOME/.agents/workflows/redo-development.md` | `workflows/redo-development.md` |
| `$HOME/Repo/redo/AGENTS.local.md` | `instructions/redo.md`, when Redo is present |
| `$HOME/Repo/redo/docs/agentic-development-workflow.local.md` | `workflows/redo-development.md`, when Redo is present |
| `$HOME/.agents/skills/<name>` | `skills/<name>/` |
| `$HOME/.claude/skills/<name>` | `skills/<name>/` |
| `$HOME/.cursor/skills/<name>` | `skills/<name>/` |
| `$HOME/.local/bin/<name>` | Executable files in `scripts/` |

Codex discovers skills through `.agents/skills`. Claude and Cursor get their
own skill links. For Cursor instructions, follow `config/README.md`.
Start a new chat after changing instructions so the agent loads the new content.

If `$HOME/Repo/redo` is a checkout, the installer links `AGENTS.local.md` to
`instructions/redo.md` and `docs/agentic-development-workflow.local.md` to the
canonical workflow. It ensures both paths are locally ignored, refuses to
replace tracked files, and preserves existing local files when `--backup` is
supplied. Edit the linked sources here to keep the local Redo instructions
and this repository in sync. If Redo is absent, the installer skips these
checkout-specific links.

Edit `workflows/redo-development.md` here to maintain the workflow. Its
repository-relative paths refer to the active Redo checkout, so it continues
using that checkout's managed skills. Include the applicable workflow in cloud
handoff briefs because Redo's Git history does not carry it.

The workflow selects a task type before applying development stages.
Investigations stay read-only. Data cleanup, backfills and manage scripts use
a short plan, local editing, a dry run and focused validation. All Bazel,
builds, types, lint, generation and application tests run in Cloud. Choose
Cloud checks without a full app stack or Cloud runtime proof using the script,
services or UI required by the change. Local read-only Waypoint queries can
provide required database evidence through an existing approved client.
Production data writes require authorization for the specific repair.

For example, "Use data maintenance to backfill this existing field" selects
local script editing and focused Cloud checks. An investigation selects the
read-only path automatically; it does not need a separate workflow invocation.

## Make changes

Edit the original files in this repository. Existing links expose the edits
immediately; run `./install.sh` again after adding a skill or executable script.
Running the installer again leaves links that already point here in place.

Review and commit changes, then push them to GitHub. On another machine, pull
the repository and rerun the installer. This is an explicit Git workflow.

The initial instructions preserve the existing Redo preferences and absolute
paths. Review those paths if using a different home directory or checkout.
Personal configuration can be adapted here without adding files to Redo.

## Restore an existing file

Remove the installed link at the specific path you want to restore, then move
that path's original file from the printed backup directory back into place.
Keep the repository at its current location while its links are installed.
