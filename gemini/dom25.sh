#!/bin/sh
# 114 Mormors, steg 4: Gemini dommer ett bilde per hus (dom/<id>.jpg -> dom-svar/<id>.json). En fane, 8 s pause. Stopper ved Google-kontroll.
cd "$HOME/sot-maskin/gemini-test" || exit 1
LOG=oppdrag/25-dom.log
caffeinate -i -s -w $$ &
echo "START $(date '+%d.%m %H:%M:%S')" >> $LOG
printf '%s' 'location.href.slice(0,40)' > oppdrag/url.js
kontroll() { osascript gemini-js.applescript oppdrag/url.js "$1" 2>/dev/null | grep -q 'google.com/sorry'; }
mkdir -p dom-svar
bom=0
for b in dom/*.jpg; do
  [ -n "$MAKS" ] && [ "$(ls dom-svar | wc -l)" -ge "$MAKS" ] && break
  ut="dom-svar/$(basename "$b" .jpg).json"
  if [ -f "$ut" ] && grep -q '"status": "lest"' "$ut"; then continue; fi
  GEMINI_DEL=0 GEMINI_FANE=.fane-id-0 GEMINI_UT=dom-svar GEMINI_OPPGAVE="$PWD/dom-oppgave.txt" /usr/bin/python3 gemini-les.py "$b" >> oppdrag/25-dom-les.log 2>&1
  if [ -f "$ut" ] && grep -q '"status": "lest"' "$ut"; then echo "LEST $ut $(date '+%H:%M:%S')" >> $LOG; bom=0; else echo "BOM $ut $(date '+%H:%M:%S')" >> $LOG; bom=$((bom+1)); fi
  if kontroll .fane-id-0; then echo "STOPP: Google-kontroll $(date '+%H:%M:%S')" >> $LOG; exit 2; fi
  if [ "$bom" -ge 3 ]; then echo "STOPP: tre bom paa rad $(date '+%H:%M:%S')" >> $LOG; exit 3; fi
  sleep 8
done
echo "SLUTT $(date '+%d.%m %H:%M:%S')" >> $LOG
