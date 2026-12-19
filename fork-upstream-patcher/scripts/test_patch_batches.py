#!/usr/bin/env python3
"""Unit tests for extract_patch_batches.py using real temporary git repositories."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract_patch_batches import discover_commits, export_batches


def git(cwd: Path, args: list[str], env: dict | None = None) -> str:
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    res = subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        text=True,
        check=True,
        env=merged_env,
    )
    return res.stdout.strip()


class TestExtractPatchBatches(unittest.TestCase):
    def test_extracts_since_date_and_applies_in_batches(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            upstream = root / "upstream"
            fork = root / "fork"
            upstream.mkdir()

            # Initialize upstream repo with initial shared commit
            git(upstream, ["init", "-b", "main"])
            git(upstream, ["config", "user.email", "dev@example.com"])
            git(upstream, ["config", "user.name", "Dev"])
            (upstream / "README.md").write_text("# Base\n")
            git(upstream, ["add", "README.md"])
            git(
                upstream,
                ["commit", "-m", "chore: base"],
                env={"GIT_AUTHOR_DATE": "2026-09-01T10:00:00Z", "GIT_COMMITTER_DATE": "2026-09-01T10:00:00Z"},
            )

            # Clone into fork and add a custom fork commit
            subprocess.run(["git", "clone", str(upstream), str(fork)], check=True, capture_output=True)
            git(fork, ["config", "user.email", "fork@example.com"])
            git(fork, ["config", "user.name", "ForkDev"])
            (fork / "CUSTOM_FORK.md").write_text("Custom fork feature\n")
            git(fork, ["add", "CUSTOM_FORK.md"])
            git(fork, ["commit", "-m", "feat: custom fork branding"])

            # Add an old upstream commit (before cutoff) and 2 new commits (after cutoff)
            (upstream / "old.txt").write_text("old\n")
            git(upstream, ["add", "old.txt"])
            git(
                upstream,
                ["commit", "-m", "chore: pre-cutoff"],
                env={"GIT_AUTHOR_DATE": "2026-09-15T10:00:00Z", "GIT_COMMITTER_DATE": "2026-09-15T10:00:00Z"},
            )

            (upstream / "api").mkdir()
            (upstream / "api" / "handler.py").write_text("def handle(): return 'v2'\n")
            git(upstream, ["add", "api/handler.py"])
            git(
                upstream,
                ["commit", "-m", "feat(api): add handler"],
                env={"GIT_AUTHOR_DATE": "2026-11-01T10:00:00Z", "GIT_COMMITTER_DATE": "2026-11-01T10:00:00Z"},
            )

            (upstream / "ui").mkdir()
            (upstream / "ui" / "button.tsx").write_text("export const Btn = () => null;\n")
            git(upstream, ["add", "ui/button.tsx"])
            git(
                upstream,
                ["commit", "-m", "feat(ui): add button"],
                env={"GIT_AUTHOR_DATE": "2026-11-05T10:00:00Z", "GIT_COMMITTER_DATE": "2026-11-05T10:00:00Z"},
            )

            # Fetch upstream in fork as 'upstream' remote
            git(fork, ["remote", "add", "upstream", str(upstream)])
            git(fork, ["fetch", "upstream"])

            commits = discover_commits(fork, "upstream/main", since="2026-10-01", from_sha=None)
            self.assertEqual(len(commits), 2)
            self.assertEqual({c["group"] for c in commits}, {"api", "ui"})

            queue_dir = fork / ".patch-queue"
            manifest = export_batches(fork, commits, queue_dir, batch_size=5)
            self.assertEqual(manifest["total_commits"], 2)
            self.assertEqual(manifest["total_batches"], 2)
            self.assertTrue((queue_dir / "manifest.json").is_file())

            # Apply exported patches cleanly onto fork via git am --3way
            for b in json.loads((queue_dir / "manifest.json").read_text())["batches"]:
                patch_paths = [str(queue_dir / p) for p in b["patches"]]
                git(fork, ["am", "--3way", *patch_paths])

            self.assertTrue((fork / "CUSTOM_FORK.md").is_file())
            self.assertTrue((fork / "api" / "handler.py").is_file())
            self.assertTrue((fork / "ui" / "button.tsx").is_file())


if __name__ == "__main__":
    unittest.main()
