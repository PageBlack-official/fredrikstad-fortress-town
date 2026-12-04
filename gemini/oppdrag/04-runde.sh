#!/bin/sh
# Sløyfa: Gemini ser på arket, retter koden, vi bygger, Gemini ser igjen. Maks N runder (standard 3).
# Lokalt. Ingenting publiseres. Feiler et steg, legges forrige versjon tilbake og sløyfa stopper.
cd "$HOME/sot-maskin/gemini-test" || exit 1
G=../gemini-ligner
LOG=oppdrag/04.log
N=${1:-3}
echo "START $(date '+%H:%M:%S') runder=$N" > $LOG

bygg() {
  "$HOME/sot-maskin/py/bin/python" lest-bygg.py > etter-bygg.log 2>&1
  rc=$?
  if [ $rc -ne 0 ] || grep -q 'exit [1-9]' etter-bygg.log; then return 1; fi
  return 0
}

i=1
while [ $i -le $N ]; do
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
  V=""
  for f in ark/lest-oversikt.jpg oppdrag/03-merknad.json oppdrag/03-skjema.json oppdrag/03-skudd.json skjema-til-merknad.py gemini-les.py $G/verktoy/bygg_merknader.py $G/datalag.py $G/verktoy/streetview_fasader.py; do
    [ -f "$f" ] && V="$V $f"
  done
  echo "RUNDE $i SENDT $(date '+%H:%M:%S')" >> $LOG
  /usr/bin/python3 gemini-spor.py oppdrag/04-oppgave.txt oppdrag/04-svar-$i.md $V >> $LOG 2>&1
  if [ $? -ne 0 ] || [ ! -s oppdrag/04-svar-$i.md ]; then echo "STOPP runde $i: fikk ikke svar" >> $LOG; break; fi
  echo "RUNDE $i SVAR $(date '+%H:%M:%S')" >> $LOG
  /usr/bin/python3 oppdrag/04-bruk.py oppdrag/04-svar-$i.md >> $LOG 2>&1
  rc=$?
  if [ $rc -eq 3 ]; then echo "FERDIG runde $i: Gemini sier LIGNER" >> $LOG; break; fi
  if [ $rc -ne 0 ]; then echo "STOPP runde $i: svaret kunne ikke tas i bruk (rc=$rc), ingenting endret" >> $LOG; break; fi
  cp merknader-gemini.json merknader-gemini.forrige
  if /usr/bin/python3 skjema-til-merknad.py skudd-alle.json > merknader-gemini.ny 2> etter-omform.log; then
    mv merknader-gemini.ny merknader-gemini.json
  else
    echo "STOPP runde $i: omformeren feilet, legger tilbake: $(tail -c 200 etter-omform.log)" >> $LOG
    /usr/bin/python3 oppdrag/04-bruk.py --tilbake >> $LOG 2>&1
    break
  fi
  if bygg; then
    cp ark/lest-oversikt.jpg ark/lest-oversikt-r$i.jpg
    echo "RUNDE $i BYGD $(date '+%H:%M:%S')" >> $LOG
  else
    echo "STOPP runde $i: bygget feilet, legger tilbake og bygger forrige" >> $LOG
    /usr/bin/python3 oppdrag/04-bruk.py --tilbake >> $LOG 2>&1
    cp merknader-gemini.forrige merknader-gemini.json
    bygg; echo "FORRIGE BYGD rc=$? $(date '+%H:%M:%S')" >> $LOG
    break
  fi
  i=$((i+1))
done
echo "SLUTT $(date '+%H:%M:%S')" >> $LOG
