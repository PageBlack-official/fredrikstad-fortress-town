#!/bin/sh
# Oppdrag 03: Gemini som kontrollør (foto mot lest) + ny omformer.
cd "$HOME/sot-maskin/gemini-test" || exit 1
G=../gemini-ligner
/usr/bin/python3 - <<'EOF'
import json, glob
hus = 'bnr-193867952'
m = json.load(open('merknader-gemini.json'))
json.dump([e for e in m if e.get('id') == hus], open('oppdrag/03-merknad.json', 'w'), ensure_ascii=False, indent=1)
ut = {}
for f in sorted(glob.glob('skjema/%s-v*.json' % hus)):
    ut[f] = json.load(open(f)).get('skjema')
json.dump(ut, open('oppdrag/03-skjema.json', 'w'), ensure_ascii=False, indent=1)
s = json.load(open('skudd-alle.json'))
json.dump([e for e in s if e.get('id') == hus], open('oppdrag/03-skudd.json', 'w'), ensure_ascii=False, indent=1)
EOF
V=""
for f in ark/lest-oversikt.jpg oppdrag/03-merknad.json oppdrag/03-skjema.json oppdrag/03-skudd.json skjema-til-merknad.py gemini-les.py $G/verktoy/bygg_merknader.py $G/datalag.py $G/verktoy/streetview_fasader.py $G/kilder/husark/bnr-193867952.json; do
  [ -f "$f" ] && V="$V $f"
done
echo "START $(date '+%H:%M:%S') $V" > oppdrag/03.log
/usr/bin/python3 gemini-spor.py oppdrag/03-kontroll.txt oppdrag/03-svar.md $V >> oppdrag/03.log 2>&1
echo "SLUTT $(date '+%H:%M:%S') rc=$?" >> oppdrag/03.log
