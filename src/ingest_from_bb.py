"""
WikiLoop — ingest_from_bb.py
Pulls bookmarks from BookmarkBrain API and saves as raw/ files.
Usage: python src/ingest_from_bb.py [--min-signal 6] [--since 2026-04-01]
"""

import sys
import json
import requests
from pathlib import Path

WIKILOOP_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = WIKILOOP_ROOT / 'raw'

BB_API_URL = "http://localhost:3001/api/bookmarks/export"
BB_API_KEY = "wikiloop-bridge-2026"


def fetch_bookmarks(min_signal: int = 5, since: str = None) -> list:
    params = {"minSignal": min_signal}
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
    return data.get("files", [])


def already_ingested(filename: str) -> bool:
    return (RAW_DIR / filename).exists()


def save_to_raw(filename: str, content: str) -> Path:
    path = RAW_DIR / filename
    path.write_text(content, encoding='utf-8')
    return path


def main():
    min_signal = 5
    since = None

    args = sys.argv[1:]
    if "--min-signal" in args:
        idx = args.index("--min-signal")
        min_signal = int(args[idx + 1])
    if "--since" in args:
        idx = args.index("--since")
        since = args[idx + 1]

    print(f"Fetching bookmarks from BookmarkBrain...")
    print(f"  minSignal={min_signal}, since={since or 'all time'}")

    try:
        files = fetch_bookmarks(min_signal, since)
    except Exception as e:
        print(f"Error connecting to BookmarkBrain API: {e}")
        print(f"Is bookmarkbrain running? Check: pm2 status")
        sys.exit(1)

    print(f"Found {len(files)} bookmarks matching filters")

    new = 0
    skipped = 0

    for f in files:
        filename = f["filename"]
        content = f["content"]

        if already_ingested(filename):
            skipped += 1
            continue

        save_to_raw(filename, content)
        print(f"  + {filename}")
        new += 1

    print(f"\nDone: {new} new, {skipped} already ingested")

    if new > 0:
        print(f"\nRun loop to compile:")
        print(f"  python src/loop.py --once")


if __name__ == "__main__":
    main()
