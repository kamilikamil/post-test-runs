#!/bin/bash
# One line per job of a 22-job run: start, boot, cloud, region, maker and processor. Arg: a log of cloud-pool.yml.
set -euo pipefail
awk -F'\t' '
  { split($1, j, /[()]/); n = j[2] + 0; line = $2; sub(/^[^ ]*Z /, "", line) }
  line ~ /^Region: / { region[n] = substr(line, 9) }
  line ~ /^Cloud: /  { cloud[n] = substr(line, 8) }
  line ~ /^job [0-9]+ start/ { split(line, a, " "); start[n] = a[4]; boot[n] = a[7] }
  line ~ /^vendor / { v[n] = line; sub(/^vendor /, "", v[n]) }
  END { for (i = 1; i <= 22; i++) printf "%-3d start %s boot %s %-6s %-15s %s\n", i, start[i], boot[i], cloud[i], region[i], v[i] }
' "${1:?usage: pool-summary.sh LOG}"
