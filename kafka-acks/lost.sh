#!/bin/bash
# Which messages got an OK from Kafka and are missing from the log afterwards? Reads an events.jsonl from record.py.
set -euo pipefail
log=${1:?usage: lost.sh events.jsonl}
for topic in fast safe; do
  acked=$(jq -r --arg t "$topic" 'select(.src=="prod") | .line | fromjson? | select(.name=="producer_send_success" and .topic==$t) | .value' "$log" | sort)
  errors=$(jq -r --arg t "$topic" 'select(.src=="prod") | .line | fromjson? | select(.name=="producer_send_error" and .topic==$t) | .value' "$log" | wc -l | tr -d ' ')
  kept=$(jq -r --arg t "$topic" 'if .src=="readback" and (.line|startswith("$")) then .line else empty end, if .src=="readback" and (.line|startswith("Offset:")) then .line else empty end' "$log" |
    awk -v t="$topic" '/^\$/ { on = index($0, "--topic " t " ") > 0; next } on { print $2 }' | sort)
  if [ -z "$acked" ] || [ -z "$kept" ]; then echo "$topic: no acknowledged or no kept messages in $log" >&2; exit 1; fi
  lost=$(comm -23 <(echo "$acked") <(echo "$kept") | sort -n | tr '\n' ' ')
  echo "$topic: $(echo "$acked" | wc -l | tr -d ' ') confirmed, $errors errors, $(echo $lost | wc -w | tr -d ' ') confirmed but missing: ${lost:-none}"
done
