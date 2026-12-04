#!/bin/sh
B="$HOME/sot-maskin/hus-2011/rapport/hus/sv"
for m in gemini-flash-lite-latest gemini-3.8-flash gemini-flash-latest; do
  for b in v0 v9; do
    echo "== $m $b"
    /usr/bin/python3 les.py les "$m" "$B/bnr-193918239-$b.jpg" 2>&1 | cut -c1-800
  done
done
echo FERDIG
