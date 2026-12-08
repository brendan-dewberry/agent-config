#!/usr/bin/env python3
"""Report what RMR Factory did that a T3 thread should handle: a Slack DM to
Brendan, a failed run, a run that needs attention, or a member run it started
(RMR Engineer, RMR query performance) that handed back or stopped.

Usage: watch.py --once      (the "RMR Factory check" scheduled task)
       watch.py [--max-minutes N]

Prints one JSON object per event and adds `thread`, the T3 thread that owns
the event's Factory run in routes.json (relay.py keeps it current). Read-only:
it never sends messages, answers questions or posts to Slack. Per-run event
cursors live in watch-state.json in the state directory, so a run never reports
the same event twice. Run one copy at a time.
"""

import json
import os
import sys
import time
import urllib.error

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import factory  # noqa: E402

DM_TOOLS = {"slack_direct_message"}
ATTENTION_ACTIVITY = {"needs_attention", "stopped"}
# Members whose handbacks matter here: RMR Engineer and RMR query performance.
# Porter is left out because the hourly board check starts it routinely.
WATCHED_MEMBER_AGENT_IDS = {
    "d78849f7-db86-4eca-8f20-6d8b53dbab03",
    "f8d8916f-37f5-4c32-974e-d4f7262b8b11",
}
STATE_PATH = os.path.join(factory.STATE_DIR, "watch-state.json")
POLL_SECONDS = 60
MAX_API_FAILURE_SECONDS = 600


def get(path):
    return factory.request("GET", path)


def load_state():
    try:
        with open(STATE_PATH) as f:
            return json.load(f)
    except FileNotFoundError:
        return None


def save_state(state):
    tmp = STATE_PATH + ".tmp"
    with open(tmp, "w") as f:
        json.dump(state, f, indent=2)
    os.replace(tmp, STATE_PATH)


def list_factory_works():
    page = get(f"/v2/works?agentId={factory.FACTORY_AGENT_ID}&owner=anyone&archived=include&limit=50")
    return page.get("items", [])


def new_events(work_id, cursor):
    events = []
    while True:
        page = get(f"/v2/works/{work_id}/logs?after={cursor}")
        events.extend(page.get("items", []))
        cursor = page.get("nextCursor") or cursor
        if not page.get("hasMore"):
            return events, cursor


def dm_triggers(work, events):
    found = []
    for event in events:
        if event.get("type") != "actions.requested":
            continue
        for call in (event.get("data") or {}).get("calls", []):
            if call.get("toolName") in DM_TOOLS:
                args = call.get("args") or {}
                found.append({
                    "kind": "slack_dm",
                    "workId": work["id"],
                    "workTitle": work.get("title"),
                    "workUrl": work.get("url"),
                    "cursor": event.get("cursor"),
                    "createdAt": event.get("createdAt"),
                    "to": args.get("to") or args.get("user") or args.get("recipient"),
                    "text": (args.get("text") or args.get("markdown") or json.dumps(args))[:4000],
                })
    return found


def failure_triggers(work, events):
    found = []
    for event in events:
        kind = event.get("type", "")
        if kind.endswith(".failed") or kind.endswith(".error"):
            found.append({
                "kind": "run_failed",
                "workId": work["id"],
                "workTitle": work.get("title"),
                "workUrl": work.get("url"),
                "eventType": kind,
                "createdAt": event.get("createdAt"),
                "data": json.dumps(event.get("data"))[:1000],
            })
    return found


def child_triggers(state, factory_work):
    """Report a member run that stopped, needs attention, or ended a turn.

    Factory doesn't always relay a member's handback (a blocked push at 22:59
    UTC on 2026-12-07 never reached Brendan), so read the members directly.
    Runs already present when child tracking first started are baseline.
    """
    found = []
    children = state.setdefault("children", {})
    page = get(f"/v2/works?parentWorkId={factory_work['id']}&owner=anyone&archived=include&limit=50")
    for child in page.get("items", []):
        if child.get("agentId") not in WATCHED_MEMBER_AGENT_IDS:
            continue
        status = get(f"/v2/works/{child['id']}/status")
        message = status.get("lastMessage") or {}
        seen = {
            "activity": status.get("activity"),
            "settledMessageAt": message.get("createdAt") if status.get("settled") else None,
        }
        known = children.get(child["id"])
        children[child["id"]] = seen
        if known is None and not state.get("childrenInitialized"):
            continue
        known = known or {}
        attention = seen["activity"] in ATTENTION_ACTIVITY and seen["activity"] != known.get("activity")
        handback = seen["settledMessageAt"] and seen["settledMessageAt"] != known.get("settledMessageAt")
        if attention or handback:
            found.append({
                "kind": "member_" + (seen["activity"] if attention else "handback"),
                "workId": child["id"],
                "workTitle": child.get("title"),
                "factoryWorkId": factory_work["id"],
                "createdAt": message.get("createdAt"),
                "text": str(message.get("text") or message.get("content") or "")[:4000],
                "questions": status.get("questions"),
            })
    return found


def check(state):
    triggers = []
    for work in list_factory_works():
        triggers += child_triggers(state, work)
        work_id = work["id"]
        known = state["works"].get(work_id)
        if known is None:
            # Runs that existed when the watcher first started are history;
            # runs created later are read from their first event.
            known = {"cursor": 0, "activity": None}
            if not state["initialized"]:
                status = get(f"/v2/works/{work_id}/status")
                known["cursor"] = status.get("eventCursor") or 0
        events, cursor = new_events(work_id, known["cursor"])
        triggers += dm_triggers(work, events)
        triggers += failure_triggers(work, events)
        if events or known.get("activity") is None:
            status = get(f"/v2/works/{work_id}/status")
            activity = status.get("activity")
            if activity in ATTENTION_ACTIVITY and activity != known.get("activity") and state["initialized"]:
                triggers.append({
                    "kind": "run_" + activity,
                    "workId": work_id,
                    "workTitle": work.get("title"),
                    "workUrl": work.get("url"),
                    "questions": status.get("questions"),
                })
            known["activity"] = activity
        known["cursor"] = cursor
        state["works"][work_id] = known
    state["initialized"] = True
    state["childrenInitialized"] = True
    return triggers


def emit(trigger):
    """Print one event with the thread that owns its Factory run."""
    routes = factory.load_routes()
    run_id = trigger.get("factoryWorkId") or trigger.get("workId")
    print(json.dumps({**trigger, "thread": factory.thread_for(run_id, routes)}))


def report_once_failure(error):
    """Record an API failure for a scheduled --once run without advancing cursors.

    A run that fails part way has already moved some cursors in memory, so the
    saved state is reloaded first. One failure prints api_error; a failure that
    has lasted past MAX_API_FAILURE_SECONDS across runs prints api_unreachable.
    """
    state = load_state() or {"initialized": False, "works": {}}
    now = time.time()
    since = state.setdefault("apiFailingSince", now)
    save_state(state)
    kind = "api_unreachable" if now - since > MAX_API_FAILURE_SECONDS else "api_error"
    emit({"kind": kind, "error": str(error)[:300]})


def main():
    once = "--once" in sys.argv
    max_minutes = 110
    if "--max-minutes" in sys.argv:
        max_minutes = float(sys.argv[sys.argv.index("--max-minutes") + 1])
    state = load_state() or {"initialized": False, "works": {}}
    deadline = time.time() + max_minutes * 60
    failing_since = None
    while True:
        try:
            triggers = check(state)
            failing_since = None
            state.pop("apiFailingSince", None)
            save_state(state)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
            if once:
                report_once_failure(error)
                return
            failing_since = failing_since or time.time()
            if time.time() - failing_since > MAX_API_FAILURE_SECONDS:
                emit({"kind": "api_unreachable", "error": str(error)[:300]})
                return
            triggers = []
        if triggers:
            for trigger in triggers:
                emit(trigger)
            return
        if once:
            emit({"kind": "quiet", "works": len(state["works"])})
            return
        if time.time() >= deadline:
            emit({"kind": "timeout", "works": len(state["works"])})
            return
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()
