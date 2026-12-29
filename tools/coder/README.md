# Coder workspace

`startup.sh` starts T3, the agent-config sync and the Redo Agents tailnet
forwarder. Only `dew-team` runs the RMR Factory bridge and its watchdog.

The `dev-workspace-monorepo` template runs `~/startup.sh` in the background on
every start and writes its output to `~/startup.log`. On a Coder workspace,
`install.sh` links `~/startup.sh` to this script, so it runs at boot and a
pushed change applies at the next start. To rerun it by hand from the Mac:

```sh
ssh coder.dew-team 'bash ~/startup.sh'
```

## agent-config sync

Every 10 minutes the workspace pulls this repository, fast-forward only, and
reruns `install.sh`. Check the revision on each running workspace. A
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

Run `waypoint-query 'SELECT 1'` on Coder. Startup on `dew-team` runs this check and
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

## Implementation workers

Brendan uses T3 on `dew-team`. Its server delegates directly to the worker's
T3 server. Only `dew-team` needs the worker in its linked environments.
Approving a machine in T3 Connect, linking it from the coordinator and
signing in to a model provider on the worker are separate steps.

Before adding hosts, check the tunnel count in T3 Connect. The Mac,
`dew-team` and five workers need seven slots. If the limit still shows three
after subscribing to Pro, open the account menu, choose T3 Chat → Link T3
Chat, confirm in the browser and refresh. [T3's remote access guide](https://t3.codes/docs/remote-access)
lists the current limits.

1. From the Mac, follow Redo's `coder-workspace` skill for budget, SSH and
   idle stop. Reuse the five existing workers, `dew-01` through
   `dew-05`. Each uses medium compute with
   128 GiB home disks, Tailscale enabled, service ports off and shallow
   clones. Use `--use-parameter-defaults` for the remaining parameters.
   Verify the live settings and check `git rev-parse --is-shallow-repository`
   on the worker. The snapshot can contain full history. Keep the
   two-hour idle stop and SSH's `--disable-autostart`. Stopped disks still
   incur charges.
2. Follow the shared setup below. Each worker has its own T3 identity,
   provider sessions and primary checkout. Leave Factory routes and project
   records on the coordinator. Check that the personal rules sync from
   GitHub and that the machine can reach the Redo Agents API over Tailscale.
3. Include both subscription sign-ins in each Mac launcher. Check each
   provider on the worker over interactive SSH, skip completed sign-ins
   and verify again after login. Keep authorization links and codes in
   the terminal and browser.

   | Provider | Signed in on the worker | Command on the worker |
   | --- | --- | --- |
   | Codex | `codex login status` reports ChatGPT | `codex login --device-auth` |
   | Claude Code | `claude auth status --json` reports `loggedIn: true` and `authMethod: claude.ai` | `claude auth login --claudeai` |

   On the Mac, run `~/.local/state/dew-workers/sign-in.command --t3 dew-04`
   for a new worker, substituting the names of the provisioned workers
   from `dew-02` through `dew-05`. Omitting `--t3` skips Connect.
   For Claude alone on `dew-01`, use
   `~/.local/state/dew-01/sign-in.command --claude-only`.

4. On the worker, run [check-worker.sh](check-worker.sh) with its name and
   the expected full agent-config commit. From the Mac, for example:

   ```sh
   sha=$(git -C ~/Repo/agent-config rev-parse HEAD)
   ssh coder.dew-01 "~/Repo/agent-config/tools/coder/check-worker.sh dew-01 $sha"
   ```

   Review each result, including disk space, checkout and local commits.
   A Cloud Buddy access check does not run a validation round.
5. From `dew-team`, use `t3_environment_link` for a missing worker. Verify
   the link and `redo` project before [assigning work](../../skills/coordinator/references/coder-workers.md).
   Confirm a real task runs there and hands back evidence.

## Slot management

The [assignment procedure](../../skills/coordinator/references/coder-workers.md)
covers dispatch and recovery. On dew-team, `workers status` reads the active
assignments in `~/Documents/coordinators/coder-workers/slots.sqlite3`. Closed
rows retain the history. On each numbered worker, `workers reconcile` lists
Git worktrees and registrations in `~/.local/state/coder-slots`. Nothing
expires automatically. The installer adds PATH guards for bazel and bazelisk
on numbered workers only. Check the actual session PATH before writing.
The guards prevent accidental commands. They are not a system sandbox.

Run `python3 tools/coder/test_workers.py` in agent-config to exercise the
reservation and cleanup checks with disposable local Git fixtures.

## Shared setup

1. Clone this repository to `~/Repo/agent-config`.
2. Link the Redo checkout where `install.sh` looks for it:
   `ln -s ~/project ~/Repo/redo`.
3. Run `~/Repo/agent-config/install.sh`. On Coder it also links
   `~/startup.sh` and `~/.local/bin/waypoint-query`.
4. For Cloud Buddy, use the existing Redo Agents key on the worker. If
   absent, install the key from Brendan's Mac over SSH in
   `~/.config/redo-agents/api-key` with mode `600` on his own private
   workspace. Keep it out of logs and briefs. Give each worker its own
   T3, GitLab, Tailscale and subscription sessions.
5. Reuse the existing T3 identity. Check `t3 connect status` and any
   pending request before running `t3 connect --for brendan@redo.com`
   on a new machine. Brendan compares the code in Terminal with the one
   under T3 Connect → Machines waiting to join before approving.
   Register the checkout once with `t3 project add ~/project --title redo`.
   Set the name with `t3 environment name "$CODER_WORKSPACE_NAME"`.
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
7. Use a GitHub credential limited to `brendan-dewberry/agent-config`.
   Sync needs Contents read. Grant write only on hosts that publish changes.
   For a new login use
   `gh auth login --with-token`, then `gh auth setup-git`.
8. Run `bash ~/startup.sh` on first setup once Tailscale is connected.
   Verify startup and the sync revision on the next normal workspace start.
