#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 atlas.py export
python3 freshwater.py
python3 media.py
python3 landscape_export.py
git add reefs.json freshwater.json media.json mountains.json travel.json
if ! git diff --cached --quiet; then
  git commit -m "Update reviewed reef records"
  git push origin main
else
  echo "No changes to publish"
fi
