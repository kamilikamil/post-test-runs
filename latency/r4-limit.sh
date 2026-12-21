#!/bin/bash
# R4: the bandwidth knob. Same Dubai host, curl reads at most 1 MB/s (--limit-rate 1M), 1,000 and 10,000,000 bytes, 3 runs each.
fmt='%{time_starttransfer} %{time_total} %{size_download} %{speed_download}\n'
for n in 1000 10000000; do
  for i in 1 2 3; do
    printf 'dxb-limit1M %s %s ' "$n" "$i"
    curl -s -o /dev/null --limit-rate 1M -w "$fmt" "https://speed.cloudflare.com/__down?bytes=$n"
  done
done
