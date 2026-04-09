#!/bin/bash
echo "=== Knowl Morning Brief — $(date '+%a %b %d') ==="
echo ""

# WikiScore
python3 /root/wikiloop/src/cli.py score 2>/dev/null

echo ""
echo "=== Uncompiled Docs ==="
python3 -c "
import frontmatter
from pathlib import Path
docs = []
for f in Path('/root/wikiloop/raw').glob('*.md'):
    try:
        fm = frontmatter.load(f)
        if not fm.get('compiled', False):
            docs.append((f.name, len((fm.content or '').split())))
    except: pass
docs.sort(key=lambda x: x[1], reverse=True)
print(f'  Total uncompiled: {len(docs)}')
print(f'  Top 3 by size:')
for name, words in docs[:3]:
    print(f'    {words:5}w  {name[:55]}')
" 2>/dev/null

echo ""
echo "=== Review Queue ==="
curl -s "http://localhost:3002/api/bookmarks?unread=true&limit=5" \
  -H "X-API-Key: wikiloop-bridge-2026" 2>/dev/null | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    bookmarks = data.get('bookmarks', [])
    print(f'  Unread bookmarks: {data.get(\"total\", 0)}')
    for b in bookmarks[:3]:
        author = b.get('content', {}).get('author', {})
        name = author.get('displayName', 'unknown') if author else 'unknown'
        text = b.get('content', {}).get('text', '')[:60]
        sig = b.get('signalScore', 0)
        stars = '*' * min(5, max(1, (sig + 1) // 2)) if sig else '?'
        print(f'    [{stars:5s}] @{name}: {text}')
except:
    print('  (BookmarkBrain API not available)')
" 2>/dev/null

echo ""
echo "=== One Thing To Do ==="
python3 -c "
import frontmatter
from pathlib import Path
raw = Path('/root/wikiloop/raw')
candidates = []
for f in raw.glob('*.md'):
    try:
        fm = frontmatter.load(f)
        if not fm.get('compiled', False):
            sig = fm.get('signal_score', 0) or 0
            words = len((fm.content or '').split())
            if words > 50:
                candidates.append((sig, words, f.name))
    except: pass
candidates.sort(reverse=True)
if candidates:
    sig, words, name = candidates[0]
    print(f'  Highest priority: {name[:55]}')
    print(f'  Signal: {sig}/10 | {words} words')
    print(f'  -> python src/loop.py --once')
else:
    print('  All compiled! Run: python src/cli.py ask \"your question\"')
" 2>/dev/null

echo ""
echo "WikiScore path to 0.95:"
echo "  1. Compile official docs  -> Coverage"
echo "  2. Read + mark explored   -> Trust Rate"
echo "  3. Rate your answers 4-5  -> Answer Quality"
