"""
WikiLoop — ingest_from_bb.py
Pulls bookmarks from BookmarkBrain API and saves as raw/ files.
Usage: python src/ingest_from_bb.py [--min-signal 4] [--limit 100] [--since 2026-04-01] [--dry-run]

When signalScore is 0 (AI not yet run), uses content length as fallback:
  200+ chars = signal 6, 100-199 = signal 4, <100 = signal 2
"""

import os
import sys
import json
import requests
from pathlib import Path

WIKILOOP_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = WIKILOOP_ROOT / 'raw'

BB_API_URL = os.getenv('BB_API_URL', 'http://localhost:3001/api/bookmarks')
BB_EXPORT_URL = os.getenv('BB_EXPORT_URL', 'http://localhost:3001/api/bookmarks/export')
BB_API_KEY = os.getenv('BOOKMARKBRAIN_API_KEY', '')


def fetch_all_bookmarks(since: str = None, limit: int = 500) -> list:
    """Fetch raw bookmark objects from the API."""
    params = {"limit": limit}
    if since:
        params["since"] = since

    resp = requests.get(
        BB_API_URL,
        headers={"X-API-Key": BB_API_KEY},
        params=params,
        timeout=30
    )
    resp.raise_for_status()
    data = resp.json()
    return data.get("bookmarks", [])


def effective_signal(bookmark: dict) -> int:
    """Get signal score, falling back to content length heuristic."""
    score = bookmark.get("signalScore") or 0
    if score > 0:
        return score
    # Fallback: estimate from content length
    text = bookmark.get("content", {}).get("text", "")
    length = len(text)
    if length >= 200:
        return 6
    elif length >= 100:
        return 4
    else:
        return 2


def slugify(text: str) -> str:
    import re
    s = text.lower()
    s = re.sub(r'[^a-z0-9]+', '-', s)
    s = s.strip('-')
    return s[:60]


def bookmark_to_markdown(b: dict) -> tuple:
    """Convert a bookmark dict to (filename, markdown_content)."""
    content = b.get("content", {})
    text = content.get("text", "")
    title = content.get("title") or text[:80] or "untitled"
    author = content.get("author", {})
    author_name = author.get("displayName", "unknown")
    platform = b.get("platform", "website")
    tags = b.get("userContext", {}).get("tags", [])
    bookmarked_at = b.get("timestamps", {}).get("bookmarkedAt", "")
    date = bookmarked_at.split("T")[0] if bookmarked_at else "unknown"
    signal = effective_signal(b)
    key_insight = b.get("keyInsight", "")
    action = b.get("action", "read_later")
    ai_summary = b.get("aiSummary", "")

    author_slug = slugify(author_name)
    topic_slug = slugify(title)
    filename = f"{date}-{platform}-{author_slug}-{topic_slug}.md"

    tags_str = f"[{', '.join(tags)}]" if tags else "[]"

    md = f"""---
source: bookmarkbrain
platform: {platform}
original_url: {b.get('url', '')}
author: {author_name}
saved_at: {bookmarked_at}
tags: {tags_str}
signal_score: {signal}
key_insight: "{(key_insight or '').replace('"', '\\"')}"
action: {action}
compiled: false
---

# {title}

{text}
"""

    if ai_summary or key_insight or signal > 0:
        md += "\n## AI Analysis\n"
        if ai_summary:
            md += f"Summary: {ai_summary}\n"
        if key_insight:
            md += f"Key Insight: {key_insight}\n"
        md += f"Signal Score: {signal}/10\n"
        if action:
            md += f"Recommended Action: {action}\n"

    note = b.get("userContext", {}).get("note", "")
    if note and not note.startswith("AI:"):
        md += f"\n## User Note\n{note}\n"

    return filename, md


def already_ingested(filename: str) -> bool:
    return (RAW_DIR / filename).exists()


def main():
    min_signal = 5
    since = None
    limit = 500
    dry_run = False

    args = sys.argv[1:]
    if "--min-signal" in args:
        idx = args.index("--min-signal")
        min_signal = int(args[idx + 1])
    if "--since" in args:
        idx = args.index("--since")
        since = args[idx + 1]
    if "--limit" in args:
        idx = args.index("--limit")
        limit = int(args[idx + 1])
    if "--dry-run" in args:
        dry_run = True

    print(f"Fetching bookmarks from BookmarkBrain...")
    print(f"  minSignal={min_signal} (using content-length fallback if AI score=0)")
    print(f"  limit={limit}, since={since or 'all time'}")
    if dry_run:
        print(f"  DRY RUN — no files will be written")
    print()

    try:
        all_bookmarks = fetch_all_bookmarks(since=since, limit=limit)
    except Exception as e:
        print(f"Error connecting to BookmarkBrain API: {e}")
        print(f"Is bookmarkbrain running? Check: pm2 status")
        sys.exit(1)

    print(f"Fetched {len(all_bookmarks)} bookmarks from API")

    # Filter by effective signal
    qualifying = [b for b in all_bookmarks if effective_signal(b) >= min_signal]
    print(f"Qualifying (signal >= {min_signal}): {len(qualifying)}")

    # Platform breakdown
    platforms = {}
    text_lengths = []
    for b in qualifying:
        p = b.get("platform", "unknown")
        platforms[p] = platforms.get(p, 0) + 1
        text_lengths.append(len(b.get("content", {}).get("text", "")))

    print(f"\nPlatform breakdown:")
    for p, count in sorted(platforms.items(), key=lambda x: -x[1]):
        print(f"  {p}: {count}")

    avg_len = sum(text_lengths) / len(text_lengths) if text_lengths else 0
    print(f"\nAverage text length: {avg_len:.0f} chars")

    # Convert to markdown and check for duplicates
    to_ingest = []
    skipped = 0
    for b in qualifying:
        filename, md = bookmark_to_markdown(b)
        if already_ingested(filename):
            skipped += 1
        else:
            to_ingest.append((filename, md))

    print(f"\nNew to ingest: {len(to_ingest)}")
    print(f"Already ingested: {skipped}")

    if to_ingest:
        print(f"\nSample filenames:")
        for fn, _ in to_ingest[:5]:
            print(f"  {fn}")

    if dry_run:
        print(f"\nDRY RUN complete. Would ingest {len(to_ingest)} files.")
        return

    # Write files
    for filename, md in to_ingest:
        path = RAW_DIR / filename
        path.write_text(md, encoding='utf-8')
        print(f"  + {filename}")

    print(f"\nDone: {len(to_ingest)} new, {skipped} already ingested")

    if to_ingest:
        print(f"\nRun loop to compile:")
        print(f"  python src/loop.py --once")


if __name__ == "__main__":
    main()
