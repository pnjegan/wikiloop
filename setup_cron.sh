#!/bin/bash
# Installs WikiLoop cron jobs from wiki.config.json
# Run once: bash setup_cron.sh
# Reads schedules from wiki.config.json

WIKILOOP_ROOT=/root/wikiloop
PYTHON=python3

# Add cron jobs (remove existing WikiLoop entries first)
(crontab -l 2>/dev/null | grep -v wikiloop;
 echo "0 2 * * * cd $WIKILOOP_ROOT && $PYTHON src/loop.py --once >> logs/loop.log 2>&1  # wikiloop-loop";
 echo "0 3 * * 0 cd $WIKILOOP_ROOT && $PYTHON src/heal.py >> logs/heal.log 2>&1  # wikiloop-heal";
 echo "0 4 * * 0 cd $WIKILOOP_ROOT && $PYTHON src/forget.py >> logs/forget.log 2>&1  # wikiloop-forget"
) | crontab -

echo "WikiLoop cron jobs installed:"
crontab -l | grep wikiloop
