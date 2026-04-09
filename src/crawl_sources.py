"""
WikiLoop — crawl_sources.py
Domain-driven source crawler. Reads domains[] from wiki.config.json
and fetches docs from llms.txt or sitemap.xml URLs.

Usage:
  python src/crawl_sources.py                    # crawl ALL enabled domains
  python src/crawl_sources.py databricks         # crawl one domain
  python src/crawl_sources.py --dry-run          # count URLs, don't fetch
  python src/crawl_sources.py databricks --dry-run
"""

import re
import sys
import json
import time
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlparse

import requests

WIKILOOP_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = WIKILOOP_ROOT / 'raw'
_LOG_DIR = WIKILOOP_ROOT / 'logs'
_LOG_DIR.mkdir(exist_ok=True)
RAW_DIR.mkdir(exist_ok=True)

_logger = logging.getLogger('wikiloop.crawl')
_logger.setLevel(logging.DEBUG)
if not _logger.handlers:
    _fh = RotatingFileHandler(_LOG_DIR / 'crawl.log', maxBytes=1_000_000, backupCount=3)
    _fh.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
    _logger.addHandler(_fh)


def load_config():
    with open(WIKILOOP_ROOT / 'wiki.config.json') as f:
        return json.load(f)


def make_slug(url: str, domain_id: str) -> str:
    """Generate unique slug: domain--last-two-path-segments."""
    parsed = urlparse(url)
    segments = [s for s in parsed.path.rstrip('/').split('/') if s]
    if len(segments) >= 2:
        parent = segments[-2]
        leaf = segments[-1].replace('.md', '').replace('.html', '')
        slug = f"{domain_id}--{parent}--{leaf}"
    elif segments:
        slug = f"{domain_id}--{segments[-1].replace('.md', '').replace('.html', '')}"
    else:
        slug = f"{domain_id}--untitled"
    return re.sub(r'[^a-z0-9-]+', '-', slug.lower()).strip('-')


def validate_url(url: str) -> bool:
    """Block SSRF: no private IPs, no file:// etc."""
    parsed = urlparse(url)
    if parsed.scheme not in ('https', 'http'):
        return False
    blocked = ['localhost', '127.0.0.1', '0.0.0.0', '169.254.', '10.', '192.168.', '172.16.']
    for b in blocked:
        if parsed.netloc.startswith(b):
            return False
    return True


def parse_llms_txt(source_url: str, url_filters: list[str]) -> list[str]:
    """Fetch llms.txt and extract matching URLs."""
    print(f"  Fetching {source_url}...")
    resp = requests.get(source_url, timeout=30)
    resp.raise_for_status()
    text = resp.text

    # Extract all URLs (http/https)
    all_urls = re.findall(r'https?://[^\s)]+', text)

    if not url_filters:
        return sorted(set(all_urls))

    filtered = []
    for url in all_urls:
        parsed = urlparse(url)
        if any(f in parsed.path for f in url_filters):
            filtered.append(url)
    return sorted(set(filtered))


def parse_sitemap(source_url: str, url_filters: list[str]) -> list[str]:
    """Fetch sitemap.xml and extract matching URLs."""
    print(f"  Fetching {source_url}...")
    resp = requests.get(source_url, timeout=30)
    resp.raise_for_status()
    text = resp.text

    urls = re.findall(r'<loc>(https?://[^<]+)</loc>', text)

    if not url_filters:
        return sorted(set(urls))

    filtered = []
    for url in urls:
        parsed = urlparse(url)
        if any(f in parsed.path for f in url_filters):
            filtered.append(url)
    return sorted(set(filtered))


def fetch_and_save(url: str, domain_id: str, source_type: str,
                   sleep_between: float = 0.5) -> bool:
    """Fetch a URL and save as markdown to raw/."""
    slug = make_slug(url, domain_id)
    output_path = RAW_DIR / f"{slug}.md"

    if output_path.exists():
        return False  # already ingested

    if not validate_url(url):
        _logger.warning('blocked URL (SSRF): %s', url)
        return False

    try:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
        content = resp.text

        # Max file size 500KB
        if len(content) > 500_000:
            content = content[:500_000] + '\n\n[Truncated at 500KB]'

        # Convert HTML to markdown if needed
        if '<html' in content[:500].lower():
            try:
                from markdownify import markdownify
                content = markdownify(content)
            except ImportError:
                pass  # save as-is

        # Add frontmatter
        now = datetime.now(timezone.utc).isoformat()
        md = f"""---
source: {source_url if source_type == 'manual' else source_type}
domain: {domain_id}
source_url: {url}
compiled: false
ingested_at: {now}
---

{content}
"""
        output_path.write_text(md, encoding='utf-8')
        time.sleep(sleep_between)
        return True

    except Exception as e:
        _logger.error('fetch failed | %s | %s', url, e)
        return False


def crawl_domain(domain: dict, dry_run: bool = False) -> dict:
    """Crawl a single domain. Returns stats."""
    did = domain['id']
    stype = domain['source_type']
    surl = domain.get('source_url', '')
    filters = domain.get('url_filters', [])

    stats = {'domain': did, 'total': 0, 'new': 0, 'already': 0, 'failed': 0}

    if stype == 'manual':
        print(f"  {did}: manual domain — drop files in raw/ with domain: {did}")
        return stats

    if not surl:
        print(f"  {did}: no source_url configured, skipping")
        return stats

    try:
        if stype == 'llms_txt':
            urls = parse_llms_txt(surl, filters)
        elif stype == 'sitemap':
            urls = parse_sitemap(surl, filters)
        else:
            print(f"  {did}: unknown source_type '{stype}'")
            return stats
    except Exception as e:
        print(f"  {did}: failed to fetch source — {e}")
        stats['failed'] = 1
        return stats

    stats['total'] = len(urls)
    print(f"  {did}: {len(urls)} URLs found")

    if dry_run:
        # Count already ingested
        existing = set(f.stem for f in RAW_DIR.glob('*.md'))
        for url in urls:
            slug = make_slug(url, did)
            if slug in existing:
                stats['already'] += 1
            else:
                stats['new'] += 1
        return stats

    for url in urls:
        slug = make_slug(url, did)
        if (RAW_DIR / f"{slug}.md").exists():
            stats['already'] += 1
        else:
            ok = fetch_and_save(url, did, stype)
            if ok:
                stats['new'] += 1
                print(f"    + {slug}")
            else:
                stats['failed'] += 1

    return stats


def main():
    args = sys.argv[1:]
    dry_run = '--dry-run' in args
    args = [a for a in args if a != '--dry-run']
    target_domain = args[0] if args else None

    config = load_config()
    domains = config.get('domains', [])

    if not domains:
        print("No domains configured in wiki.config.json")
        print("Add one: python src/cli.py domain add")
        return

    if target_domain:
        domains = [d for d in domains if d['id'] == target_domain]
        if not domains:
            print(f"Domain '{target_domain}' not found in config")
            return

    print(f"Crawling {'(DRY RUN) ' if dry_run else ''}{len(domains)} domain(s):\n")

    all_stats = []
    for domain in domains:
        if not domain.get('enabled', True):
            print(f"  {domain['id']}: disabled, skipping")
            continue
        stats = crawl_domain(domain, dry_run=dry_run)
        all_stats.append(stats)

    print(f"\n{'DRY RUN ' if dry_run else ''}Summary:")
    for s in all_stats:
        print(f"  {s['domain']:15s}  {s['already']:3d} existing  {s['new']:3d} new  {s['failed']:3d} failed  (of {s['total']})")


if __name__ == '__main__':
    main()
