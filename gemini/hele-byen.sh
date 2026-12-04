#!/bin/sh
# Hele byen uten Claude: 1) samler alle kamerapunkter 2) henter bildene (synlig Chromium) 3) Gemini-appen leser dem. Gjenopptar der den slapp.
export PATH="$HOME/.local/bin:/usr/local/bin:$PATH"
H="$HOME/sot-maskin/gemini-test"; R="$HOME/sot-maskin/rask-samlet"
cd "$H" && "$HOME/sot-maskin/py/bin/python" -c 'import json,glob
ut=[]
for f in sorted(glob.glob("'"$R"'/kilder/husark/skudd/*.json")): ut+=json.load(open(f))
json.dump(ut,open("skudd-alle.json","w"),ensure_ascii=False); print("SKUDD",len(ut),"hus",len({s["id"] for s in ut}))'
mkdir -p sv-alle skjema
cd "$R" && node verktoy/sv_hent.mjs "$H/skudd-alle.json" "$H/sv-alle"
echo HENTING FERDIG $(ls "$H/sv-alle" | grep -c jpg) bilder
cd "$H" && /usr/bin/python3 gemini-les.py sv-alle/*.jpg
