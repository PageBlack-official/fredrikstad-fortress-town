#!/bin/sh
# Nattsløyfa: Gemini ser på arket, retter koden, vi bygger, Gemini ser igjen. Maks N runder (standard 12).
# Holder maskin og skjerm våkne selv (caffeinate) så lenge den går, og slipper når den er ferdig.
# Lokalt. Ingenting publiseres. Hver runde arkiveres i runder/rN/ (kode, merknader, ark), så beste runde kan velges etterpå.
cd "$HOME/sot-maskin/gemini-test" || exit 1
G=../gemini-ligner
LOG=oppdrag/natt.log
N=${1:-12}
caffeinate -d -i -s -w $$ &
echo "START $(date '+%d.%m %H:%M:%S') runder=$N" > $LOG
printf '%s' 'String(document.hidden)' > oppdrag/skjult.js

/usr/bin/python3 - <<'EOF'
t = open('oppdrag/04-oppgave.txt', encoding='utf-8').read()
a = t.index('Det jeg så sist:'); b = t.index('Når en lang vegg')
ny = ('Det jeg så sist: (1) arkene på taket i rad 1 vises ikke, fotoet har en hel rekke. (2) Hvitt listverk rundt vinduene vises ikke. '
      '(3) Buevinduet i gavlen til høyre i rad 3 er blitt for lite. (4) Vindusrytmen i rad 1 og buene i rad 2 er blitt bra, ikke ødelegg dem. '
      'Se selv etter om dette fortsatt stemmer, og om noe annet skiller seg ut.\n\n')
t = t[:a] + ny + t[b:]
t += '\nViktig om formatet: uten linjene # FIL: <filnavn> og # SLUTT FIL inne i kodeblokken kan ikke koden tas i bruk. Lever hele fila, ikke bare det som er endret.\n'
open('oppdrag/natt-oppgave.txt', 'w', encoding='utf-8').write(t)
EOF

arkiver() {
  mkdir -p runder/r$1
  cp skjema-til-merknad.py $G/verktoy/bygg_merknader.py $G/verktoy/streetview_fasader.py merknader-gemini.json ark/lest-oversikt.jpg runder/r$1/ 2>/dev/null
  [ -f oppdrag/natt-svar-$1.md ] && cp oppdrag/natt-svar-$1.md runder/r$1/
}

bygg() {
  "$HOME/sot-maskin/py/bin/python" lest-bygg.py > etter-bygg.log 2>&1
  rc=$?
  if [ $rc -ne 0 ] || grep -q 'exit [1-9]' etter-bygg.log; then return 1; fi
  return 0
}

synlig() {
  k=1
  while [ $k -le 3 ]; do
    osascript oppdrag/aktiver-fane.applescript "$PWD/.fane-id-spor" >/dev/null 2>&1
    sleep 2
    [ "$(osascript gemini-js.applescript oppdrag/skjult.js .fane-id-spor 2>/dev/null)" = "false" ] && return 0
    sleep 10
    k=$((k+1))
  done
  return 1
}

arkiver 0
i=1
bom=0
while [ $i -le $N ]; do
  if [ $bom -ge 2 ]; then echo "STOPP: to bom på rad" >> $LOG; break; fi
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
  if ! synlig; then echo "STOPP runde $i: Gemini-fanen er skjult (vindu dekket eller minimert)" >> $LOG; break; fi
  V=""
  for f in ark/lest-oversikt.jpg oppdrag/03-merknad.json oppdrag/03-skjema.json oppdrag/03-skudd.json skjema-til-merknad.py gemini-les.py $G/verktoy/bygg_merknader.py $G/datalag.py $G/verktoy/streetview_fasader.py; do
    [ -f "$f" ] && V="$V $f"
  done
  echo "RUNDE $i SENDT $(date '+%H:%M:%S')" >> $LOG
  rm -f oppdrag/natt-svar-$i.md
  /usr/bin/python3 gemini-spor.py oppdrag/natt-oppgave.txt oppdrag/natt-svar-$i.md $V >> $LOG 2>&1
  if [ $? -ne 0 ] || [ ! -s oppdrag/natt-svar-$i.md ]; then echo "BOM runde $i: fikk ikke svar" >> $LOG; bom=$((bom+1)); i=$((i+1)); continue; fi
  echo "RUNDE $i SVAR $(date '+%H:%M:%S')" >> $LOG
  /usr/bin/python3 oppdrag/04-bruk.py oppdrag/natt-svar-$i.md >> $LOG 2>&1
  rc=$?
  if [ $rc -eq 3 ]; then echo "FERDIG runde $i: Gemini sier LIGNER" >> $LOG; arkiver $i; break; fi
  if [ $rc -ne 0 ]; then echo "BOM runde $i: svaret kunne ikke tas i bruk (rc=$rc), ingenting endret" >> $LOG; bom=$((bom+1)); i=$((i+1)); continue; fi
  cp merknader-gemini.json merknader-gemini.forrige
  if /usr/bin/python3 skjema-til-merknad.py skudd-alle.json > merknader-gemini.ny 2> etter-omform.log && bygg_ok=1 && mv merknader-gemini.ny merknader-gemini.json && bygg; then
    arkiver $i
    bom=0
    echo "RUNDE $i BYGD $(date '+%H:%M:%S')" >> $LOG
  else
    echo "BOM runde $i: omformer eller bygg feilet, legger tilbake forrige" >> $LOG
    /usr/bin/python3 oppdrag/04-bruk.py --tilbake >> $LOG 2>&1
    cp merknader-gemini.forrige merknader-gemini.json
    bygg; echo "FORRIGE BYGD rc=$? $(date '+%H:%M:%S')" >> $LOG
    bom=$((bom+1))
  fi
  i=$((i+1))
done
echo "SLUTT $(date '+%d.%m %H:%M:%S')" >> $LOG
