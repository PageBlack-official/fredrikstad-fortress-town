#!/bin/sh
# 114 Mormors, runde 2: samme bilder med B og C byttet, bare for husene der runde 1 sa at arket vant. Stopper ved Google-kontroll.
cd "$HOME/sot-maskin/gemini-test" || exit 1
LOG=oppdrag/25-dom2.log
caffeinate -i -s -w $$ &
echo "START $(date '+%d.%m %H:%M:%S')" >> $LOG
/usr/bin/python3 oppdrag/25-dom.py filter >> $LOG 2>&1
printf '%s' 'location.href.slice(0,40)' > oppdrag/url.js
kontroll() { osascript gemini-js.applescript oppdrag/url.js "$1" 2>/dev/null | grep -q 'google.com/sorry'; }
mkdir -p dom-svar2
bom=0
for b in dom2/*.jpg; do
  ut="dom-svar2/$(basename "$b" .jpg).json"
  if [ -f "$ut" ] && grep -q '"status": "lest"' "$ut"; then continue; fi
  GEMINI_DEL=0 GEMINI_FANE=.fane-id-0 GEMINI_UT=dom-svar2 GEMINI_OPPGAVE="$PWD/dom-oppgave.txt" /usr/bin/python3 gemini-les.py "$b" >> oppdrag/25-dom2-les.log 2>&1
  if [ -f "$ut" ] && grep -q '"status": "lest"' "$ut"; then echo "LEST $ut $(date '+%H:%M:%S')" >> $LOG; bom=0; else echo "BOM $ut $(date '+%H:%M:%S')" >> $LOG; bom=$((bom+1)); fi
  if kontroll .fane-id-0; then echo "STOPP: Google-kontroll $(date '+%H:%M:%S')" >> $LOG; exit 2; fi
  if [ "$bom" -ge 3 ]; then echo "STOPP: tre bom paa rad $(date '+%H:%M:%S')" >> $LOG; exit 3; fi
  sleep 8
done
/usr/bin/python3 oppdrag/25-dom.py ark >> $LOG 2>&1
echo "SLUTT $(date '+%d.%m %H:%M:%S')" >> $LOG
