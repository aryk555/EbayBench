#!/usr/bin/env bash
set -euo pipefail
folder="runs/format-repair/$1"
test -d "$folder" || exit 1
git config user.name EbayBench
git config user.email ebaybench@users.noreply.github.com
git add "$folder"
if git diff --cached --quiet; then exit 0; fi
git commit -m "Retain decision-format records for $1, run $GITHUB_RUN_ID"
for attempt in 1 2 3 4 5; do
  if git pull --rebase origin main && git push origin HEAD:main; then exit 0; fi
  sleep "$attempt"
done
exit 1
