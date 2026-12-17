#!/bin/bash
# Builds the project website (site/) into _site/. Used by the website workflow and for local previews.
# Local preview: tools/site.sh --no-pdf && open _site/index.html
set -e
cd "$(dirname "$0")/.."
python3 tools/topics.py site/topics.yml site/topics.md
python3 build.py --src site --out _site --theme classic "$@"
# The project website is wider than a CV page, so tables have room
echo "body { max-width: 66rem; } main table { width: 100%; } td { vertical-align: top; }" >> _site/theme.css
