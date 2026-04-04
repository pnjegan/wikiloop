"""
One-time index repair script.
Rebuilds index.md from actual wiki articles on disk.
Removes broken references, deduplicates edges, cleans noise gaps.
"""

import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from index import update_index
from compile import CompileResult

WIKILOOP_ROOT = Path(__file__).resolve().parent.parent
WIKI_DIR = WIKILOOP_ROOT / 'wiki'
INDEX_PATH = WIKILOOP_ROOT / 'index.md'

# Concepts clearly unrelated to CCAF — remove from gaps
NOISE_CONCEPTS = [
    'teenage', 'parental', 'social-skill', 'browsesafe',
    'html-payload', 'web-agent', 'distress', 'frustration',
    'brain-development', 'child', 'literacy', 'school',
    'nutrition', 'cooking', 'recipe', 'sport', 'emotion',
    'ai-news-aggregation', 'community-curation', 'information-synthesis',
    'technical-community-monitoring', 'social-media-intelligence',
    'ai-discourse-analysis', 'cognitive-offloading', 'reality-calibration',
    'validation-feedback-loops', 'emotional-regulatory-feedback',
    'distress-tolerance', 'optimal-frustration', 'social-skill-atrophy',
    'teenage-brain-development', 'ai-pattern-matching',
]


def rebuild_index():
    # Step 1: Clear current index
    INDEX_PATH.write_text(
        "# WikiLoop Index\n\n## Backlink Graph\n<!-- Maintained by index.py -->\n\n## Entries\n\n## Edges\n\n## Gaps\n",
        encoding='utf-8',
    )
    print("Cleared index.md")

    # Step 2: Re-index every wiki article
    articles = sorted(WIKI_DIR.rglob('*.md'))
    articles = [a for a in articles if 'archive' not in str(a) and 'pending_review' not in str(a)]

    print(f"Rebuilding index from {len(articles)} wiki articles...")

    for article in articles:
        content = article.read_text(encoding='utf-8')
        rel_path = str(article.relative_to(WIKILOOP_ROOT))

        cr = CompileResult(
            file=rel_path,
            action='create',
            content=content,
            index_delta={
                'summary': '',
                'concepts': [],
                'edges': [],
                'gaps': [],
            },
        )
        try:
            update_index(article, cr)
            print(f"  Indexed: {rel_path}")
        except Exception as e:
            print(f"  ERROR indexing {rel_path}: {e}")

    # Step 3: Remove noise gaps
    index_content = INDEX_PATH.read_text(encoding='utf-8')
    lines = index_content.split('\n')
    clean_lines = []
    removed = 0
    for line in lines:
        if any(noise in line.lower() for noise in NOISE_CONCEPTS):
            removed += 1
            continue
        clean_lines.append(line)
    INDEX_PATH.write_text('\n'.join(clean_lines), encoding='utf-8')
    print(f"Removed {removed} noise gap/edge lines")

    # Step 4: Deduplicate edges
    content = INDEX_PATH.read_text(encoding='utf-8')
    if '## Edges' in content:
        parts = content.split('## Edges')
        before = parts[0] + '## Edges\n'
        rest = parts[1]
        if '## Gaps' in rest:
            edge_section, gap_section = rest.split('## Gaps', 1)
            gap_section = '## Gaps' + gap_section
        else:
            edge_section = rest
            gap_section = ''

        edges = [e.strip() for e in edge_section.strip().split('\n') if e.strip()]
        seen = set()
        unique_edges = []
        for edge in edges:
            if edge not in seen:
                seen.add(edge)
                unique_edges.append(edge)
        deduped = len(edges) - len(unique_edges)
        print(f"Deduplicated {deduped} edges ({len(edges)} → {len(unique_edges)})")

        INDEX_PATH.write_text(before + '\n'.join(unique_edges) + '\n\n' + gap_section, encoding='utf-8')

    # Step 5: Deduplicate gaps
    content = INDEX_PATH.read_text(encoding='utf-8')
    if '## Gaps' in content:
        parts = content.split('## Gaps')
        before = parts[0] + '## Gaps\n'
        gap_lines = [g.strip() for g in parts[1].strip().split('\n') if g.strip()]
        seen = set()
        unique_gaps = []
        for gap in gap_lines:
            if gap not in seen:
                seen.add(gap)
                unique_gaps.append(gap)
        deduped = len(gap_lines) - len(unique_gaps)
        print(f"Deduplicated {deduped} gaps ({len(gap_lines)} → {len(unique_gaps)})")
        INDEX_PATH.write_text(before + '\n'.join(unique_gaps) + '\n', encoding='utf-8')

    # Step 6: Verify
    index = INDEX_PATH.read_text(encoding='utf-8')
    refs = re.findall(r'\[wiki/[^\]]+\.md\]', index)
    wiki_files = {str(p.relative_to(WIKILOOP_ROOT)) for p in WIKI_DIR.rglob('*.md')}
    broken = []
    for ref in refs:
        path = ref[1:-1]  # strip brackets
        if path not in wiki_files:
            broken.append(path)
    print(f"\nBroken refs after rebuild: {len(broken)}")
    if broken:
        for b in broken:
            print(f"  STILL BROKEN: {b}")
    entry_count = len([l for l in index.split('\n') if l.strip().startswith('- [wiki/')])
    print(f"Total entries: {entry_count}")
    print(f"Wiki articles on disk: {len(wiki_files)}")


if __name__ == '__main__':
    rebuild_index()
