"""
WikiLoop — init.py
First-time setup wizard. Creates wiki.config.json, directories,
and optionally crawls your first domain.

Usage: python src/init.py
"""

import os
import sys
import json
from pathlib import Path
from urllib.parse import urlparse

WIKILOOP_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = WIKILOOP_ROOT / 'wiki.config.json'


def prompt(msg: str, default: str = '') -> str:
    suffix = f' [{default}]' if default else ''
    val = input(f'{msg}{suffix}: ').strip()
    return val or default


def main():
    print("=" * 50)
    print("  WikiLoop — Setup Wizard")
    print("  A self-improving knowledge base")
    print("=" * 50)
    print()

    # Step 1 — Name
    print("Step 1/4 — Name your wiki")
    wiki_name = prompt("What is this wiki for?", "My Knowledge Base")
    print()

    # Step 2 — First domain
    print("Step 2/4 — Add your first documentation domain")
    print("Enter a docs URL (llms.txt or sitemap.xml):")
    print("  e.g. https://docs.databricks.com/llms.txt")
    print("  e.g. https://docs.snowflake.com/en/sitemap.xml")
    print("  Or press Enter to skip and add docs manually later.")
    doc_url = prompt("URL", "")

    domain = None
    if doc_url:
        parsed = urlparse(doc_url)
        domain_id = parsed.netloc.replace('www.', '').replace('docs.', '').split('.')[0]

        if 'llms.txt' in doc_url:
            source_type = 'llms_txt'
        elif 'sitemap' in doc_url:
            source_type = 'sitemap'
        else:
            source_type = 'manual'

        print(f"\n  Checking {doc_url}...")
        url_count = 0
        try:
            import requests
            resp = requests.get(doc_url, timeout=15)
            resp.raise_for_status()
            import re
            url_count = len(re.findall(r'https?://[^\s)<]+', resp.text))
            print(f"  Found {url_count} URLs at {parsed.netloc}")
        except Exception as e:
            print(f"  Warning: could not fetch — {e}")

        domain = {
            'id': domain_id,
            'name': parsed.netloc,
            'enabled': True,
            'source_type': source_type,
            'source_url': doc_url,
            'url_filters': [],
            'weight': 3.0,
            'description': f'Docs from {parsed.netloc}',
        }
    print()

    # Step 3 — LLM provider
    print("Step 3/4 — Choose your LLM provider")
    providers = [
        ('1', 'groq',       'Groq (free)',     'GROQ_API_KEY'),
        ('2', 'openrouter',  'OpenRouter',      'OPENROUTER_API_KEY'),
        ('3', 'openai',      'OpenAI',          'OPENAI_API_KEY'),
        ('4', 'bedrock',     'AWS Bedrock',     None),
    ]
    for num, pid, name, key_env in providers:
        status = ''
        if key_env:
            status = ' (key detected)' if os.getenv(key_env) else ''
        print(f"  {num}. {name}{status}")

    choice = prompt("Choice", "1")
    idx = int(choice) - 1 if choice.isdigit() and 1 <= int(choice) <= 4 else 0
    provider = providers[idx][1]
    print(f"  Selected: {providers[idx][2]}")
    print()

    # Step 4 — Write config
    print("Step 4/4 — Creating configuration...")

    # Create directories
    for d in ['raw', 'wiki', 'logs']:
        (WIKILOOP_ROOT / d).mkdir(exist_ok=True)

    # Build config
    config = {
        'wiki_name': wiki_name,
        'wiki_description': f'{wiki_name} — compiled by WikiLoop',
        'domains': [domain] if domain else [],
        'llm': {
            'provider': provider,
            'model': '',  # will use provider default
            'providers': {
                'openrouter': {'base_url': 'https://openrouter.ai/api/v1', 'default_model': 'anthropic/claude-sonnet-4-5', 'api_key_env': 'OPENROUTER_API_KEY'},
                'groq': {'base_url': 'https://api.groq.com/openai/v1', 'default_model': 'llama-3.3-70b-versatile', 'api_key_env': 'GROQ_API_KEY'},
                'openai': {'base_url': 'https://api.openai.com/v1', 'default_model': 'gpt-4o-mini', 'api_key_env': 'OPENAI_API_KEY'},
                'bedrock': {'default_model': 'anthropic.claude-3-5-sonnet-20241022-v2:0', 'region_env': 'AWS_REGION', 'default_region': 'us-east-1'},
            },
        },
        'scorer': {
            'weights': {'signal_coverage': 0.35, 'trust_rate': 0.35, 'answer_quality': 0.30},
            'source_weights': {'llms_txt': 3.0, 'sitemap': 2.0, 'manual': 2.5, 'bookmark': 1.0, 'default': 1.0},
        },
        'test_queries': [],
        'thresholds': {'token_budget': 50000, 'max_iterations': 20, 'plateau_days': 7},
        'dry_run': False,
    }

    with open(CONFIG_PATH, 'w') as f:
        json.dump(config, f, indent=2)
    print(f"  wiki.config.json created")

    # Optionally crawl
    if domain and url_count > 0:
        crawl = prompt(f"\nCrawl {url_count} URLs now? (y/n)", "y")
        if crawl.lower() == 'y':
            print(f"\nCrawling {domain['name']}...")
            from crawl_sources import crawl_domain
            stats = crawl_domain(domain)
            print(f"  Done: {stats['new']} new docs ingested")

    print(f"\nSetup complete!")
    print(f"\n  Next steps:")
    print(f"    python src/loop.py --once     # compile first batch")
    print(f"    python src/cli.py score       # check WikiScore")
    print(f"    python src/cli.py ask \"your question here\"")
    print(f"\n  WikiScore will improve as more docs compile each night.")


if __name__ == '__main__':
    import sys as _sys
    if '--help' in _sys.argv or '-h' in _sys.argv:
        print("WikiLoop Setup Wizard\n")
        print("Usage: python src/init.py [options]\n")
        print("Options:")
        print("  --help, -h    Show this help\n")
        print("What the wizard does:")
        print("  1. Names your wiki")
        print("  2. Adds your first domain")
        print("  3. Configures your LLM provider")
        print("  4. Optionally crawls your domain docs\n")
        print("After setup:")
        print("  python src/loop.py --once           Compile first batch")
        print("  python src/cli.py score             Check WikiScore")
        print('  python src/cli.py ask "question"    Ask your wiki')
        _sys.exit(0)
    if not _sys.stdin.isatty():
        print("WikiLoop init requires interactive mode.")
        print("Run: python src/init.py --help")
        _sys.exit(1)
    main()
