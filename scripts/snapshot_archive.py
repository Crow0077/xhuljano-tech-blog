#!/usr/bin/env python3
"""Snapshot the day's AI-news wire into data/wire_archive.json.

Rolling window: keeps the most recent KEEP_DAYS calendar days. Best-effort —
never fails the deploy. The commit message carries [skip ci] so the snapshot
push does not retrigger the build workflow.
"""
from __future__ import annotations

import json
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
LATEST = DATA / "latest_news.json"
ARCHIVE = DATA / "wire_archive.json"
KEEP_DAYS = 30
BOT_NAME = "wire-archive-bot"
BOT_EMAIL = "actions@users.noreply.github.com"


def merge_entries(existing: list[dict], wire: dict, today: str, keep_days: int = KEEP_DAYS) -> list[dict]:
    """Return entries sorted newest-first: today's wire replaces any existing
    entry for that day, and anything older than keep_days is dropped."""
    entries = [e for e in existing if e.get("date") != today]
    entries.append({"date": today, "wire": wire})
    cutoff = (date.fromisoformat(today) - timedelta(days=keep_days)).isoformat()
    entries = [e for e in entries if e.get("date", "") >= cutoff]
    entries.sort(key=lambda e: e.get("date", ""), reverse=True)
    return entries


def load_existing() -> list[dict]:
    if not ARCHIVE.exists():
        return []
    try:
        return json.loads(ARCHIVE.read_text()).get("entries", [])
    except (json.JSONDecodeError, OSError):
        return []


def main(argv: list[str]) -> int:
    no_git = "--no-git" in argv
    if not LATEST.exists():
        print("snapshot: no data/latest_news.json; nothing to do")
        return 0
    wire = json.loads(LATEST.read_text())
    today = (wire.get("generated_at") or "")[:10] or date.today().isoformat()
    entries = merge_entries(load_existing(), wire, today)
    payload = {"updated": wire.get("generated_at", ""), "entries": entries}
    ARCHIVE.write_text(json.dumps(payload, separators=(",", ":")) + "\n")
    print(f"snapshot: stored {today}; {len(entries)} entries in {KEEP_DAYS}-day window")

    if no_git:
        print("snapshot: --no-git set; skipping commit/push")
        return 0

    try:
        def run(*args: str) -> None:
            subprocess.run(args, cwd=ROOT, check=True, capture_output=True, text=True)

        run("git", "config", "user.name", BOT_NAME)
        run("git", "config", "user.email", BOT_EMAIL)
        run("git", "add", str(ARCHIVE))
        staged = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ROOT)
        if staged.returncode == 0:
            print("snapshot: archive unchanged; nothing to commit")
            return 0
        run("git", "commit", "-m", "chore: snapshot wire archive [skip ci]")
        push = subprocess.run(["git", "push", "origin", "HEAD:main"], cwd=ROOT,
                              capture_output=True, text=True)
        if push.returncode == 0:
            print("snapshot: pushed archive commit [skip ci]")
        else:
            print(f"snapshot: push failed (non-fatal): {push.stderr.strip()[:200]}",
                  file=sys.stderr)
    except subprocess.CalledProcessError as exc:
        print(f"snapshot: git step failed (non-fatal): {exc}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))