#!/usr/bin/env python3
"""Generate data/changelog.json from the repo's git history.

Keeps intentional work and drops automated noise (news-refresh commits,
wire-snapshot commits, merges). Every entry links to its commit on GitHub,
so the shipped log is evidence, not assertion. Run at build time — the Pages
checkout carries full history (fetch-depth: 0).
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "changelog.json"
REPO_URL = "https://github.com/Crow0077/xhuljano-tech-blog"
MAX_COMMITS = 50

# A conventional-commit type prefix, e.g. "feat:", "cron:", "ai-news:".
PREFIX_RE = re.compile(r"^([a-z][a-z0-9_-]*)\s*:\s+", re.I)
# No-prefix subjects that are plainly news refreshes.
NEWS_START_RE = re.compile(r"^(?:update|deploy)\s+ai[-\s]news|^ai[-\s]news", re.I)
# Types that are always automation/news, regardless of content.
ALWAYS_AUTO_TYPES = {"cron", "news", "ai-news"}
# Types that are automation only when the subject is about the AI news wire.
NEWS_TYPES = {"update", "deploy"}
EXCLUDE_SUBSTRINGS = ("[skip ci]", "snapshot wire archive")


def is_automated(subject: str) -> bool:
    if any(s in subject for s in EXCLUDE_SUBSTRINGS):
        return True
    low = subject.lower()
    has_news = "ai news" in low or "ai-news" in low
    m = PREFIX_RE.match(subject)
    if m:
        t = m.group(1).lower()
        if t in ALWAYS_AUTO_TYPES:
            return True
        if t in NEWS_TYPES and has_news:
            return True
        return False  # a meaningful type prefix => intentional work
    return bool(NEWS_START_RE.match(subject))


def collect(limit: int = MAX_COMMITS, scan: int = 300) -> list[dict]:
    fmt = "%H%x1f%h%x1f%ad%x1f%s%x1f%P"
    raw = subprocess.run(
        ["git", "log", f"--pretty=format:{fmt}", "--date=short", "-n", str(scan)],
        cwd=ROOT, check=True, capture_output=True, text=True).stdout
    kept: list[dict] = []
    for rec in raw.split("\n"):
        if not rec.strip():
            continue
        parts = rec.split("\x1f")
        if len(parts) < 5:
            continue
        full, short, date, subject, parents = parts[:5]
        if len(parents.split()) > 1:            # merge commit
            continue
        if is_automated(subject):
            continue
        kept.append({
            "sha": short,
            "date": date,
            "title": subject,
            "url": f"{REPO_URL}/commit/{full}",
        })
        if len(kept) >= limit:
            break
    return kept


def main() -> int:
    commits = collect()
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "count": len(commits),
        "commits": commits,
    }
    OUT.write_text(json.dumps(payload, separators=(",", ":")) + "\n")
    print(f"changelog: {len(commits)} commits written (max {MAX_COMMITS})")
    return 0


if __name__ == "__main__":
    sys.exit(main())