#!/bin/sh
# Oppdrag 05 (Vegar 29.11 23:29: «lese et hus, tegne det, legge det ut»). Omformeren skrives om til å tegne rett fra lesingen.
# Utgangspunkt: runder/r0 (best sett). Virker det, publiseres det. Feiler det, bygges og publiseres r0. Rører bare lest/.
cd "$HOME/sot-maskin/gemini-test" || exit 1
G=../gemini-ligner
LOG=oppdrag/05.log
caffeinate -d -i -s -w $$ &
echo "START $(date '+%d.%m %H:%M:%S')" > $LOG

r0() {
  cp runder/r0/skjema-til-merknad.py skjema-til-merknad.py
  cp runder/r0/bygg_merknader.py $G/verktoy/bygg_merknader.py
  cp runder/r0/streetview_fasader.py $G/verktoy/streetview_fasader.py
  cp runder/r0/merknader-gemini.json merknader-gemini.json
}
bygg() {
  "$HOME/sot-maskin/py/bin/python" lest-bygg.py > etter-bygg.log 2>&1
  rc=$?
  if [ $rc -ne 0 ] || grep -q 'exit [1-9]' etter-bygg.log; then return 1; fi
  return 0
}

r0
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
osascript oppdrag/aktiver-fane.applescript "$PWD/.fane-id-spor" >> $LOG 2>&1
V="oppdrag/03-merknad.json oppdrag/03-skjema.json oppdrag/03-skudd.json skjema-til-merknad.py gemini-les.py $G/verktoy/bygg_merknader.py $G/datalag.py $G/verktoy/streetview_fasader.py"
echo "SENDT $(date '+%H:%M:%S')" >> $LOG
rm -f oppdrag/05-svar.md
/usr/bin/python3 gemini-spor.py oppdrag/05-oppgave.txt oppdrag/05-svar.md $V >> $LOG 2>&1
echo "SVAR $(date '+%H:%M:%S')" >> $LOG

ok=0
if [ -s oppdrag/05-svar.md ] && MINANDEL=0.25 /usr/bin/python3 oppdrag/04-bruk.py oppdrag/05-svar.md >> $LOG 2>&1 \
   && /usr/bin/python3 skjema-til-merknad.py skudd-alle.json > merknader-gemini.ny 2> etter-omform.log \
   && mv merknader-gemini.ny merknader-gemini.json && bygg; then
  ok=1
fi
if [ $ok -eq 1 ]; then
  mkdir -p runder/direkte
  cp skjema-til-merknad.py $G/verktoy/bygg_merknader.py merknader-gemini.json ark/lest-oversikt.jpg oppdrag/05-svar.md runder/direkte/
  echo "DIREKTE BYGD $(date '+%H:%M:%S')" >> $LOG
else
  echo "FEILET ($(tail -c 160 etter-omform.log 2>/dev/null)), bygger r0 i stedet" >> $LOG
  r0
  bygg; echo "R0 BYGD rc=$? $(date '+%H:%M:%S')" >> $LOG
fi
sh publiser-lest.sh >> $LOG 2>&1
echo "SLUTT $(date '+%d.%m %H:%M:%S')" >> $LOG
