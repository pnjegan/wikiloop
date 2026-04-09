#!/bin/bash
echo "WikiLoop Setup"
echo ""
pip install -r requirements.txt --break-system-packages -q 2>/dev/null || pip install -r requirements.txt -q
cp -n .env.example .env 2>/dev/null
echo "Add your API key to .env, then run:"
echo "  python src/init.py"
