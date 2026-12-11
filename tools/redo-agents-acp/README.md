# Redo Agents in T3 Code

`redo-agents-acp` is an ACP agent that connects T3 Code threads to Redo Agents
Works. T3 starts it through its generic ACP driver, so Redo Agents appears as a
provider next to Claude and Codex.

- The model menu lists Redo agents: General, then the API-startable agents you
  ran most often. A Factory run started here isn't recorded in `relay.py`'s
  routes, so the Factory check also sends its updates to the arbiter thread.
- The first message in a thread starts a Work with the chosen agent. Later
  messages go to the same Work. When the Work has one pending question, your
  message answers it.
- A turn ends when the Work hands the turn back or waits on a reminder, CI, an
  MR or a coding task. Activity after that shows at the top of your next turn,
  or when you send `/sync`.
- Stopping a turn in T3 only stops following the Work. `/stop` stops the Work
  itself, which also cancels its pending questions and waits.
- `/status` shows the Work's state, link and cost. `/attach <work id or link>`
  binds the thread to an existing Work.
- T3's session list shows your recent root Works. Importing one replays its
  messages into a new thread once.
- Choosing another agent in a thread that has a Work starts a new Work on your
  next message.

The adapter sends only what you typed. T3 wraps a message in `<user_request>`
and adds instructions for local coding agents around it; those are dropped.
Images aren't sent.

## Setup

The adapter reads the API key from `REDO_AGENTS_API_KEY` or
`~/.config/redo-agents/api-key`, and needs Tailscale to reach
`agents.redo.builders`. It runs on the Python 3.9+ standard library.

Add a provider instance to `~/.t3/userdata/settings.json`. T3 applies it
without a restart:

```json
"providerInstances": {
  "redo-agents": {
    "driver": "acpRegistry",
    "displayName": "Redo Agents",
    "enabled": true,
    "config": {
      "source": "local",
      "commandPath": "/Users/brendan/Repo/agent-config/tools/redo-agents-acp/redo-agents-acp"
    }
  }
}
```

T3 keeps the model menu from the adapter's last session check, so a change to
the agent list shows after T3 checks again. Editing the instance's settings
makes it check. To keep an agent in the menu, add it under `config`:
`"customModels": [{ "slug": "rmr-factory", "name": "RMR Lead" }]`.

To start a thread from the command line:

```sh
t3 thread start --provider redo-agents --model general . "Your message"
```

## State

`~/.local/state/redo-agents-acp/` holds `sessions/` (which Work each thread
uses, and how far its events were shown), a one-hour `agents.json` cache of the
model menu, and `adapter.log`. The log records Work ids and errors, never
message text or the API key.
