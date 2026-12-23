# Coder workspace

`startup.sh` brings the Coder workspace `dew-team` back after it starts: the T3
server, the agent-config sync, the Redo Agents tailnet forwarder and the RMR
Factory bridge.

The `dev-workspace-monorepo` template runs `~/startup.sh` in the background on
every start and writes its output to `~/startup.log`. On a Coder workspace,
`install.sh` links `~/startup.sh` to this script, so it runs at boot and a
pushed change applies at the next start. To rerun it by hand from the Mac:

```sh
ssh coder.dew-team 'bash ~/startup.sh'
```

## agent-config sync

Every 10 minutes the workspace pulls this repository, fast-forward only, and
reruns `install.sh`. A pushed change reaches `dew-team` within 10 minutes. A
new chat loads the new rulebook, and a running chat gets a changed playbook or
skill the next time it reads that file.

- The last successful sync, with its time and commit, is in
  `~/.local/state/agent-config-sync`. Failures are appended to
  `~/agent-config-sync.log`.
- Agents on the workspace commit and push their agent-config changes to
  `origin main` themselves, through `gh`'s git credential (setup step 7).
  Push the same turn: the sync's fast-forward pull fails while local
  commits sit unpushed and the Mac pushes.

## Waypoint

Run `waypoint-query 'SELECT 1'` on Coder. Startup runs the same check and
logs the result in `~/startup.log`. A failure leaves the other services up.
Each call connects through a private Unix socket and the workspace's
Tailscale client. It sets the session to read-only with a 20-second statement
timeout. Waypoint controls the actual permissions.

The workspace identity needs access to `waypoint-db` on port 5432 and
read permission on `redo`. If Tailscale reports `no such host`, check the
workspace grant with Infra. A developer's Mac and a tagged Coder workspace
have separate identities. Retry the command after access changes. No
restart is needed.

## RMR Factory bridge

`skills/rmr-factory/scripts/bridge.py` sends RMR Factory events to the T3
threads on this workspace that own their runs. `startup.sh` starts it once
`~/Documents/rmr-factory/routes.json` exists. The `rmr-factory` skill covers
its heartbeat, log and testing.

## Set up a new workspace

1. Clone this repository to `~/Repo/agent-config`.
2. Link the Redo checkout where `install.sh` looks for it:
   `ln -s ~/project ~/Repo/redo`.
3. Run `~/Repo/agent-config/install.sh`. On Coder it also links
   `~/startup.sh` and `~/.local/bin/waypoint-query`.
4. Copy the Redo Agents API key from the Mac to
   `~/.config/redo-agents/api-key` with mode `600`, without printing it.
5. Sign T3 in as brendan@redo.com with `t3 connect link --headless`, then
   `t3 project add ~/project --title redo` and `t3 environment name dew-team`.
6. Sign in once per workspace with
   `glab auth login --hostname gitlab.redo.builders --device -g https`.
   Authorize GitLab CLI through Okta. Coder's external login covers only
   `gitlab.com`. For the Redo monorepo, use the workspace's Git helper and
   the new HTTPS remote. Verify that Git and the API can both read it.

   ```sh
   git config --global --replace-all credential.https://gitlab.redo.builders.helper coder
   git -C ~/project remote set-url origin https://gitlab.redo.builders/redo/redoapp/product/redo.git
   git -C ~/project ls-remote origin refs/heads/main
   glab api --hostname gitlab.redo.builders projects/6 | jq -r .path_with_namespace
   ```
7. Sign gh in to github.com with a fine-grained token limited to
   `brendan-dewberry/agent-config`, Contents read and write:
   `gh auth login --with-token`, then `gh auth setup-git`.
8. Run `bash ~/startup.sh`.
