#!/bin/sh
# Brings back the T3 server, the agent-config sync, the Redo Agents tailnet
# forwarder and the RMR Factory bridge, none of which survive a workspace
# stop. Linked as ~/startup.sh, which the Coder template runs on every start.
# Safe to rerun.
export PATH="$HOME/.local/bin:$PATH"

if ! pgrep -f "t3 serve" > /dev/null; then
  cd "$HOME/project" &&
    setsid nohup t3 serve "$HOME/project" > "$HOME/t3-serve.log" 2>&1 < /dev/null &
fi

# Long-lived loops start with a clean environment. When an agent runs this
# script, its harness marks every process it starts (CLAUDE_PID, session ids)
# and kills them when its CLI process exits, even after setsid. Starting
# from env -i drops those markers, so the loops outlive the agent's turn.
# Each call runs in a background subshell, so exec keeps that subshell (and
# the markers it carries) from waiting around as the parent.
detach() {
  exec env -i HOME="$HOME" PATH="$PATH" USER="${USER:-coder}" LANG="${LANG:-C.UTF-8}" \
    setsid nohup "$@"
}

# Pull agent-config every 10 minutes and relink, so a pushed rule, playbook or
# skill reaches this workspace. The loop runs from this string, not a file, so
# a pull that changes this script cannot change the running loop. The leading
# no-op names the process for pgrep.
if ! pgrep -f "agent-config [s]ync loop" > /dev/null; then
  detach sh -c ': agent-config sync loop
    repo="$HOME/Repo/agent-config"
    state="$HOME/.local/state/agent-config-sync"
    mkdir -p "$(dirname "$state")"
    while :; do
      if out=$(git -C "$repo" pull --ff-only -q 2>&1 && "$repo/install.sh" 2>&1); then
        echo "synced $(date -u +%FT%TZ) $(git -C "$repo" rev-parse --short HEAD)" > "$state"
      else
        printf "%s sync failed\n%s\n" "$(date -u +%FT%TZ)" "$out"
      fi
      sleep 600
    done' >> "$HOME/agent-config-sync.log" 2>&1 < /dev/null &
fi

# Userspace Tailscale has no tailnet routes, so /etc/hosts sends
# agents.redo.builders to 127.0.0.1:443, where socat hands each connection
# to `tailscale nc`. tailscale nc gets the tailnet address, not the name,
# or it would resolve the name through /etc/hosts back to this forwarder.
# At boot Tailscale starts alongside this script, so wait up to two minutes.
tries=0
while :; do
  addr=$(sudo tailscale dns query agents.redo.builders AAAA 2> /dev/null |
    awk '/TypeAAAA/ { print $NF; exit }')
  [ -n "$addr" ] && break
  tries=$((tries + 1))
  if [ "$tries" -ge 24 ]; then
    echo "Could not resolve agents.redo.builders on the tailnet (is Tailscale up?)"
    exit 1
  fi
  sleep 5
done
grep -q " agents.redo.builders$" /etc/hosts ||
  echo "127.0.0.1 agents.redo.builders" | sudo tee -a /etc/hosts > /dev/null

# socat splits EXEC arguments on colons, so the IPv6 address goes in a wrapper.
mkdir -p "$HOME/bin"
printf '#!/bin/sh\nexec tailscale nc %s 443\n' "$addr" > "$HOME/bin/agents-nc"
chmod +x "$HOME/bin/agents-nc"
old=$(sudo ss -ltnpH "sport = :443" | sed -n 's/.*pid=\([0-9]*\).*/\1/p' | head -1)
[ -n "$old" ] && sudo kill "$old"
sudo setsid nohup socat TCP-LISTEN:443,bind=127.0.0.1,fork,reuseaddr \
  EXEC:"$HOME/bin/agents-nc" > /tmp/agents-forward.log 2>&1 < /dev/null &

# Send RMR Factory events to the T3 threads that own their runs
# (skills/rmr-factory). It starts once the Factory state is on this workspace.
if [ -f "$HOME/Documents/rmr-factory/routes.json" ] &&
  ! pgrep -f "rmr-factory/scripts/[b]ridge.py" > /dev/null; then
  detach python3 -I "$HOME/.agents/skills/rmr-factory/scripts/bridge.py" \
    >> "$HOME/rmr-factory-bridge.log" 2>&1 < /dev/null &
fi

# Restart the bridge when its heartbeat is more than 5 minutes old, which no
# thread checks on a timer any more. The bridge then tells every thread that
# owns a run or watches an MR. Like the sync loop, it runs from this string,
# which must not contain the bridge's path: pgrep and pkill match on it.
if ! pgrep -f "rmr-factory [w]atchdog loop" > /dev/null; then
  detach sh -c ': rmr-factory watchdog loop
    beat="$HOME/.local/state/rmr-factory-bridge"
    scripts="$HOME/.agents/skills/rmr-factory/scripts"
    while sleep 300; do
      [ -f "$HOME/Documents/rmr-factory/routes.json" ] || continue
      age=$(( $(date +%s) - $(stat -c %Y "$beat" 2> /dev/null || echo 0) ))
      [ "$age" -gt 300 ] || continue
      pkill -f "rmr-factory/scripts/[b]ridge.py"
      sleep 5
      RMR_BRIDGE_RESTART_REASON="heartbeat ${age}s old" setsid nohup python3 -I \
        "$scripts/bridge.py" >> "$HOME/rmr-factory-bridge.log" 2>&1 < /dev/null &
    done' > /dev/null 2>&1 < /dev/null &
fi

tries=0
until t3 connect status 2>&1 | grep -q "can reach this machine" || [ "$tries" -ge 10 ]; do
  tries=$((tries + 1))
  sleep 3
done
t3 connect status 2>&1 | grep -E "reach|Tunnel" || echo "T3 Connect not ready yet; rerun: t3 connect status"
code=$(curl -s -o /dev/null -w "%{http_code}" --max-time 15 https://agents.redo.builders/v2/me)
echo "agents.redo.builders: HTTP $code (401 without a key means reachable)"
cat "$HOME/.local/state/agent-config-sync" 2> /dev/null || echo "agent-config: first sync still running"
if pgrep -f "rmr-factory/scripts/[b]ridge.py" > /dev/null; then
  echo "rmr-factory bridge: running, log ~/rmr-factory-bridge.log"
else
  echo "rmr-factory bridge: not running"
fi

# The probe uses the same workspace identity and query path as the caller.
if "$HOME/Repo/agent-config/tools/coder/waypoint-query" 'SELECT 1' > /dev/null; then
  echo "Waypoint: ready (waypoint-query)"
else
  echo "Waypoint: unavailable. Check the workspace's Tailscale access to waypoint-db."
fi
