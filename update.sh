#!/usr/bin/env bash
set -e

status=0
python update.py || status=$?

git add data/crc32c.txt
git diff --cached --quiet || git commit -m "🗃️ Add TXT data snapshot"

git push

exit "$status"
