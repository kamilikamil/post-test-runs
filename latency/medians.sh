#!/bin/bash
# Median (3rd of 5) of each r2-stages.sh column per host, in ms. Arg: a log of r2-stages.sh.
set -euo pipefail
log=${1:?usage: medians.sh LOG}
echo "host  dns     tcp     tls     first   total (ms, median of 5)"
for h in dxb fsn1 sin ash hil; do
  printf '%-5s' "$h"
  for c in 3 4 5 6 7; do
    grep "^$h " "$log" | awk -v c=$c '{print $c*1000}' | sort -n | sed -n 3p | awk '{printf " %7.1f", $1}'
  done
  echo
done
