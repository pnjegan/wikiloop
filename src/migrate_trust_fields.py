"""
WikiLoop — migrate_trust_fields.py
Adds explored/confidence/wiki_role frontmatter to all wiki/ articles.

For each .md file in wiki/:
  - Adds explored: false (only human can set true)
  - Adds confidence: high/medium/low based on source signals
  - Adds wiki_role: article/source_summary/index based on path

Confidence heuristic:
  - Traces back to raw/ source. If source is llms.txt URL → high
  - If source is bookmarkbrain with signalScore >= 7 → medium
  - If source is bookmarkbrain with signalScore < 7 → low
  - If no source info found → medium (safe default)

Usage: python src/migrate_trust_fields.py [--dry-run]
"""

import sys
import re
from pathlib import Path

try:
    import frontmatter
except ImportError:
    import subprocess
    subprocess.run([sys.executable, '-m', 'pip', 'install', 'python-frontmatter', '-q', '--break-system-packages'])
    import frontmatter

WIKILOOP_ROOT = Path(__file__).resolve().parent.parent
WIKI_DIR = WIKILOOP_ROOT / 'wiki'
RAW_DIR = WIKILOOP_ROOT / 'raw'


def determine_wiki_role(file_path: Path) -> str:
    """Determine wiki_role from file path."""
    rel = str(file_path.relative_to(WIKILOOP_ROOT))
    name = file_path.name

    if name in ('index.md', 'registry.md'):
        return 'index'
    if '/people/' in rel:
        return 'source_summary'
    if '/concepts/' in rel or '/syntheses/' in rel or '/papers/' in rel:
        return 'article'
    if '/skills/' in rel or '/tools/' in rel:
        return 'article'
    if '/archive/' in rel or '/pending_review/' in rel:
        return 'source_summary'
    return 'article'


def find_raw_source(wiki_path: Path) -> dict:
    """Try to find the raw/ source that compiled into this wiki article.
    Returns dict with source info or empty dict."""
    wiki_name = wiki_path.stem  # e.g. 'claude-agentic-loop'

    # Strategy 1: Check compile.log for this wiki path
    compile_log = WIKILOOP_ROOT / 'logs' / 'compile.log'
    wiki_rel = str(wiki_path.relative_to(WIKILOOP_ROOT))
    if compile_log.exists():
        try:
            log_text = compile_log.read_text(encoding='utf-8')
            # Log format: "compiled | raw=X | wiki=Y | action=Z"
            for line in reversed(log_text.splitlines()):
                if f'wiki={wiki_rel}' in line:
                    match = re.search(r'raw=([^\s|]+)', line)
                    if match:
                        raw_name = match.group(1)
                        raw_path = RAW_DIR / raw_name
                        if raw_path.exists():
                            try:
                                fm = frontmatter.load(raw_path)
                                return dict(fm.metadata)
                            except:
                                pass
                    break
        except:
            pass

    # Strategy 2: Scan raw/ for compiled docs that mention this wiki file
    for raw_file in RAW_DIR.glob('*.md'):
        try:
            fm = frontmatter.load(raw_file)
            if not fm.get('compiled'):
                continue
            # Check if raw file name roughly matches wiki article topic
            raw_stem = raw_file.stem.lower()
            wiki_stem = wiki_name.lower()
            # Simple heuristic: share significant words
            raw_words = set(raw_stem.replace('-', ' ').split())
            wiki_words = set(wiki_stem.replace('-', ' ').split())
            common = raw_words & wiki_words
            if len(common) >= 2 or (len(wiki_words) <= 2 and common):
                return dict(fm.metadata)
        except:
            continue

    return {}


def determine_confidence(raw_meta: dict) -> str:
    """Determine confidence level from raw source metadata."""
    source = raw_meta.get('source', '')
    signal = raw_meta.get('signal_score', 0)

    # llms.txt / official docs origin
    if source and source.startswith('http') and any(d in source for d in [
        'anthropic.com', 'docs.confluent', 'apache.org', 'openai.com',
        'docs.aws', 'developer.mozilla'
    ]):
        return 'high'

    # BookmarkBrain with signal score
    if source == 'bookmarkbrain':
        if isinstance(signal, (int, float)) and signal >= 7:
            return 'medium'
        elif isinstance(signal, (int, float)) and signal > 0:
            return 'low'
        return 'low'  # BB with no signal

    # Manual / field note
    if raw_meta.get('file_type') in ('manual', 'field-note'):
        return 'medium'

    # Official docs without specific domain check
    if source and source.startswith('http'):
        return 'high'

    # Default
    return 'medium'


def add_frontmatter(file_path: Path, explored: bool, confidence: str, wiki_role: str) -> str:
    """Add YAML frontmatter to a markdown file that doesn't have any."""
    text = file_path.read_text(encoding='utf-8')

    if text.startswith('---'):
        # Already has frontmatter — update it
        fm = frontmatter.load(file_path)
        changed = False
        if 'explored' not in fm.metadata:
            fm['explored'] = explored
            changed = True
        if 'confidence' not in fm.metadata:
            fm['confidence'] = confidence
            changed = True
        if 'wiki_role' not in fm.metadata:
            fm['wiki_role'] = wiki_role
            changed = True
        if changed:
            file_path.write_text(frontmatter.dumps(fm), encoding='utf-8')
        return 'updated' if changed else 'skipped'
    else:
        # No frontmatter — add it
        new_fm = f"""---
explored: {str(explored).lower()}
confidence: {confidence}
wiki_role: {wiki_role}
---

"""
        file_path.write_text(new_fm + text, encoding='utf-8')
        return 'added'


def main():
    dry_run = '--dry-run' in sys.argv

    wiki_files = sorted(WIKI_DIR.rglob('*.md'))
    print(f"Found {len(wiki_files)} wiki articles")
    if dry_run:
        print("DRY RUN — no files will be modified\n")

    stats = {'added': 0, 'updated': 0, 'skipped': 0}
    confidence_counts = {'high': 0, 'medium': 0, 'low': 0, 'uncertain': 0}
    role_counts = {}

    for wiki_file in wiki_files:
        wiki_role = determine_wiki_role(wiki_file)
        raw_meta = find_raw_source(wiki_file)
        confidence = determine_confidence(raw_meta)

        role_counts[wiki_role] = role_counts.get(wiki_role, 0) + 1
        confidence_counts[confidence] = confidence_counts.get(confidence, 0) + 1

        if dry_run:
            source_info = raw_meta.get('source', 'no source found')[:50]
            print(f"  {wiki_file.relative_to(WIKILOOP_ROOT)}")
            print(f"    role={wiki_role} confidence={confidence} source={source_info}")
        else:
            action = add_frontmatter(wiki_file, explored=False, confidence=confidence, wiki_role=wiki_role)
            stats[action] = stats.get(action, 0) + 1
            if action != 'skipped':
                print(f"  {action}: {wiki_file.relative_to(WIKILOOP_ROOT)} (confidence={confidence}, role={wiki_role})")

    print(f"\n{'DRY RUN ' if dry_run else ''}Summary:")
    print(f"  Total wiki files: {len(wiki_files)}")
    if not dry_run:
        print(f"  Added frontmatter: {stats['added']}")
        print(f"  Updated existing:  {stats['updated']}")
        print(f"  Already complete:  {stats['skipped']}")

    print(f"\n  Confidence breakdown:")
    for level in ['high', 'medium', 'low', 'uncertain']:
        count = confidence_counts.get(level, 0)
        if count > 0:
            print(f"    {level}: {count}")

    print(f"\n  Role breakdown:")
    for role, count in sorted(role_counts.items()):
        print(f"    {role}: {count}")


if __name__ == "__main__":
    main()
