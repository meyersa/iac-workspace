#!/usr/bin/env python3
"""Acquire downstream source without resetting or stashing existing work."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent


def git(path, *args):
    return subprocess.run(["git", "-C", str(path), *args], check=True,
                          text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.strip()


def load_manifest(path):
    entries = json.loads(path.read_text())["repositories"]
    seen = set()
    for entry in entries:
        name = entry["path"]
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", name) or name in seen:
            raise ValueError("Repository paths must be unique direct-child folder names")
        seen.add(name)
        if not isinstance(entry["managed"], bool):
            raise ValueError(f"{name}: managed must be boolean")
        if not re.fullmatch(r"(?:ssh://git@github.com/|git@github.com:)[\w.-]+/[\w.-]+\.git", entry["remote"]):
            raise ValueError(f"{name}: expected a GitHub SSH remote without credentials")
    return entries


def inspect_checkout(path, entry):
    if path.is_symlink() or not (path / ".git").exists():
        raise ValueError("expected an independent checkout, not a symlink or parent worktree")
    if Path(git(path, "rev-parse", "--show-toplevel")).resolve() != path.resolve():
        raise ValueError("checkout root mismatch")
    if git(path, "remote", "get-url", "origin") != entry["remote"]:
        raise ValueError("origin differs from manifest; reconcile manually")
    revision = git(path, "rev-parse", "HEAD")
    branch = git(path, "branch", "--show-current") or "(detached)"
    dirty = bool(git(path, "status", "--porcelain", "--untracked-files=normal"))
    return revision, branch, dirty


def handle(root, entry, mode):
    path = root / entry["path"]
    name = entry["path"]
    if not entry["managed"]:
        print(f"{name}: unmanaged; {'present' if path.exists() else 'absent'}; {entry.get('note', 'automatic checkout management disabled')}")
        return
    if not path.exists():
        if mode == "status":
            print(f"{name}: absent")
            return
        # A failed clone is left for inspection, never deleted or overwritten.
        subprocess.run(["git", "clone", "--", entry["remote"], str(path)], check=True)
        print(f"{name}: cloned")
        return
    revision, branch, dirty = inspect_checkout(path, entry)
    print(f"{name}: {branch} {revision} {'dirty' if dirty else 'clean'}")
    if mode != "update":
        return
    if dirty:
        raise ValueError("update refused: local changes (no stash or reset performed)")
    if branch == "(detached)":
        raise ValueError("update refused: detached HEAD")
    if git(path, "config", "--get", f"branch.{branch}.remote") != "origin":
        raise ValueError("update refused: branch does not track origin")
    upstream = git(path, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}")
    git(path, "fetch", "origin")
    git(path, "merge", "--ff-only", upstream)
    print(f"{name}: fast-forward check complete")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--status", action="store_true", help="local metadata only")
    mode.add_argument("--update", action="store_true", help="fetch and fast-forward clean tracked branches")
    args = parser.parse_args()
    selected = "status" if args.status else "update" if args.update else "clone"
    failed = False
    for entry in load_manifest(ROOT / "repos.json"):
        try:
            handle(ROOT, entry, selected)
        except (ValueError, OSError, subprocess.CalledProcessError) as exc:
            # Avoid dumping arbitrary git output or private remote configuration.
            detail = str(exc) if isinstance(exc, ValueError) else "Git operation failed; inspect checkout/authentication manually"
            print(f"{entry['path']}: {detail}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
