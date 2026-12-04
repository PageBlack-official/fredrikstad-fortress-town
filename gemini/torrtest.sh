#!/bin/sh
# Prover Geminis merknader mot tegneverktoyet uten aa endre kartet (--tort), og setter kildefila tilbake.
R="$HOME/sot-maskin/rask-samlet"; H="$HOME/sot-maskin/gemini-test"
cp "$R/kilder/bygg-merknader.json" "$H/bygg-merknader.for-test.json"
/usr/bin/python3 - <<'PY'
import json, os
R = os.path.expanduser('~/sot-maskin/rask-samlet/kilder/bygg-merknader.json'); H = os.path.expanduser('~/sot-maskin/gemini-test/merknader-gemini.json')
m = json.load(open(R)); ny = json.load(open(H)); ids = {h['id'] for h in ny}
m['hus'] = [h for h in m['hus'] if h['id'] not in ids] + ny
json.dump(m, open(R, 'w'), ensure_ascii=False, indent=1)
PY
cd "$R" && "$HOME/sot-maskin/py/bin/python" verktoy/bygg_merknader.py --tørt 2>&1 | tail -40 | cut -c1-260
echo EXIT=$?
cp "$H/bygg-merknader.for-test.json" "$R/kilder/bygg-merknader.json"
cd "$R" && git status --short kilder/bygg-merknader.json | head -2; echo TILBAKESTILT
