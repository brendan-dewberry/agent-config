#!/usr/bin/env python3
"""Deliver RMR Factory events to the T3 threads that own their runs.

Usage: bridge.py              (started by tools/coder/startup.sh on dew-team)
       bridge.py --dry-run --cycles N   (print what it would send, change nothing)

A run a thread owns in routes.json gets a live event stream: every question,
stop and failure from it reaches the owner within seconds. RMR Lead's turn
results (`lead_update`) and its Slack DMs are not sent: they are appended to
the owner's digest file, which the thread reads at its wake with
`relay.py digest`. Once a
minute one call lists recent Factory runs, which finds new runs and catches
DMs, failures and needs-attention changes on runs nobody claimed; those go to
the default thread. Delivery uses `t3 thread send`, one message per thread,
and waits while a thread has a question pending. A thread that no longer
exists or is archived hands its runs back to the default thread.

Cursors live in watch-state.json in the state directory, so a restart resumes
where it stopped. Run one copy: a lock in the state directory enforces it.
The process restarts itself when this file or factory.py changes on disk.
"""

import fcntl
import http.client
import json
import os
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import factory  # noqa: E402

DRY_RUN = "--dry-run" in sys.argv
CYCLES = int(sys.argv[sys.argv.index("--cycles") + 1]) if "--cycles" in sys.argv else None
LIST_SECONDS = 60
FLUSH_SECONDS = 15
STREAM_READ_TIMEOUT = 120
API_ALERT_SECONDS = 600
DM_TOOLS = {"slack_direct_message"}
QUESTION_TOOLS = {"ask_user"}
# Kept for the owner's wake instead of sent: most Lead turns need nothing from the owner.
DIGEST_KINDS = {"lead_update"}
# A claimed run asks its owner with ask_user, so its DMs wait for the wake too. Unclaimed runs (Porter,
# Slack-started work) ask only by DM, so theirs still reach the default thread at once.
CLAIMED_DIGEST_KINDS = {"slack_dm"}
# The activity each streamed event implies, so the list check doesn't report it a second time.
STREAMED_ACTIVITY = {"run_question": "needs_attention", "run_stopped": "stopped"}
ATTENTION_ACTIVITY = {"needs_attention", "stopped"}
STATE_PATH = os.path.join(factory.STATE_DIR, "watch-state.json")
HEARTBEAT = os.path.expanduser("~/.local/state/rmr-factory-bridge")
SKILL = os.path.expanduser("~/.agents/skills/rmr-factory/SKILL.md")
T3 = os.environ.get("T3_BIN") or os.path.expanduser("~/.local/bin/t3")
SOURCES = [os.path.abspath(__file__), os.path.join(HERE, "factory.py")]
API_ERRORS = (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException, json.JSONDecodeError)

lock = threading.Lock()
outbox = []  # (run id, event dict)
streams = {}  # run id -> thread
gone = set()  # owned runs whose stream returned 403 or 404
default_warned = [False]


def log(message):
    print(f"{factory.now_iso()} {message}", flush=True)


def load_state():
    try:
        with open(STATE_PATH) as f:
            state = json.load(f)
    except FileNotFoundError:
        state = {"works": {}}
    for key in ("children", "childrenInitialized", "apiFailingSince"):
        state.pop(key, None)
    state.setdefault("initialized", False)
    return state


def save_state(state):
    if DRY_RUN:
        return
    tmp = STATE_PATH + ".tmp"
    with open(tmp, "w") as f:
        json.dump(state, f, indent=2)
    os.replace(tmp, STATE_PATH)


def classify(work, event, owned):
    """The events a thread should see, from one Work event."""
    found = []
    base = {"workId": work["id"], "workTitle": work.get("title"), "createdAt": event.get("createdAt")}
    kind = event.get("type", "")
    data = event.get("data") or {}
    if kind == "actions.requested":
        for call in data.get("calls", []):
            args = call.get("args") or {}
            if call.get("toolName") in DM_TOOLS:
                found.append({**base, "kind": "slack_dm",
                              "to": args.get("to") or args.get("user") or args.get("recipient"),
                              "text": (args.get("text") or args.get("markdown") or json.dumps(args))[:4000]})
            elif call.get("toolName") in QUESTION_TOOLS:
                found.append({**base, "kind": "run_question", "prompt": str(args.get("prompt") or "")[:4000],
                              "choices": args.get("choices")})
    elif kind.startswith("work.") and kind.endswith("stopped"):
        # work.spend_stopped carries costUsd and limitUsd: a run at its limit resumes only on a person's reply.
        found.append({**base, "kind": "run_stopped", "reason": kind[len("work."):], "data": data})
    elif kind.endswith(".failed") or kind.endswith(".error"):
        found.append({**base, "kind": "run_failed", "eventType": kind, "data": json.dumps(data)[:1000]})
    elif owned and kind == "turn.completed" and data.get("result"):
        found.append({**base, "kind": "lead_update", "text": str(data["result"])[:4000]})
    return found


def enqueue(events):
    with lock:
        outbox.extend(events)


def stream(run_id, state):
    """Follow one owned run's event stream until it's no longer owned."""
    work = {"id": run_id}
    while run_id not in state["works"]:
        # A run the list hasn't seen is old: start at its current cursor, not its history.
        try:
            cursor = get(f"/v2/works/{run_id}/status").get("eventCursor") or 0
            with lock:
                state["works"].setdefault(run_id, {"cursor": cursor})
        except urllib.error.HTTPError as error:
            log(f"stream {run_id}: HTTP {error.code} reading status, stopping")
            gone.add(run_id)
            with lock:
                streams.pop(run_id, None)
            return
        except API_ERRORS:
            time.sleep(10)
    while True:
        routes = factory.load_routes()
        if run_id not in routes.get("runs", {}):
            break
        with lock:
            cursor = state["works"].setdefault(run_id, {"cursor": 0})["cursor"]
            work["title"] = state["works"][run_id].get("title")
        req = urllib.request.Request(
            f"{factory.API}/v2/works/{run_id}/events?after={cursor}",
            headers={"Authorization": "Bearer " + factory.read_key(), "Accept": "text/event-stream",
                     "Last-Event-ID": str(cursor)})
        try:
            with urllib.request.urlopen(req, timeout=STREAM_READ_TIMEOUT) as response:
                data_lines = []
                for raw in response:
                    line = raw.decode().rstrip("\n").rstrip("\r")
                    if line.startswith("data:"):
                        data_lines.append(line[5:].lstrip())
                    elif not line and data_lines:
                        event = json.loads("\n".join(data_lines))
                        data_lines = []
                        found = classify(work, event, owned=True)
                        enqueue([(run_id, e) for e in found])
                        with lock:
                            state["works"][run_id]["cursor"] = event.get("cursor", cursor)
                            for e in found:
                                if e["kind"] in STREAMED_ACTIVITY:
                                    state["works"][run_id]["streamed"] = STREAMED_ACTIVITY[e["kind"]]
                        if run_id not in factory.load_routes().get("runs", {}):
                            break
            # The server ends streams on its own schedule; an ended stream is not a result.
            time.sleep(5)
        except urllib.error.HTTPError as error:
            if error.code in (403, 404):
                log(f"stream {run_id}: HTTP {error.code}, stopping")
                gone.add(run_id)
                break
            time.sleep(10)
        except API_ERRORS:
            time.sleep(5)
    with lock:
        streams.pop(run_id, None)


def sync_streams(state, owned):
    if DRY_RUN:
        return
    with lock:
        missing = owned - set(streams) - gone
        for run_id in missing:
            streams[run_id] = threading.Thread(target=stream, args=(run_id, state), daemon=True)
    for run_id in missing:
        streams[run_id].start()


def get(path, tries=3):
    """GET with retries. Large pages sometimes arrive cut short (IncompleteRead)."""
    for attempt in range(tries):
        try:
            return factory.request("GET", path)
        except urllib.error.HTTPError:
            raise
        except API_ERRORS:
            if attempt == tries - 1:
                raise
            time.sleep(2 * (attempt + 1))


def new_events(work_id, cursor):
    events = []
    while True:
        page = get(f"/v2/works/{work_id}/logs?after={cursor}&limit=100")
        events.extend(page.get("items", []))
        cursor = page.get("nextCursor") or cursor
        if not page.get("hasMore"):
            return events, cursor


def list_runs(pages):
    works, cursor = [], None
    for _ in range(pages):
        path = f"/v2/works?agentId={factory.FACTORY_AGENT_ID}&owner=anyone&archived=include&limit=50"
        page = get(path + (f"&cursor={cursor}" if cursor else ""))
        works.extend(page.get("items", []))
        cursor = page.get("nextCursor")
        if not cursor:
            break
    return works


def check_runs(state, pages, owned):
    """Read the runs that changed since the last check."""
    found = []
    # Event cursors are one sequence across all Works. A run the list shows for the first time is
    # either new or an old run that changed since the last check, so its new events are above the
    # highest cursor known when the last check began.
    with lock:
        known_max = max((w.get("cursor") or 0 for w in state["works"].values()), default=0)
        floor = state.get("floor") or known_max
    for work in list_runs(pages):
        run_id = work["id"]
        with lock:
            new = run_id not in state["works"]
            known = state["works"].setdefault(run_id, {"cursor": 0})
            known["title"] = work.get("title")
        if new and not state["initialized"]:
            # A first start with no saved cursors treats existing runs as history.
            known["cursor"] = get(f"/v2/works/{run_id}/status").get("eventCursor") or 0
        elif new:
            known["cursor"] = floor
        activity = work.get("activity")
        if state["initialized"] and activity in ATTENTION_ACTIVITY and activity != known.get("activity"):
            # The stream reports an owned run's questions and stops as they happen; this check is the
            # backstop for unowned runs and for anything the stream's classify() doesn't recognize.
            if known.get("streamed") != activity:
                status = get(f"/v2/works/{run_id}/status")
                found.append((run_id, {"kind": "run_" + activity, "workId": run_id,
                                       "workTitle": work.get("title"), "questions": status.get("questions")}))
        if activity != known.get("activity"):
            known.pop("streamed", None)
        known["activity"] = activity
        if run_id in owned or work.get("updatedAt") == known.get("updatedAt"):
            continue
        events, cursor = new_events(run_id, known["cursor"])
        for event in events:
            found += [(run_id, e) for e in classify(work, event, owned=False)]
        with lock:
            known["cursor"] = cursor
            known["updatedAt"] = work.get("updatedAt")
    enqueue(found)
    state["floor"] = max(floor, known_max)


def thread_state(thread_id):
    """'open', 'busy' (a question is pending) or 'closed'."""
    if DRY_RUN:
        return "open"
    result = subprocess.run([T3, "thread", "show", thread_id, "--json"], capture_output=True, text=True, timeout=60)
    if result.returncode != 0:
        return "closed" if "no longer available" in (result.stdout + result.stderr) else "open"
    thread = json.loads(result.stdout).get("thread") or {}
    if thread.get("archived"):
        return "closed"
    return "busy" if thread.get("pendingRequestCount") or thread.get("status") == "waiting" else "open"


def send(thread_id, lines, note=None):
    body = (f"[Factory check] New RMR Factory events. Handle them with the rmr-factory skill ({SKILL})"
            + (f". {note}" if note else "") + ":\n\n```\n" + "\n".join(lines) + "\n```\n")
    if DRY_RUN:
        log(f"dry run: to {thread_id}, {len(lines)} events\n{body}")
        return True
    result = subprocess.run([T3, "thread", "send", thread_id, "-"], input=body, capture_output=True, text=True,
                            timeout=120)
    if result.returncode != 0:
        log(f"send to {thread_id} failed: {(result.stderr or result.stdout)[:300]}")
    return result.returncode == 0


def flush():
    with lock:
        pending = outbox[:]
        outbox.clear()
    if not pending:
        return
    routes = factory.load_routes()
    by_thread, held = {}, []
    for run_id, event in pending:
        by_thread.setdefault(factory.thread_for(run_id, routes), []).append((run_id, event))
    default = routes["default"]
    handed_back = {}
    for thread_id in list(by_thread):
        if thread_id == default:
            continue
        status = thread_state(thread_id)
        if status == "busy":
            held += by_thread.pop(thread_id)
        elif status == "closed":
            items = by_thread.pop(thread_id)
            for run_id in {r for r, _ in items}:
                if not DRY_RUN:
                    with factory.editing_routes() as editable:
                        factory.set_owner(editable, run_id, default)
            handed_back[thread_id] = len(items)
            by_thread.setdefault(default, []).extend(items)
    if default in by_thread:
        status = thread_state(default)
        if status != "open":
            held += by_thread.pop(default)
        if status == "closed" and not default_warned[0]:
            log(f"default thread {default} is closed or archived; holding its events until routes.json names another")
        default_warned[0] = status == "closed"
    claimed = routes.get("runs", {})

    def to_digest(run_id, event):
        return event["kind"] in DIGEST_KINDS or (event["kind"] in CLAIMED_DIGEST_KINDS and run_id in claimed)

    for thread_id in list(by_thread):
        held_back = [(r, e) for r, e in by_thread[thread_id] if to_digest(r, e)]
        if held_back:
            lines = [json.dumps({**e, "factoryRun": r}) for r, e in held_back]
            if DRY_RUN:
                log(f"dry run: {len(lines)} events to the digest of {thread_id}")
            else:
                factory.append_digest(thread_id, lines)
            by_thread[thread_id] = [(r, e) for r, e in by_thread[thread_id] if not to_digest(r, e)]
            if not by_thread[thread_id]:
                del by_thread[thread_id]
    for thread_id, items in by_thread.items():
        note = None
        if thread_id == default and handed_back:
            note = "Runs from closed threads were handed back to you: " + ", ".join(handed_back)
        lines = [json.dumps({**e, "factoryRun": r}) for r, e in items]
        for start in range(0, len(lines), 40):
            if not send(thread_id, lines[start:start + 40], note):
                held += items[start:start + 40]
    with lock:
        outbox[:0] = held


def heartbeat(info):
    if DRY_RUN:
        return
    os.makedirs(os.path.dirname(HEARTBEAT), exist_ok=True)
    with open(HEARTBEAT, "w") as f:
        json.dump({"at": factory.now_iso(), **info}, f)


def main():
    lock_file = open(os.path.join(factory.STATE_DIR, "bridge.lock"), "w")
    try:
        fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        sys.exit("Another bridge is running.")
    started = {path: os.path.getmtime(path) for path in SOURCES}
    state = load_state()
    log(f"bridge started, {len(state['works'])} runs known, dry run {DRY_RUN}")
    failing_since, alerted, cycle, next_list = None, False, 0, 0
    while CYCLES is None or cycle < CYCLES:
        if any(os.path.getmtime(p) != t for p, t in started.items()):
            log("source changed, restarting")
            save_state(state)
            os.execv(sys.executable, [sys.executable, "-I", os.path.abspath(__file__)] + sys.argv[1:])
        if time.time() >= next_list:
            try:
                # List first, so a new run starts its stream at cursor 0 and an old one at its baseline.
                owned = set(factory.load_routes().get("runs", {}))
                check_runs(state, 4 if cycle == 0 else 1, owned)
                state["initialized"] = True
                sync_streams(state, owned)
                failing_since, alerted = None, False
                cycle += 1
            except API_ERRORS as error:
                failing_since = failing_since or time.time()
                log(f"list failed: {str(error)[:200]}")
                if time.time() - failing_since > API_ALERT_SECONDS and not alerted:
                    enqueue([(None, {"kind": "api_unreachable", "since": failing_since, "error": str(error)[:300]})])
                    alerted = True
            next_list = time.time() + LIST_SECONDS
            with lock:
                save_state(state)
            heartbeat({"streams": len(streams), "queued": len(outbox), "failingSince": failing_since})
        flush()
        if CYCLES is not None and cycle >= CYCLES:
            break
        time.sleep(FLUSH_SECONDS)


if __name__ == "__main__":
    main()
