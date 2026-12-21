#!/bin/bash
# Counts from the logs: jobs per cloud, and when the 22 jobs of each pool run started.
set -euo pipefail
cd "$(dirname "$0")/logs"
echo "== jobs per cloud"
cat run-*.log | awk -F'\t' '$2 ~ /Z Cloud: / { sub(/.*Cloud: /, "", $2); n[$2]++; all++ } END { for (c in n) print c, n[c]; print "all", all }' | sort
echo "== started, per run of 22 jobs"
for id in run-03 run-04; do
  echo "$id"
  awk -F'\t' -v id=$id '$1 == id { print substr($4, 12, 8) }' jobs.tsv | sort | uniq -c
done
