"""Run against temporary Git remotes, never a worker's Redo repository."""
import concurrent.futures
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parent
ORIGIN = "https://gitlab.redo.builders/redo/redoapp/product/redo"


class SlotTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.env = dict(HOME=str(self.home), CODER="true", GIT_CONFIG_NOSYSTEM="1",
                        PATH=f"{self.home}/.local/bin:/usr/bin:/bin")
        self.root = self.home / "project"
        self.root.mkdir()
        self.run_on("dew-01", TOOLS.parents[1] / "install.sh", "--target", self.home / ".")
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        (self.root / ".gitignore").write_text("cache\n")
        self.git("add", ".gitignore")
        self.git("commit", "-m", "seed")
        remote = self.home / "origin"
        self.git("init", "--bare", remote)
        self.git("remote", "add", "origin", remote)
        self.git("push", "origin", "main")
        # Use a local bare remote, including for the worker's origin check.
        self.script = self.home / "fixture"
        self.script.write_text((TOOLS / "workers").read_text().replace(ORIGIN, str(remote)))
        self.script.chmod(0o700)
        (self.home / "cloud-only").symlink_to(TOOLS / "cloud-only")

    def run_on(self, host, *cmd, cwd=None, fails=False):
        r = subprocess.run(cmd, env={**self.env, "CODER_WORKSPACE_NAME": host},
                           cwd=cwd or self.root, capture_output=True, text=True)
        self.assertEqual(bool(r.returncode), fails, (cmd, r.stdout, r.stderr))
        return r.stdout.strip()

    def git(self, *args, **options):
        return self.run_on("dew-01", "git", *args, **options)

    def invoke(self, *args, host="dew-team", **options):
        result = self.run_on(host, self.script, *args, **options)
        return json.loads(result) if result else None

    def test_concurrent_claims(self):
        def attempt(i):
            return subprocess.run([self.script, "claim", "dew-01", f"topic/{i}", "test", "r"],
                env={**self.env, "CODER_WORKSPACE_NAME": "dew-team"}, capture_output=True).returncode
        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            self.assertEqual(list(pool.map(attempt, range(12))).count(0), 4)
        rows = self.invoke("status")["reservations"]
        self.assertEqual([r["slot"] for r in rows], [1, 2, 3, 4])
        key = rows[0]["id"]
        self.invoke("claim", "dew-02", rows[0]["branch"], "other", "r", fails=True)
        self.invoke("attach", key, "task")
        self.invoke("attach", key, "stale", fails=True)
        self.invoke("release", key, "cancelled before dispatch")
        self.assertEqual(self.invoke("claim", "dew-01", "next", "other", "r")["slot"], 1)
        self.invoke("release", key, "stale", fails=True)
        self.assertEqual(len(self.invoke("status")["reservations"]), 4)

    def test_pool(self):
        for n in range(1, 6):
            host = f"dew-{n:02}"
            for slot in range(1, 5):
                row = self.invoke("claim", host, f"{host}/work{slot}", "test", "record")
                self.assertEqual(row["slot"], slot)
            self.invoke("claim", host, f"{host}/overflow", "test", "record", fails=True)
        self.assertEqual(len(self.invoke("status")["reservations"]), 20)

    def test_cleanup(self):
        host = "dew-01"
        for name in ("bazel", "bazelisk"):
            self.assertTrue((self.home / ".local/bin" / name).samefile(TOOLS / "cloud-only"))
            self.run_on(host, name, fails=True)
        trees = [self.home / f"slot{i}" for i in range(4)]
        for i, path in enumerate(trees):
            self.git("worktree", "add", "-b", f"work{i}", path)
        key = "a" * 24
        args = ("bind", key, host, "1", "work0")
        self.invoke(*args, host=host, fails=True)
        entry = self.invoke(*args, cwd=trees[0], host=host)
        self.invoke("bind", "b"*24, host, "1", "work1", cwd=trees[1], host=host, fails=True)
        self.assertEqual(len(self.invoke("reconcile", host=host)["unassigned"]), 3)
        tree = trees[0]
        self.git("commit", "--allow-empty", "-m", "unpublished", cwd=tree)
        head = self.git("rev-parse", "HEAD", cwd=tree)
        cleanup = ("cleanup", key, head)
        self.invoke(*cleanup, host=host, fails=True)
        self.invoke(*cleanup, "--unused", host=host, fails=True)
        self.git("push", "origin", "work0", cwd=tree)
        self.invoke("cleanup", key, entry["start"], host=host, fails=True)
        for flag in ("assume-unchanged", "skip-worktree"):
            self.git("update-index", "--" + flag, ".gitignore", cwd=tree)
            (tree / ".gitignore").write_text("keep this change")
            self.invoke(*cleanup, host=host, fails=True)
            self.assertEqual((tree / ".gitignore").read_text(), "keep this change")
            (tree / ".gitignore").write_text("cache\n")
            self.git("update-index", "--no-" + flag, ".gitignore", cwd=tree)
        for name in ("cache", "untracked"):
            (tree / name).write_text("preserve")
            self.invoke(*cleanup, host=host, fails=True)
            self.assertEqual((tree / name).read_text(), "preserve")
            (tree / name).unlink()
        self.assertEqual(self.invoke(*cleanup, host=host)["removed"], head)
        self.assertFalse(tree.exists())
        self.assertTrue(all(t.exists() for t in trees[1:]))
        entry = self.invoke("bind", "c"*24, host, "1", "trial", host=host, cwd=trees[1])
        # Unused slots can close while GitLab is offline. Used ones cannot.
        (self.home / "origin").rename(self.home / "offline")
        self.invoke("cleanup", entry["id"], entry["start"], "--unused", host=host)
        self.assertTrue(self.root.exists())
        # A crash after Git removes the checkout must not strand its slot.
        entry = self.invoke("bind", "d"*24, host, "1", "trial", host=host, cwd=trees[2])
        self.git("worktree", "remove", trees[2])
        retry = ("cleanup", entry["id"], entry["start"])
        self.invoke(*retry, host=host, fails=True)
        (self.home / ".local/state/coder-slots" / (entry["id"] + ".removing")).write_text(entry["start"])
        self.invoke(*retry, host=host)
        self.assertFalse(self.invoke("reconcile", host=host)["missing"])

    def test_cleanup_merged_branch_deleted_by_gitlab(self):
        host = "dew-01"
        tree = self.home / "merged"
        self.git("worktree", "add", "-b", "merged-topic", tree)
        key = "e" * 24
        self.invoke("bind", key, host, "1", "merged-topic", host=host, cwd=tree)
        self.git("commit", "--allow-empty", "-m", "pushed MR head", cwd=tree)
        head = self.git("rev-parse", "HEAD", cwd=tree)
        self.git("push", "origin", "merged-topic", cwd=tree)
        self.git("push", "origin", "--delete", "merged-topic", cwd=tree)

        glab = self.home / ".local/bin/glab"
        glab.write_text('#!/bin/sh\ncat "$HOME/merged-mr.json"\n')
        glab.chmod(0o700)
        response = self.home / "merged-mr.json"
        mr = dict(iid=42, state="merged", source_project_id=6, target_project_id=6,
                  source_branch="merged-topic", sha=head)
        cleanup = ("cleanup", key, head, "--merged-mr", "42")
        for mismatch in (dict(state="opened"), dict(sha="0" * 40),
                         dict(source_branch="other-topic"), dict(source_project_id=7)):
            response.write_text(json.dumps([{**mr, **mismatch}]))
            self.invoke(*cleanup, host=host, fails=True)
            self.assertTrue(tree.exists())

        response.write_text(json.dumps([mr]))
        self.git("push", "origin", "main:refs/heads/merged-topic")
        self.invoke(*cleanup, host=host, fails=True)
        self.assertTrue(tree.exists())
        self.git("push", "origin", "--delete", "merged-topic")
        self.assertEqual(self.invoke(*cleanup, host=host)["removed"], head)
        self.assertFalse(tree.exists())
        self.assertEqual(self.git("ls-remote", "origin", "refs/heads/merged-topic"), "")


if __name__ == "__main__":
    unittest.main()
