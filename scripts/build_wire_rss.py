#!/usr/bin/env python3
"""Generate an RSS 2.0 feed for the AI news wire from data/latest_news.json.

Run after the Hugo build (public/ exists), writing public/wire.xml — the same
generated-artifact pattern as wire.json. Items are the current wire headlines;
each links to the publisher's article.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "latest_news.json"
OUT = ROOT / "public" / "wire.xml"
SITE_URL = "https://crow0077.github.io/xhuljano-tech-blog/"
WIRE_PAGE = SITE_URL + "ai-news/"
FEED_TITLE = "Xhuljano — AI News Wire"
FEED_DESC = ("Source-linked AI headlines, refreshed automatically — shown as "
             "published, not independently verified.")
MAX_ITEMS = 25


def _rfc822(raw: str | None) -> str:
    if raw:
        try:
            dt = datetime.fromisoformat(raw)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return format_datetime(dt)
        except ValueError:
            pass
    return format_datetime(datetime.now(timezone.utc))


def build() -> str:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    items = data.get("items", [])[:MAX_ITEMS]
    out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">',
        "<channel>",
        f"<title>{escape(FEED_TITLE)}</title>",
        f"<link>{escape(WIRE_PAGE)}</link>",
        f"<description>{escape(FEED_DESC)}</description>",
        f'<atom:link href="{escape(SITE_URL + "wire.xml")}" rel="self" '
        'type="application/rss+xml"/>',
        "<language>en-us</language>",
        f"<lastBuildDate>{_rfc822(data.get('generated_at'))}</lastBuildDate>",
        "<generator>Xhuljano wire</generator>",
    ]
    for it in items:
        url = (it.get("url") or "").strip()
        title = (it.get("title") or "").strip()
        source = (it.get("source") or "").strip()
        out += [
            "<item>",
            f"<title>{escape(title)}</title>",
            f"<link>{escape(url)}</link>",
            f'<guid isPermaLink="true">{escape(url)}</guid>',
            f"<pubDate>{_rfc822(it.get('published_at'))}</pubDate>",
            f"<description>{escape(source)}</description>",
            "</item>",
        ]
    out += ["</channel>", "</rss>", ""]
    return "\n".join(out)


def main() -> int:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(), encoding="utf-8")
    n = len(json.loads(DATA.read_text(encoding="utf-8")).get("items", []))
    print(f"wire RSS: wrote {OUT} from {n} wire items")
    return 0


if __name__ == "__main__":
    sys.exit(main())