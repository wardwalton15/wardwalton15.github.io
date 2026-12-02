#!/usr/bin/env python3
"""Add new Substack posts to data/writing.json.

Reads the Substack RSS feed and adds every post published after the
`last_seen` timestamp in .github/substack-sync.json. Existing entries are
never modified, so hand-edited categories, descriptions and `featured`
flags are safe, and a post you delete from writing.json stays deleted.

New entries get an empty `category` and `kind: "essay"`; edit them by hand
if you want something more specific.

Usage: python3 .github/scripts/sync_substack.py [--dry-run]
Standard library only.
"""

import html
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

FEED_URL = "https://wardwalton.substack.com/feed"
ROOT = Path(__file__).resolve().parents[2]
WRITING = ROOT / "data" / "writing.json"
STATE = ROOT / ".github" / "substack-sync.json"
SITEMAP = ROOT / "sitemap.xml"
SITEMAP_PAGES = ("https://wardwalton15.github.io/", "https://wardwalton15.github.io/writing.html")
LOCAL_TZ = ZoneInfo("America/New_York")

# Substack uses the subtitle as the feed description, or falls back to the
# opening of the post body. Long ones are body text, so they're left out.
MAX_DESCRIPTION = 160


def fetch_feed() -> bytes:
    request = urllib.request.Request(FEED_URL, headers={"User-Agent": "personal-site-substack-sync"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def parse_items(feed: bytes) -> list[dict]:
    items = []
    for item in ET.fromstring(feed).iter("item"):
        link = (item.findtext("link") or "").strip().split("?")[0]
        published = item.findtext("pubDate")
        if not link or not published:
            continue
        items.append({
            "title": html.unescape(item.findtext("title") or "").strip(),
            "description": html.unescape(item.findtext("description") or "").strip(),
            "link": link,
            "published": parsedate_to_datetime(published).astimezone(timezone.utc),
        })
    return items


def to_entry(item: dict) -> dict:
    entry = {"title": item["title"]}
    if item["description"] and len(item["description"]) <= MAX_DESCRIPTION:
        entry["description"] = item["description"]
    entry["link"] = item["link"]
    entry["date"] = item["published"].astimezone(LOCAL_TZ).date().isoformat()
    entry["category"] = ""
    entry["kind"] = "essay"
    return entry


def update_sitemap(today: str) -> None:
    text = SITEMAP.read_text()
    for page in SITEMAP_PAGES:
        text = re.sub(
            rf"(<loc>{re.escape(page)}</loc>\s*<lastmod>)[^<]*(</lastmod>)",
            rf"\g<1>{today}\g<2>",
            text,
        )
    SITEMAP.write_text(text)


def main() -> int:
    dry_run = "--dry-run" in sys.argv
    state = json.loads(STATE.read_text())
    last_seen = datetime.fromisoformat(state["last_seen"].replace("Z", "+00:00"))
    posts = json.loads(WRITING.read_text())
    known_links = {post["link"].split("?")[0] for post in posts}

    items = parse_items(fetch_feed())
    if not items:
        print("Feed returned no posts; leaving everything unchanged.")
        return 1

    new_items = sorted(
        (i for i in items if i["published"] > last_seen and i["link"] not in known_links),
        key=lambda i: i["published"],
        reverse=True,
    )
    newest = max(i["published"] for i in items)

    for item in new_items:
        print(f"New post: {item['published'].date()}  {item['title']}")
    if not new_items:
        print("No new posts.")
    if dry_run:
        return 0

    if new_items:
        posts = [to_entry(i) for i in new_items] + posts
        WRITING.write_text(json.dumps(posts, indent=2, ensure_ascii=False) + "\n")
        update_sitemap(datetime.now(LOCAL_TZ).date().isoformat())

    if newest > last_seen:
        state["last_seen"] = newest.strftime("%Y-%m-%dT%H:%M:%SZ")
        STATE.write_text(json.dumps(state, indent=2) + "\n")

    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            out.write(f"added={len(new_items)}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
