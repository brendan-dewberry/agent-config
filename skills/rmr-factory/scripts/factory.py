"""Shared pieces of the RMR Factory scripts: the Redo Agents API client and the
routes file that says which T3 thread owns each Factory run's updates.

State lives outside this repository, in RMR_FACTORY_STATE_DIR or
~/Documents/rmr-factory. The API key comes from REDO_AGENTS_API_KEY or
~/.config/redo-agents/api-key and is never printed.
"""

import fcntl
import glob
import json
import os
import sys
import urllib.request
from contextlib import contextmanager
from datetime import datetime, timezone

API = "https://agents.redo.builders"
FACTORY_AGENT_ID = "27ee6a6f-19c0-4be7-a1d0-1cb1b66efaec"
STATE_DIR = os.environ.get("RMR_FACTORY_STATE_DIR") or os.path.expanduser("~/Documents/rmr-factory")
ROUTES_PATH = os.path.join(STATE_DIR, "routes.json")
DIGEST_DIR = os.path.join(STATE_DIR, "digests")


def read_key():
    key = os.environ.get("REDO_AGENTS_API_KEY", "").strip()
    if not key:
        with open(os.path.expanduser("~/.config/redo-agents/api-key")) as f:
            key = f.read().strip()
    return key


def request(method, path, body=None, idempotency_key=None):
    """Call the Redo Agents API and return the parsed JSON response.

    HTTP errors raise urllib.error.HTTPError; the caller decides what a
    failure means.
    """
    headers = {"Authorization": "Bearer " + read_key()}
    data = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body).encode()
    if idempotency_key:
        headers["Idempotency-Key"] = idempotency_key
    req = urllib.request.Request(API + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_routes():
    try:
        with open(ROUTES_PATH) as f:
            return json.load(f)
    except FileNotFoundError:
        sys.exit(f"No {ROUTES_PATH}. The RMR Factory state lives on the Coder workspace dew-team: "
                 "message Factory from a thread there.")


def thread_for(run_id, routes):
    """The thread that owns a Factory run's updates, or the default thread."""
    return (routes.get("runs", {}).get(run_id) or {}).get("thread") or routes["default"]


@contextmanager
def editing_routes():
    """Yield the routes for editing and save them atomically under a lock."""
    with open(ROUTES_PATH + ".lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        routes = load_routes()
        yield routes
        tmp = ROUTES_PATH + ".tmp"
        with open(tmp, "w") as f:
            json.dump(routes, f, indent=2)
            f.write("\n")
        os.replace(tmp, ROUTES_PATH)


def set_owner(routes, run_id, thread_id, label=None):
    """Make thread_id the owner of run_id. The default thread needs no entry."""
    runs = routes.setdefault("runs", {})
    if thread_id == routes["default"]:
        runs.pop(run_id, None)
        return
    runs[run_id] = {"thread": thread_id, "label": label or (runs.get(run_id) or {}).get("label"), "since": now_iso()}


def set_mr_watcher(routes, iid, thread_id, label=None):
    """Make thread_id the thread told when merge request iid changes."""
    mrs = routes.setdefault("mrs", {})
    mrs[str(iid)] = {"thread": thread_id, "label": label or (mrs.get(str(iid)) or {}).get("label"),
                     "since": now_iso()}


def digest_path(thread_id):
    """The file of Lead turn results held for a thread to read at its wake."""
    return os.path.join(DIGEST_DIR, thread_id.replace("/", "_") + ".jsonl")


def append_digest(thread_id, lines):
    os.makedirs(DIGEST_DIR, exist_ok=True)
    with open(digest_path(thread_id), "a") as f:
        f.writelines(line + "\n" for line in lines)


def take_digest(thread_id):
    """Return and remove a thread's held entries. Renaming first leaves the bridge a fresh file to append to."""
    path = digest_path(thread_id)
    if os.path.exists(path):
        os.rename(path, f"{path}.reading.{os.getpid()}")
    entries = []
    for claimed in sorted(glob.glob(glob.escape(path) + ".reading.*")):
        with open(claimed) as f:
            entries += [json.loads(line) for line in f if line.strip()]
        os.remove(claimed)
    return entries
