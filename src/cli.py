"""
WikiLoop — cli.py
═══════════════════════════════════════════════════════════════════════════════
PURPOSE:
    Shared tool layer for ALL LLM operations.
    Every module that needs to search, fetch, or query the wiki calls cli.py.
    No module reads wiki files directly.

WHY THIS EXISTS:
    In v0.3 cli.py was Q&A-only. Karpathy's diagram shows Extra Tools
    sitting between raw/ and the ENTIRE LLM Engine — not just Q&A.
    compile uses search before writing. heal uses it for cross-reference.
    score uses it for gap testing. All four LLM operations share one layer.

    This means: when we upgrade search from grep to vector,
    EVERY operation benefits instantly. One change, everywhere.

    "Files are the database. The agent is the query engine." — practitioner thread

WHAT CALLS THIS:
    compile.py, index.py, score.py, heal.py,
    output.py, question.py, curate.py

WHAT THIS CALLS:
    File system (read only for wiki/ and raw/)
    llm.py (never directly — cli.py does not call LLM)

BUILD NOTES FOR CLAUDE CODE:
    v0 implementation: grep-based search (no vector DB, no embeddings)
    v1 upgrade: swap search() backend to vector — interface stays identical
    - search(): grep wiki/ for query terms, rank by term frequency
    - search_raw(): grep raw/ — used by heal.py only
    - get_related(): parse concept graph edges from index.md
    - All functions read-only — cli.py never writes anything
    - Log searches to logs/cli.log for debugging retrieval quality
═══════════════════════════════════════════════════════════════════════════════
"""

import os
import re
import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from dataclasses import dataclass
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / '.env')

from rank_bm25 import BM25Okapi

WIKILOOP_ROOT = Path(__file__).resolve().parent.parent
WIKI_DIR = WIKILOOP_ROOT / 'wiki'
RAW_DIR = WIKILOOP_ROOT / 'raw'
INDEX_PATH = WIKILOOP_ROOT / 'index.md'
REGISTRY_PATH = WIKILOOP_ROOT / 'registry.md'
_LOG_DIR = WIKILOOP_ROOT / 'logs'
_LOG_DIR.mkdir(exist_ok=True)

_logger = logging.getLogger('wikiloop.cli')
_logger.setLevel(logging.DEBUG)
if not _logger.handlers:
    _fh = RotatingFileHandler(_LOG_DIR / 'cli.log', maxBytes=1_000_000, backupCount=3)
    _fh.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
    _logger.addHandler(_fh)


@dataclass
class SearchResult:
    path: str
    snippet: str
    score: float


# ── BM25 search engine ──────────────────────────────────────────────────────

_STOPWORDS = frozenset({
    'the', 'a', 'an', 'is', 'are', 'was', 'were', 'in', 'of', 'and', 'or',
    'to', 'for', 'how', 'what', 'why', 'do', 'does', 'it', 'its', 'this',
    'that', 'with', 'from', 'by', 'on', 'at', 'be', 'has', 'have', 'had',
    'not', 'but', 'can', 'will', 'would', 'should', 'could',
})


def _tokenize(text: str) -> list[str]:
    """Tokenize text: lowercase, split on non-alphanumeric, remove stopwords."""
    tokens = re.split(r'[^a-z0-9]+', text.lower())
    return [t for t in tokens if t and t not in _STOPWORDS]


def _extract_snippet(text: str, terms: list[str]) -> str:
    """Extract first paragraph containing a query term, or first 300 chars."""
    for para in text.split('\n\n'):
        if any(t in para.lower() for t in terms):
            return para.strip()[:300]
    return text[:300].strip()


def _bm25_search(directory: Path, query: str, top_k: int) -> list[SearchResult]:
    """BM25 + structural boost search. Read-only."""
    query_tokens = _tokenize(query)
    if not query_tokens:
        return []

    # Build corpus
    files: list[Path] = sorted(directory.rglob('*.md'))
    if not files:
        return []

    corpus: list[list[str]] = []
    file_texts: list[str] = []
    file_fnames: list[str] = []
    file_titles: list[str] = []

    for md_file in files:
        text = md_file.read_text(encoding='utf-8')
        file_texts.append(text)

        # Filename tokens (e.g. "model-context-protocol" → ["model","context","protocol"])
        fname = md_file.stem.replace('-', ' ').replace('_', ' ').lower()
        file_fnames.append(fname)

        # H1 title tokens
        first_line = text.split('\n', 1)[0].lstrip('# ').strip().lower()
        file_titles.append(first_line)

        # Full document tokens for BM25
        corpus.append(_tokenize(text))

    # Build BM25 index
    bm25 = BM25Okapi(corpus)
    bm25_scores = bm25.get_scores(query_tokens)

    # Score with structural boost
    results = []
    for i, md_file in enumerate(files):
        bm25_score = float(bm25_scores[i])
        if bm25_score <= 0:
            continue

        # Structural boost
        boost = 0.0
        fname_tokens = set(_tokenize(file_fnames[i]))
        title_tokens = set(_tokenize(file_titles[i]))
        qt_set = set(query_tokens)

        fname_overlap = len(qt_set & fname_tokens) / len(qt_set) if qt_set else 0
        title_overlap = len(qt_set & title_tokens) / len(qt_set) if qt_set else 0

        if fname_overlap >= 1.0:
            boost += 50
        elif fname_overlap >= 0.5:
            boost += 25

        if title_overlap >= 1.0:
            boost += 40
        elif title_overlap >= 0.5:
            boost += 20

        final_score = bm25_score + boost
        snippet = _extract_snippet(file_texts[i], query_tokens)
        rel_path = str(md_file.relative_to(WIKILOOP_ROOT))
        results.append(SearchResult(path=rel_path, snippet=snippet, score=final_score))

    results.sort(key=lambda r: r.score, reverse=True)
    _logger.info('bm25_search | dir=%s | query=%s | results=%d', directory.name, query[:50], len(results))
    return results[:top_k]


def search(query: str, top_k: int = 5) -> list[SearchResult]:
    """Search wiki/ articles. BM25 + structural boost. Interface never changes."""
    return _bm25_search(WIKI_DIR, query, top_k)


def search_raw(query: str, top_k: int = 3) -> list[SearchResult]:
    """Search raw/ source docs. Used by heal.py exclusively."""
    return _bm25_search(RAW_DIR, query, top_k)


def fetch_article(path: str) -> str:
    """Read a single wiki article by path. Read-only."""
    full = WIKILOOP_ROOT / path
    if not full.exists():
        raise FileNotFoundError(f"Article not found: {path}")
    return full.read_text(encoding='utf-8')


def _parse_index() -> dict:
    """Parse index.md (+ registry.md if entries were split) into structured data."""
    if not INDEX_PATH.exists():
        return {'entries': [], 'edges': [], 'gaps': []}

    text = INDEX_PATH.read_text(encoding='utf-8')
    # Also read registry.md if entries were split out
    if REGISTRY_PATH.exists():
        text += '\n' + REGISTRY_PATH.read_text(encoding='utf-8')
    entries = []
    edges = []
    gaps = []

    for line in text.split('\n'):
        line = line.strip()
        # Entry: - [wiki/path](wiki/path) — summary | concepts: a, b | confidence: 0.9
        m = re.match(r'^- \[(.+?)\]\(.+?\) — (.+?)$', line)
        if m:
            path = m.group(1)
            rest = m.group(2)
            concepts = []
            confidence = 0.0
            cm = re.search(r'concepts:\s*(.+?)(?:\s*\||$)', rest)
            if cm:
                concepts = [c.strip() for c in cm.group(1).split(',')]
            cfm = re.search(r'confidence:\s*([\d.]+)', rest)
            if cfm:
                confidence = float(cfm.group(1))
            summary = rest.split('|')[0].strip()
            entries.append({'file': path, 'summary': summary, 'concepts': concepts, 'confidence': confidence})
            continue

        # Edge: - concept_a → concept_b [TYPE]
        em = re.match(r'^- (.+?) → (.+?) \[(.+?)\]$', line)
        if em:
            edges.append({'from': em.group(1), 'to': em.group(2), 'type': em.group(3)})
            continue

        # Gap: - gap_name
        if line.startswith('- ') and '→' not in line and '[' not in line:
            # Only in Gaps section
            gap_text = line[2:].strip()
            if gap_text and not gap_text.startswith('['):
                gaps.append(gap_text)

    return {'entries': entries, 'edges': edges, 'gaps': gaps}


def list_concepts(prefix: str = '') -> list[str]:
    """List all concepts in the backlink graph from index.md. Read-only."""
    idx = _parse_index()
    concepts = set()
    for entry in idx['entries']:
        for c in entry.get('concepts', []):
            concepts.add(c)
    # Also collect from edges
    for edge in idx['edges']:
        concepts.add(edge['from'])
        concepts.add(edge['to'])

    if prefix:
        concepts = {c for c in concepts if c.startswith(prefix)}
    return sorted(concepts)


def get_related(concept: str, depth: int = 1) -> list[str]:
    """Graph traversal. Returns articles N hops from concept via edges. Read-only."""
    idx = _parse_index()

    # Build adjacency from edges
    adj: dict[str, set[str]] = {}
    for edge in idx['edges']:
        adj.setdefault(edge['from'], set()).add(edge['to'])
        adj.setdefault(edge['to'], set()).add(edge['from'])

    # BFS to depth N
    visited = set()
    frontier = {concept}
    for _ in range(depth):
        next_frontier = set()
        for c in frontier:
            visited.add(c)
            for neighbor in adj.get(c, set()):
                if neighbor not in visited:
                    next_frontier.add(neighbor)
        frontier = next_frontier
    visited.update(frontier)
    visited.discard(concept)

    # Map concepts back to article paths
    concept_to_file = {}
    for entry in idx['entries']:
        for c in entry.get('concepts', []):
            concept_to_file[c] = entry['file']

    articles = set()
    for c in visited:
        if c in concept_to_file:
            articles.add(concept_to_file[c])

    return sorted(articles)


def get_edges(article_path: str) -> list[dict]:
    """All backlink edges for one article from index.md. Read-only."""
    idx = _parse_index()

    # Find concepts for this article
    article_concepts = set()
    for entry in idx['entries']:
        if entry['file'] == article_path:
            article_concepts.update(entry.get('concepts', []))

    # Find edges involving those concepts
    matching = []
    for edge in idx['edges']:
        if edge['from'] in article_concepts or edge['to'] in article_concepts:
            matching.append(edge)

    return matching


def get_gaps() -> list[str]:
    """Current known gaps from index.md Gaps section. Read-only."""
    idx = _parse_index()
    # Deduplicate
    return sorted(set(idx['gaps']))


def get_uncompiled() -> list[Path]:
    """Raw docs not yet compiled. Used by loop.py. Read-only."""
    uncompiled = []
    for f in sorted(RAW_DIR.glob('*.md')):
        text = f.read_text(encoding='utf-8')
        if text.startswith('---'):
            parts = text.split('---', 2)
            if len(parts) >= 3 and 'compiled: false' in parts[1]:
                uncompiled.append(f)
    return uncompiled


def get_score() -> dict:
    """Latest WikiScore from score.json. Read-only."""
    score_path = WIKILOOP_ROOT / 'score.json'
    if not score_path.exists():
        return {}
    return json.loads(score_path.read_text(encoding='utf-8'))


# ── CLI interface ────────────────────────────────────────────────────────────

import sys
import textwrap


def _print_search_results(query: str, results: list[SearchResult]) -> None:
    """Format and print search results clearly."""
    if not results:
        print(f"No results found for: \"{query}\"")
        print(f"  Wiki has {len(list(WIKI_DIR.rglob('*.md')))} articles — try different keywords.")
        return

    print(f"\n{len(results)} result(s) for \"{query}\":\n")
    for i, r in enumerate(results, 1):
        print(f"  {i}. {r.path} (score: {r.score:.0f})")
        # Clean and wrap snippet
        snippet = r.snippet.replace('\n', ' ').strip()
        if len(snippet) > 200:
            snippet = snippet[:200] + '...'
        for line in textwrap.wrap(snippet, width=76, initial_indent='     ', subsequent_indent='     '):
            print(line)
        print()


def _cmd_search(args: list[str]) -> None:
    """Handle: cli.py search <query>"""
    if not args:
        print("Usage: python src/cli.py search <query>")
        return
    query = ' '.join(args)
    results = search(query)
    _print_search_results(query, results)


def _cmd_read(args: list[str]) -> None:
    """Handle: cli.py read <path>"""
    if not args:
        print("Usage: python src/cli.py read <wiki/path/article.md>")
        return
    path = args[0]
    try:
        content = fetch_article(path)
        print(content)
    except FileNotFoundError as e:
        print(f"Error: {e}")


def extract_domain_id(url: str) -> str:
    """Extract meaningful domain ID from URL. docs.snowflake.com -> snowflake."""
    from urllib.parse import urlparse
    hostname = urlparse(url).hostname or ''
    parts = hostname.split('.')
    skip = {'docs', 'developer', 'developers', 'dev', 'api', 'platform',
            'learn', 'help', 'support', 'www', 'cloud',
            'com', 'org', 'io', 'net', 'ai', 'dev'}
    meaningful = [p for p in parts if p not in skip and len(p) > 2]
    if meaningful:
        return meaningful[0].lower().replace('-', '_')
    if len(parts) >= 2:
        return parts[-2].lower().replace('-', '_')
    return parts[0].lower()


def _strip_frontmatter(text: str) -> str:
    """Remove YAML frontmatter from article content."""
    text = text.strip()
    if text.startswith('---'):
        end = text.find('---', 3)
        if end != -1:
            return text[end + 3:].strip()
    return text


def _save_rating(query: str, rating: int, article_path: str) -> None:
    """Save user rating of an answer to ratings.json. Keeps last 100."""
    ratings_file = WIKILOOP_ROOT / 'ratings.json'
    try:
        if ratings_file.exists():
            data = json.loads(ratings_file.read_text(encoding='utf-8'))
        else:
            data = {"ratings": []}

        data["ratings"].append({
            "query": query,
            "rating": rating,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "top_article": article_path,
        })

        # Keep last 100 ratings only
        data["ratings"] = data["ratings"][-100:]
        ratings_file.write_text(json.dumps(data, indent=2), encoding='utf-8')
    except Exception as e:
        _logger.warning('rating save failed: %s', e)


def _cmd_ask(args: list[str]) -> None:
    """Handle: cli.py ask <question> — search + show best answer + rate.
    Supports --stdin flag to read question from stdin (for safe subprocess calls)."""
    if '--stdin' in args:
        import sys as _sys
        query = _sys.stdin.read().strip()
        if not query:
            print("No question received on stdin")
            return
    elif not args:
        print("Usage: python src/cli.py ask <question>")
        return
    else:
        query = ' '.join(args)
    results = search(query, top_k=3)
    if not results:
        print(f"No articles found for: \"{query}\"")
        return

    # Show the top result's full content
    best = results[0]
    print(f"Best match: {best.path} (score: {best.score:.0f})\n")
    try:
        content = fetch_article(best.path)
        print(_strip_frontmatter(content))
    except FileNotFoundError:
        print(f"Error: could not read {best.path}")

    if len(results) > 1:
        print(f"\n--- Related articles ---")
        for r in results[1:]:
            print(f"  - {r.path}")

    # Prompt for rating
    print("\n" + "-" * 50)
    try:
        rating_str = input("Rate this answer (1-5) or Enter to skip: ").strip()
        if rating_str and rating_str.isdigit():
            rating = int(rating_str)
            if 1 <= rating <= 5:
                _save_rating(query, rating, best.path)
                print(f"  Saved. Helps WikiScore track answer quality.")
            else:
                print("  Rating must be 1-5. Skipped.")
    except (EOFError, KeyboardInterrupt):
        pass  # non-interactive mode — skip silently


def _cmd_score(args: list[str]) -> None:
    """Handle: cli.py score — always recomputes fresh"""
    import subprocess, sys
    result = subprocess.run(
        [sys.executable, str(WIKILOOP_ROOT / 'src' / 'score.py')],
        cwd=str(WIKILOOP_ROOT),
        capture_output=True, text=True
    )
    s = get_score()
    if not s:
        print("No score.json found. Run: python src/score.py")
        return
    print(f"WikiScore: {s.get('total', 0):.4f}")
    print(f"  Signal Coverage:  {s.get('coverage', 0):.4f}  (x0.35)")
    print(f"  Consistency:      {s.get('consistency', 0):.4f}  (diagnostic)")
    print(f"  Trust Rate:       {s.get('trust_rate', 0):.4f}  (x0.35)")
    print(f"  Answer Quality:   {s.get('answer_quality', s.get('gap', 0)):.4f}  (x0.30)")


def _cmd_config(args: list[str]) -> None:
    """Handle: cli.py config --provider <name> | --show"""
    config_path = WIKILOOP_ROOT / 'wiki.config.json'
    with open(config_path) as f:
        cfg = json.load(f)

    llm_cfg = cfg.get('llm', {})

    if not args or '--show' in args:
        provider = llm_cfg.get('provider', 'unknown')
        model = llm_cfg.get('model', 'unknown')
        fb = llm_cfg.get('fallback_provider', 'none')
        fb_model = llm_cfg.get('fallback_model', '')
        print(f"LLM Provider:   {provider}")
        print(f"Model:          {model}")
        print(f"Fallback:       {fb} ({fb_model})" if fb else "Fallback:       none")

        # Check key availability
        providers_cfg = llm_cfg.get('providers', {})
        print(f"\nAvailable providers:")
        for name, pcfg in providers_cfg.items():
            key_env = pcfg.get('api_key_env', '')
            if key_env:
                has_key = bool(os.getenv(key_env, ''))
                status = 'ready' if has_key else f'missing {key_env}'
            elif name == 'bedrock':
                try:
                    import boto3
                    boto3.client('sts').get_caller_identity()
                    status = 'ready (AWS credentials found)'
                except Exception:
                    status = 'missing AWS credentials'
            elif name == 'vertexai':
                proj = os.getenv(pcfg.get('project_env', ''), '')
                status = 'ready' if proj else f"missing {pcfg.get('project_env', 'GCP_PROJECT_ID')}"
            else:
                status = 'unknown'
            marker = '*' if name == provider else ' '
            print(f"  {marker} {name:12s}  {pcfg.get('default_model', ''):40s}  [{status}]")
        return

    if '--provider' in args:
        idx = args.index('--provider')
        if idx + 1 >= len(args):
            print("Usage: cli.py config --provider <name>")
            return
        new_provider = args[idx + 1]
        providers_cfg = llm_cfg.get('providers', {})
        if new_provider not in providers_cfg:
            print(f"Unknown provider: {new_provider}")
            print(f"Available: {', '.join(providers_cfg.keys())}")
            return

        pcfg = providers_cfg[new_provider]
        new_model = pcfg.get('default_model', '')

        # Update config
        cfg['llm']['provider'] = new_provider
        cfg['llm']['model'] = new_model
        cfg['llm']['api_key_env'] = pcfg.get('api_key_env', '')
        cfg['llm']['base_url'] = pcfg.get('base_url', '')
        with open(config_path, 'w') as f:
            json.dump(cfg, f, indent=2)

        print(f"Switched to {new_provider} ({new_model})")

        # Test the provider
        print("Testing connection...")
        try:
            # Force reload
            import importlib
            import llm as llm_mod
            llm_mod._primary = None  # reset cached provider
            importlib.reload(llm_mod)
            result = llm_mod.complete("say the word ok", max_tokens=10)
            print(f"Test passed: {result.strip()}")
        except Exception as e:
            print(f"Test FAILED: {e}")
            print("Config saved but provider may not work. Check your API key.")


def _cmd_domain(args: list[str]) -> None:
    """Handle: cli.py domain list|add|remove|enable|disable"""
    config_path = WIKILOOP_ROOT / 'wiki.config.json'
    with open(config_path) as f:
        cfg = json.load(f)
    domains = cfg.get('domains', [])

    if not args or args[0] == 'list':
        print("Domains in wiki.config.json:\n")
        for d in domains:
            enabled = 'Y' if d.get('enabled', True) else 'N'
            marker = 'on' if enabled == 'Y' else 'off'
            print(f"  [{marker:3s}] {d['id']:15s} {d.get('source_type','?'):10s} "
                  f"{d.get('source_url','(manual)'):50s} weight:{d.get('weight',1.0)}")
        if not domains:
            print("  (no domains configured)")
            print("\n  Add one: python src/cli.py domain add --url https://docs.example.com/llms.txt")
        return

    action = args[0]

    if action == 'add':
        url = None
        for i, a in enumerate(args):
            if a == '--url' and i + 1 < len(args):
                url = args[i + 1]

        if url:
            # Auto-detect from URL
            from urllib.parse import urlparse
            parsed = urlparse(url)
            domain_id = extract_domain_id(url)
            if 'llms.txt' in url:
                source_type = 'llms_txt'
            elif 'sitemap' in url:
                source_type = 'sitemap'
            else:
                source_type = 'manual'

            # Check URL
            print(f"Checking {url}...")
            try:
                import requests
                resp = requests.get(url, timeout=15)
                resp.raise_for_status()
                import re as _re
                url_count = len(_re.findall(r'https?://[^\s)<]+', resp.text))
                print(f"Found {url_count} URLs at {parsed.netloc}")
            except Exception as e:
                print(f"Warning: could not fetch {url} — {e}")
                url_count = 0

            new_domain = {
                'id': domain_id,
                'name': parsed.netloc,
                'enabled': True,
                'source_type': source_type,
                'source_url': url,
                'url_filters': [],
                'weight': 2.0,
                'description': f'Docs from {parsed.netloc}',
            }
            cfg['domains'].append(new_domain)
            with open(config_path, 'w') as f:
                json.dump(cfg, f, indent=2)
            print(f"\nDomain added: {domain_id}")
            print(f"Run: python src/crawl_sources.py {domain_id} --dry-run")
        else:
            print("Usage: python src/cli.py domain add --url https://docs.example.com/llms.txt")
        return

    if action == 'remove' and len(args) > 1:
        target = args[1]
        cfg['domains'] = [d for d in domains if d['id'] != target]
        with open(config_path, 'w') as f:
            json.dump(cfg, f, indent=2)
        print(f"Removed domain: {target}")
        return

    if action in ('enable', 'disable') and len(args) > 1:
        target = args[1]
        for d in cfg['domains']:
            if d['id'] == target:
                d['enabled'] = (action == 'enable')
                with open(config_path, 'w') as f:
                    json.dump(cfg, f, indent=2)
                print(f"Domain {target}: {action}d")
                return
        print(f"Domain not found: {target}")
        return

    print("Usage: cli.py domain list|add|remove|enable|disable")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python src/cli.py <command> [args]")
        print("Commands:")
        print("  search <query>    Search wiki articles")
        print("  ask <question>    Search + show best article content")
        print("  read <path>       Read a specific wiki article")
        print("  score             Show current WikiScore")
        print("  config --show     Show LLM provider configuration")
        print("  config --provider <name>  Switch LLM provider")
        print("  domain list       Show configured domains")
        print("  domain add --url <URL>  Add a documentation domain")
        sys.exit(0)

    cmd = sys.argv[1].lower()
    cmd_args = sys.argv[2:]

    if cmd == 'search':
        _cmd_search(cmd_args)
    elif cmd == 'ask':
        _cmd_ask(cmd_args)
    elif cmd == 'read':
        _cmd_read(cmd_args)
    elif cmd == 'score':
        _cmd_score(cmd_args)
    elif cmd == 'config':
        _cmd_config(cmd_args)
    elif cmd == 'domain':
        _cmd_domain(cmd_args)
    else:
        print(f"Unknown command: {cmd}")
        print("Available: search, ask, read, score, config, domain")
