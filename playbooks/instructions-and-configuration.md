# Instructions and configuration

Changes to how agents work: Brendan's rulebook, playbooks and skills, a
repository's shared skills and docs, and Redo Agents source.

## Brendan's configuration

- It lives in `~/Repo/agent-config`, edits reached through a link included:
  `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, anything under `~/.agents`, or a
  repository's `AGENTS.local.md`. Resolve the link and edit the source.
- Load the `writing-for-agents` skill before writing, and finish with its
  validation checks. These are static checks, so run them locally.
- Run `./install.sh` after adding a skill so every agent host gets its link.
- Commit and push to `origin main` as part of the request, without asking
  again. Stage only the requested change, leave other uncommitted work in that
  repository unstaged and untouched, and say what remains uncommitted.
- The `reflect` skill turns a session's lessons into proposed edits and waits
  for approval before changing anything.

## Repository skills and docs

A shared skill or doc in a project repository, such as Redo's
`.agents/skills`, changes through that repository's own MR. Brendan's personal
preferences stay in agent-config.

## Redo Agents

An agent's source lives on Redo Agents, not in a repository. Load the
`redo-agents-api` skill and follow `/v2/authoring` on agents.redo.builders.
Every save publishes, so validate first and save once. Instructions for RMR
team agents name roles, never Brendan, and never mention T3 or `relay.py`.

Done when the change is validated and committed and pushed (agent-config),
in its MR (repository skills), or saved and published (Redo Agents).
