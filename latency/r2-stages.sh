#!/bin/bash
# R2: curl stage timings for a 1,000-byte fetch, a new connection each time, 5 runs per host.
fmt='%{time_namelookup} %{time_connect} %{time_appconnect} %{time_starttransfer} %{time_total} %{size_download} %{http_version}\n'
while read name host path; do
  if [ "$name" = dxb ]; then url="https://$host${path}1000"; range=(); else url="https://$host$path"; range=(-r 0-999); fi
  for i in 1 2 3 4 5; do
    printf '%s %s ' "$name" "$i"
    curl -s -o /dev/null "${range[@]}" -w "$fmt" "$url"
  done
done < "$(dirname "$0")/hosts.txt"
