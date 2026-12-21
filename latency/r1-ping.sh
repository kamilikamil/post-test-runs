#!/bin/bash
# R1: ICMP round-trip time to each host, 10 echoes.
while read name host path; do
  echo "== $name $host $(date -u +%FT%TZ)"
  ping -c 10 -q "$host" 2>&1 | tail -2
done < "$(dirname "$0")/hosts.txt"
