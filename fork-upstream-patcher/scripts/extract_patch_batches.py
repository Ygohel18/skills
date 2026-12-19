#!/usr/bin/env python3
"""
Extract unpatched upstream commits since a given date or SHA locally as ordered .patch files,
grouped into logical subsystem batches with a JSON manifest.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List


def run_git(repo: Path, args: List[str]) -> str:
    res = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return res.stdout


def sanitize_slug(name: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", name).strip("-").lower()
    return slug or "root"


def discover_commits(
    repo: Path, upstream: str, since: str | None, from_sha: str | None
) -> List[Dict[str, str]]:
    if from_sha:
        rev_range = f"{from_sha}..{upstream}"
        cmd = ["log", "--reverse", "--no-merges", "--cherry-pick", "--right-only", f"HEAD...{upstream}", rev_range]
        # When from_sha is explicit, use from_sha..upstream filtered by cherry-pick against HEAD
        cmd = ["log", "--reverse", "--no-merges", "--format=%H|%cs|%s", rev_range]
    else:
        cmd = ["log", "--reverse", "--no-merges", "--cherry-pick", "--right-only", "--format=%H|%cs|%s"]
        if since:
            cmd.append(f"--since={since}")
        cmd.append(f"HEAD...{upstream}")

    out = run_git(repo, cmd).strip()
    if not out:
        return []

    commits: List[Dict[str, str]] = []
    for line in out.splitlines():
        parts = line.split("|", 2)
        if len(parts) != 3:
            continue
        sha, date_str, subject = parts
        files_out = run_git(repo, ["diff-tree", "--no-commit-id", "--name-only", "-r", sha]).strip()
        files = [f for f in files_out.splitlines() if f]
        top_dir = files[0].split("/")[0] if files and "/" in files[0] else "root"
        commits.append({
            "sha": sha,
            "date": date_str,
            "subject": subject,
            "group": sanitize_slug(top_dir),
            "files": files,
        })
    return commits


def export_batches(
    repo: Path, commits: List[Dict[str, str]], out_dir: Path, batch_size: int
) -> Dict[str, object]:
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    grouped: Dict[str, List[Dict[str, str]]] = defaultdict(list)
    for c in commits:
        grouped[c["group"]].append(c)

    batches = []
    batch_num = 1
    for group_name, group_commits in grouped.items():
        for i in range(0, len(group_commits), batch_size):
            chunk = group_commits[i : i + batch_size]
            batch_name = f"batch-{batch_num:02d}-{group_name}"
            batch_dir = out_dir / batch_name
            batch_dir.mkdir(parents=True, exist_ok=True)

            patch_files = []
            for idx, commit in enumerate(chunk, start=1):
                patch_text = run_git(repo, ["format-patch", "-1", "--stdout", commit["sha"]])
                patch_name = f"{idx:04d}-{commit['sha'][:8]}.patch"
                patch_path = batch_dir / patch_name
                patch_path.write_text(patch_text, encoding="utf-8")
                patch_files.append(str(patch_path.relative_to(out_dir)))

            batches.append({
                "batch": batch_name,
                "group": group_name,
                "count": len(chunk),
                "commits": [
                    {"sha": c["sha"], "date": c["date"], "subject": c["subject"]}
                    for c in chunk
                ],
                "patches": patch_files,
            })
            batch_num += 1

    manifest = {
        "total_commits": len(commits),
        "total_batches": len(batches),
        "batches": batches,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Export unpatched upstream commits into local batch .patch files.")
    parser.add_argument("--repo", default=".", help="Path to local fork git repository")
    parser.add_argument("--upstream", default="upstream/main", help="Upstream ref (e.g. upstream/main)")
    parser.add_argument("--since", default=None, help="Only include commits on/after YYYY-MM-DD")
    parser.add_argument("--from-sha", default=None, help="Only include commits after this SHA")
    parser.add_argument("--batch-size", type=int, default=5, help="Max patches per batch (default: 5)")
    parser.add_argument("--out", default=".patch-queue", help="Output directory for local patches")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    out_dir = Path(args.out)
    if not out_dir.is_absolute():
        out_dir = repo / out_dir

    try:
        commits = discover_commits(repo, args.upstream, args.since, args.from_sha)
        manifest = export_batches(repo, commits, out_dir, max(1, args.batch_size))
    except subprocess.CalledProcessError as exc:
        print(f"Git error: {exc.stderr or exc}", file=sys.stderr)
        return 2

    print(
        f"Exported {manifest['total_commits']} commit(s) into "
        f"{manifest['total_batches']} batch(es) at {out_dir}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
