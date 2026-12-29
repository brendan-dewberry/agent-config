#!/usr/bin/env python3
"""Message or start RMR Factory runs and record which T3 thread owns their updates.

  relay.py send WORK_ID --thread THREAD_ID --key KEY (--text TEXT | --file PATH) [--label LABEL] [--dry-run]
  relay.py start --thread THREAD_ID --key KEY --title TITLE (--text TEXT | --file PATH) [--label LABEL] [--dry-run]
  relay.py claim RUN_ID --thread THREAD_ID [--label LABEL]
  relay.py release RUN_ID
  relay.py routes
  relay.py digest --thread THREAD_ID
  relay.py watch-mr IID --thread THREAD_ID [--label LABEL]
  relay.py unwatch-mr IID

`send` posts a message to a Factory run, or to a member run Factory started,
and once the API accepts it makes THREAD_ID the owner of that Factory run.
`start` begins a new Factory run with the given brief and claims it. `claim`
and `release` change ownership without sending anything; a released run goes
back to the default thread. bridge.py reads the same routes file to send each
event to its owner. KEY is the Idempotency-Key: reuse it only to retry the
same request. `digest` prints, as a JSON list, the RMR Lead turn results the
bridge held for THREAD_ID since the last call, and removes them. `watch-mr`
has the bridge tell THREAD_ID when a redo merge request's head, state,
finished pipeline, approvals or open threads change, and post `bugbot run`
on each new head; it stops watching once the MR merges or closes.
"""

import argparse
import json
import os
import sys
from urllib.parse import urlencode
from uuid import UUID

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import factory  # noqa: E402

MAX_DEPTH = 5


def factory_run_for(work_id):
    """Walk up from a Work to the Factory run that owns it."""
    try:
        current = str(UUID(work_id))
    except ValueError:
        sys.exit(f"Invalid Work ID: {work_id}")
    for _ in range(MAX_DEPTH):
        # A Work ID search returns routing metadata without the run's event history.
        query = urlencode({"q": current, "archived": "include", "limit": 1})
        items = factory.request("GET", f"/v2/works?{query}")["items"]
        work = next((item for item in items if item["id"] == current), None)
        if work is None:
            sys.exit(f"Work {current} is missing or inaccessible.")
        if work.get("agentId") == factory.FACTORY_AGENT_ID:
            return work
        current = work.get("parentWorkId")
        if not current:
            break
    sys.exit(f"{work_id} is not an RMR Factory run or a member run Factory started.")


def message_text(args):
    if args.file:
        with open(args.file) as f:
            return f.read()
    return args.text


def claim(run_id, thread_id, label):
    with factory.editing_routes() as routes:
        factory.set_owner(routes, run_id, thread_id, label)
        return factory.thread_for(run_id, routes)


def send(args):
    factory.load_routes()  # stop before sending when this machine has no routes
    run = factory_run_for(args.work_id)
    plan = {"workId": args.work_id, "factoryRun": run["id"], "factoryRunTitle": run.get("title"), "owner": args.thread}
    if args.dry_run:
        print(json.dumps({"dryRun": True, **plan, "message": message_text(args)[:300]}))
        return
    sent = factory.request("POST", f"/v2/works/{args.work_id}/messages",
                           {"content": message_text(args), "attachments": []}, args.key)
    owner = claim(run["id"], args.thread, args.label or run.get("title"))
    print(json.dumps({"sent": True, "messageId": sent.get("id"), **plan, "owner": owner}))


def start(args):
    factory.load_routes()
    body = {"agentSlug": "rmr-factory", "title": args.title, "workspace": {"kind": "none"}, "content": message_text(args)}
    if args.dry_run:
        print(json.dumps({"dryRun": True, "title": args.title, "owner": args.thread, "brief": body["content"][:300]}))
        return
    work = factory.request("POST", "/v2/works", body, args.key)
    owner = claim(work["id"], args.thread, args.label or args.title)
    print(json.dumps({"started": True, "factoryRun": work["id"], "title": work.get("title"), "owner": owner}))


def release(args):
    with factory.editing_routes() as routes:
        previous = factory.thread_for(args.run_id, routes)
        routes.get("runs", {}).pop(args.run_id, None)
        print(json.dumps({"released": args.run_id, "from": previous, "owner": routes["default"]}))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)

    def add_message_args(command):
        command.add_argument("--thread", required=True, help="Your T3 thread id (currentThreadId from t3_thread_list)")
        command.add_argument("--key", required=True, help="Idempotency-Key for this request")
        text = command.add_mutually_exclusive_group(required=True)
        text.add_argument("--text")
        text.add_argument("--file")
        command.add_argument("--label", help="Short name for the route, shown in routes.json")
        command.add_argument("--dry-run", action="store_true")

    send_command = commands.add_parser("send")
    send_command.add_argument("work_id")
    add_message_args(send_command)

    start_command = commands.add_parser("start")
    start_command.add_argument("--title", required=True)
    add_message_args(start_command)

    claim_command = commands.add_parser("claim")
    claim_command.add_argument("run_id")
    claim_command.add_argument("--thread", required=True)
    claim_command.add_argument("--label")

    release_command = commands.add_parser("release")
    release_command.add_argument("run_id")

    commands.add_parser("routes")

    digest_command = commands.add_parser("digest")
    digest_command.add_argument("--thread", required=True)

    watch_command = commands.add_parser("watch-mr")
    watch_command.add_argument("iid", type=int)
    watch_command.add_argument("--thread", required=True)
    watch_command.add_argument("--label")

    unwatch_command = commands.add_parser("unwatch-mr")
    unwatch_command.add_argument("iid", type=int)

    args = parser.parse_args()
    if args.command == "send":
        send(args)
    elif args.command == "start":
        start(args)
    elif args.command == "claim":
        run = factory_run_for(args.run_id)
        print(json.dumps({"claimed": run["id"], "owner": claim(run["id"], args.thread, args.label or run.get("title"))}))
    elif args.command == "release":
        release(args)
    elif args.command == "digest":
        print(json.dumps(factory.take_digest(args.thread), indent=2))
    elif args.command == "watch-mr":
        with factory.editing_routes() as routes:
            factory.set_mr_watcher(routes, args.iid, args.thread, args.label)
        print(json.dumps({"watching": args.iid, "thread": args.thread}))
    elif args.command == "unwatch-mr":
        with factory.editing_routes() as routes:
            entry = routes.get("mrs", {}).pop(str(args.iid), None)
        print(json.dumps({"unwatched": args.iid, "was": entry}))
    else:
        print(json.dumps(factory.load_routes(), indent=2))


if __name__ == "__main__":
    main()
