#!/bin/bash
# For each run log, print each step's span from its first to its last log line (log timestamps, ms).
set -eo pipefail
for f in "$@"; do
  awk -F'\t' '
    function secs(ts) { match(ts, /T[0-9][0-9]:[0-9][0-9]:[0-9.]+Z/); split(substr(ts, RSTART+1, RLENGTH-2), a, ":"); return a[1]*3600 + a[2]*60 + a[3] }
    { ts = $3; s = secs(ts); if (!($2 in first)) { first[$2] = s; order[++n] = $2 } last[$2] = s }
    END { for (i = 1; i <= n; i++) printf "  %-30s %6.2f s\n", order[i], last[order[i]] - first[order[i]] }
  ' "$f" | sed "1i\\
$(basename "$f")"
done
