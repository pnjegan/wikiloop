"""
WikiLoop — crawl_anthropic.py
Ingests Anthropic docs via platform.claude.com/llms.txt.
Direct markdown endpoints — no JS rendering needed.
"""

import re
import sys
import time
import logging
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlparse

import requests

from ingest import ingest, slugify, RAW_DIR, WIKILOOP_ROOT

_LOG_DIR = WIKILOOP_ROOT / 'logs'
_LOG_DIR.mkdir(exist_ok=True)

_logger = logging.getLogger('wikiloop.crawl_anthropic')
_logger.setLevel(logging.DEBUG)
if not _logger.handlers:
    _fh = logging.FileHandler(_LOG_DIR / 'crawl_anthropic.log')
    _fh.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
    _logger.addHandler(_fh)

LLMS_TXT_URL = 'https://platform.claude.com/llms.txt'

# CCAF-relevant path prefixes (English only)
RELEVANT_PREFIXES = (
    '/docs/en/claude-code/',
    '/docs/en/build-with-claude/',
    '/docs/en/agents-and-tools/',
    '/docs/en/about-claude/models/',
    '/docs/en/agent-sdk/',
)


def fetch_llms_txt() -> str:
    """Fetch llms.txt content."""
    resp = requests.get(LLMS_TXT_URL, timeout=30)
    resp.raise_for_status()
    return resp.text


def extract_urls(text: str) -> list[str]:
    """Extract all .md URLs from llms.txt, filtered to CCAF-relevant sections."""
    urls = re.findall(r'https://platform\.claude\.com/docs/en/[^\s)]+\.md', text)
    filtered = []
    for url in urls:
        parsed = urlparse(url)
        if any(parsed.path.startswith(p) for p in RELEVANT_PREFIXES):
            filtered.append(url)
    return sorted(set(filtered))


def check_already_ingested(urls: list[str]) -> tuple[list[str], list[str]]:
    """Split URLs into already-ingested and new."""
    existing = set()
    for f in RAW_DIR.glob('*.md'):
        existing.add(f.stem)

    already = []
    new = []
    for url in urls:
        slug = slugify(url)
        if slug in existing:
            already.append(url)
        else:
            new.append(url)
    return already, new


def crawl(sleep_between: float = 0.5) -> dict:
    """Main crawl: fetch llms.txt, filter, ingest new URLs."""
    print("Fetching llms.txt...")
    text = fetch_llms_txt()
    urls = extract_urls(text)
    print(f"Found {len(urls)} CCAF-relevant URLs in llms.txt")

    already, new = check_already_ingested(urls)
    print(f"Already ingested: {len(already)}")
    print(f"New to ingest: {len(new)}")

    results = {'total': len(urls), 'already': len(already), 'ingested': 0, 'failed': 0, 'details': []}

    for i, url in enumerate(new, 1):
        print(f"\n  [{i}/{len(new)}] {url}")
        try:
            path = ingest(url)
            results['ingested'] += 1
            results['details'].append({'url': url, 'status': 'ingested', 'path': str(path.relative_to(WIKILOOP_ROOT))})
            _logger.info('ingested | %s', url)
        except Exception as e:
            results['failed'] += 1
            results['details'].append({'url': url, 'status': 'failed', 'error': str(e)})
            _logger.error('failed | %s | %s', url, e)
            print(f"    FAILED: {e}")

        if i < len(new):
            time.sleep(sleep_between)

    # Write crawl report
    report_path = WIKILOOP_ROOT / 'crawl_report.md'
    now = datetime.now(timezone.utc).isoformat()
    lines = [
        f"# Anthropic Docs Crawl Report",
        f"Generated: {now}\n",
        f"## Summary",
        f"- Total URLs in llms.txt (CCAF-relevant): {results['total']}",
        f"- Already ingested: {results['already']}",
        f"- Newly ingested: {results['ingested']}",
        f"- Failed: {results['failed']}\n",
    ]
    if results['details']:
        lines.append("## Details\n")
        for d in results['details']:
            if d['status'] == 'ingested':
                lines.append(f"- INGESTED: {d['url']} → {d['path']}")
            else:
                lines.append(f"- FAILED: {d['url']} — {d.get('error', 'unknown')}")
    if already:
        lines.append(f"\n## Already Ingested ({len(already)})\n")
        for url in already:
            lines.append(f"- {url}")

    report_path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f"\nCrawl report: {report_path.relative_to(WIKILOOP_ROOT)}")

    print(f"\n--- Summary ---")
    print(f"Total URLs:      {results['total']}")
    print(f"Already ingested: {results['already']}")
    print(f"Newly ingested:  {results['ingested']}")
    print(f"Failed:          {results['failed']}")

    return results


if __name__ == "__main__":
    crawl()
