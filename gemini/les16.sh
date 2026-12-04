#!/bin/sh
# Dunkejongården (Vegar 01.12 09:36): les de to nye bildene av gatefronten (bokser + trapper), la Gemini utvide maal.py (fyll fra flere bilder), mål på nytt.
cd "$HOME/sot-maskin/gemini-test" || exit 1
PY="$HOME/sot-maskin/py/bin/python"
LOG=oppdrag/16.log
caffeinate -i -s -w $$ &
echo "START $(date '+%d.%m %H:%M:%S')" > $LOG
printf '%s' 'location.href.slice(0,40)' > oppdrag/url.js
kontroll() { osascript gemini-js.applescript oppdrag/url.js "$1" 2>/dev/null | grep -q 'google.com/sorry'; }
for b in sv-alle/bnr-193867588-v0b.jpg sv-alle/bnr-193867588-v0c.jpg; do
  for par in "bokser bokser-oppgave.txt" "trapper trapper-oppgave.txt"; do
    set -- $par
    ut="$1/$(basename "$b" .jpg).json"
    if [ -f "$ut" ] && grep -q '"status": "lest"' "$ut"; then continue; fi
    GEMINI_DEL=0 GEMINI_FANE=.fane-id-0 GEMINI_UT=$1 GEMINI_OPPGAVE="$PWD/$2" /usr/bin/python3 gemini-les.py "$b" >> oppdrag/16-les.log 2>&1
    if [ -f "$ut" ] && grep -q '"status": "lest"' "$ut"; then echo "LEST $ut $(date '+%H:%M:%S')" >> $LOG; else echo "BOM $ut $(date '+%H:%M:%S')" >> $LOG; fi
    if kontroll .fane-id-0; then echo "STOPP: Google-kontroll" >> $LOG; exit 2; fi
    sleep 8
  done
done
$PY maal.py test 0 2>&1 | tail -3 | sed 's/^/FØR /' >> $LOG
cp maal.py runder/maal-foer-oppdrag16.py
osascript oppdrag/aktiver-fane.applescript "$PWD/.fane-id-spor" >> $LOG 2>&1
rm -f oppdrag/16-svar.md
/usr/bin/python3 gemini-spor.py oppdrag/16-oppgave.txt oppdrag/16-svar.md maal.py >> $LOG 2>&1
echo "SVAR $(date '+%H:%M:%S')" >> $LOG
if kontroll .fane-id-spor; then echo "STOPP: Google-kontroll" >> $LOG; exit 2; fi
if [ -s oppdrag/16-svar.md ] && MINANDEL=0.8 /usr/bin/python3 oppdrag/04-bruk.py oppdrag/16-svar.md >> $LOG 2>&1; then
  if $PY maal.py maal > oppdrag/16-maal.log 2>&1; then
    grep 'FYLL' oppdrag/16-maal.log | cut -c1-200 >> $LOG
    $PY maal.py test 0 2>&1 | tail -3 | sed 's/^/ETTER /' >> $LOG
  else
    tail -4 oppdrag/16-maal.log | cut -c1-200 >> $LOG
    cp runder/maal-foer-oppdrag16.py maal.py; $PY maal.py maal > oppdrag/16-maal.log 2>&1
    echo "STOPP: ny maal.py feilet, forrige satt tilbake og kjørt" >> $LOG
  fi
else
  echo "STOPP: svaret kunne ikke tas i bruk; maal.py urørt" >> $LOG
  $PY maal.py maal > oppdrag/16-maal.log 2>&1
fi
$PY - >> $LOG 2>&1 <<'EOF'
import json
m = json.load(open('maalt/bnr-193867588.json'))
for f in m['fasader']:
    if f['vegg'] == 0:
        print('VEGG 0', 'bilde', f.get('bilde'), 'fyll', f.get('fyll'), 'L', round(f['L'], 1))
        for e in sorted(f['elementer'], key=lambda e: (e.get('etasje') or 0, e['u'])):
            print('  ', e['form'], e.get('type'), 'etg', e.get('etasje'), 'u', round(e['u'], 2), 'z', round(e['z'], 2), 'b', round(e['b'], 2), 'h', round(e.get('h') or 0, 2), 'trinn', e.get('trinn'))
EOF
echo "SLUTT $(date '+%d.%m %H:%M:%S')" >> $LOG
