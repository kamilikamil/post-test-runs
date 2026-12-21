#!/bin/bash
# R8: two 1,000-byte fetches from Oregon in one curl command; curl reuses the first connection for the second.
fmt='tcp %{time_connect}  tls %{time_appconnect}  first byte %{time_starttransfer}  total %{time_total}  new connections %{num_connects}\n'
for i in 1 2 3; do
  echo "== run $i"
  curl -s -r 0-999 -w "$fmt" -o /dev/null https://hil-speed.hetzner.com/100MB.bin -o /dev/null https://hil-speed.hetzner.com/100MB.bin
done
