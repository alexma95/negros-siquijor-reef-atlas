#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 atlas.py export
git add reefs.json
if ! git diff --cached --quiet; then
  git commit -m "Update reviewed reef records"
  git push origin main
else
  echo "No changes to publish"
fi
