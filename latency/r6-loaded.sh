#!/bin/bash
# R6: RTT to the Dubai host, idle, then while 8 downloads of 99 MB from the same Dubai host fill the line.
h=speed.cloudflare.com
echo "== idle $(date -u +%FT%TZ)"; ping -c 20 -i 0.2 -q $h | tail -2
for i in 1 2 3 4 5 6 7 8; do curl -s -o /dev/null -w "download $i: %{size_download} bytes in %{time_total} s\n" "https://$h/__down?bytes=99000000" & done
sleep 0.5
echo "== loaded $(date -u +%FT%TZ)"; ping -c 20 -i 0.2 -q $h | tail -2
wait
echo "== idle again $(date -u +%FT%TZ)"; ping -c 20 -i 0.2 -q $h | tail -2
