#!/bin/bash
echo "=== WikiLoop Morning Report ==="
echo "Date: $(date)"
echo ""
echo "=== WikiScore ==="
cat /root/wikiloop/score.json | python3 -c "
import sys, json
d = json.load(sys.stdin)
print(f'WikiScore: {d[\"total\"]:.4f}')
print(f'  Coverage:    {d[\"coverage\"]:.4f}')
print(f'  Consistency: {d[\"consistency\"]:.4f}')
print(f'  Gap:         {d[\"gap\"]:.4f}')
"
echo ""
echo "=== New Articles Compiled Overnight ==="
git -C /root/wikiloop log --oneline --since="8 hours ago" | grep compile
echo ""
echo "=== Articles in Wiki ==="
find /root/wikiloop/wiki -name "*.md" | grep -v archive | wc -l
echo ""
echo "=== Uncompiled Docs Waiting ==="
python3 -c "
from pathlib import Path
raw = list(Path('/root/wikiloop/raw').glob('*.md'))
uncompiled = []
for f in raw:
    text = f.read_text()
    if text.startswith('---'):
        parts = text.split('---', 2)
        if len(parts) >= 3 and 'compiled: false' in parts[1]:
            uncompiled.append(f.name)
print(f'Waiting to compile: {len(uncompiled)}')
for u in uncompiled[:5]:
    print(f'  {u}')
"
echo ""
echo "=== Last Loop Log ==="
tail -20 /root/wikiloop/logs/loop.log
