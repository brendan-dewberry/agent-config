#!/bin/sh
# Starts the RMR Factory bridge and its watchdog when they are not running.
# startup.sh runs this at workspace start, and install.sh runs it on every
# agent-config sync (every 10 minutes). A process an agent starts from a tool
# call dies when that agent's turn process exits, setsid or not, so the sync
# loop, which runs from boot, is what keeps these loops up. Safe to rerun.

# install.sh runs here and on implementation workers. Only the coordinator
# owns routes, even when a snapshot contains an old copy of them.
[ "${CODER_WORKSPACE_NAME:-}" = dew-team ] || exit 0

# Send RMR Factory events to the T3 threads that own their runs
# (skills/rmr-factory). It starts once the Factory state is on this workspace.
if [ -f "$HOME/Documents/rmr-factory/routes.json" ] &&
  ! pgrep -f "rmr-factory/scripts/[b]ridge.py" > /dev/null; then
  setsid nohup python3 -I "$HOME/.agents/skills/rmr-factory/scripts/bridge.py" \
    >> "$HOME/rmr-factory-bridge.log" 2>&1 < /dev/null &
fi

# Restart the bridge when its heartbeat is more than 5 minutes old, which no
# thread checks on a timer any more. The bridge then tells every thread that
# owns a run or watches an MR. Like the sync loop, it runs from this string,
# which must not contain the bridge's path: pgrep and pkill match on it.
if ! pgrep -f "rmr-factory [w]atchdog loop" > /dev/null; then
  setsid nohup sh -c ': rmr-factory watchdog loop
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
