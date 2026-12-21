#!/bin/bash
# R3: the same host, 1,000 bytes and 10,000,000 bytes, a new connection each time, 3 runs each.
# Columns: host size run starttransfer total bytes speed(bytes/s)
fmt='%{time_starttransfer} %{time_total} %{size_download} %{speed_download}\n'
while read name host path; do
  for n in 1000 10000000; do
    for i in 1 2 3; do
      if [ "$name" = dxb ]; then url="https://$host${path}$n"; range=(); else url="https://$host$path"; range=(-r 0-$((n-1))); fi
      printf '%s %s %s ' "$name" "$n" "$i"
      curl -s -o /dev/null "${range[@]}" -w "$fmt" "$url"
    done
  done
done < "$(dirname "$0")/hosts.txt"
