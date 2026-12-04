#!/bin/sh
# Oppdrag 29 (Vegar 03.12 09:19 «tekstur»): Gemini gir veggene panel, puss og murstein bak bryteren ?tekstur=1. Publiserer ikke.
cd "$HOME/sot-maskin/gemini-test" || exit 1
G=../gemini-ligner
PY="$HOME/sot-maskin/py/bin/python"
LOG=oppdrag/29.log
caffeinate -i -s -w $$ &
echo "START $(date '+%d.%m %H:%M:%S')" > $LOG
mkdir -p runder/foer-oppdrag29
[ -f runder/foer-oppdrag29/datalag.py ] || cp $G/datalag.py $G/src/00_oppsett.js $G/src/05_bygg.js $G/src/07_*.js runder/foer-oppdrag29/
tilbake() { cp runder/foer-oppdrag29/datalag.py $G/datalag.py; cp runder/foer-oppdrag29/00_oppsett.js runder/foer-oppdrag29/05_bygg.js runder/foer-oppdrag29/07_*.js $G/src/; echo "SATT TILBAKE: datalag.py, src/00, 05, 07" >> $LOG; }
bygg() { (cd $G && MAALT=../gemini-test/maalt-inn MAALT_TVING="$(cat $HOME/sot-maskin/gemini-test/tving-ider.txt)" $PY verktoy/bygg_maalt.py > ../gemini-test/maalt-bygg.log 2>&1); }
/usr/bin/python3 oppdrag/29-materiale.py >> $LOG 2>&1
[ -f oppdrag/29-tekstur.py ] || echo "# venter paa oppdrag 29" > oppdrag/29-tekstur.py
printf '%s' 'location.href.slice(0,40)' > oppdrag/url.js
osascript oppdrag/aktiver-fane.applescript "$PWD/.fane-id-spor" >> $LOG 2>&1
rm -f oppdrag/29-svar.md
/usr/bin/python3 gemini-spor.py oppdrag/29-oppgave.txt oppdrag/29-svar.md $G/src/05_bygg.js $G/src/07_*.js $G/src/00_oppsett.js $G/datalag.py $G/kilder/vegg-materiale.json >> $LOG 2>&1
echo "SVAR $(date '+%H:%M:%S')" >> $LOG
if osascript gemini-js.applescript oppdrag/url.js .fane-id-spor 2>/dev/null | grep -q 'google.com/sorry'; then echo "STOPP: Google-kontroll" >> $LOG; exit 2; fi
if [ ! -s oppdrag/29-svar.md ]; then echo "STOPP: ikke noe svar fra Gemini" >> $LOG; exit 2; fi
head -c 700 oppdrag/29-svar.md | tr '\n' ' ' >> $LOG; echo >> $LOG
MINANDEL=0 /usr/bin/python3 oppdrag/04-bruk.py oppdrag/29-svar.md >> $LOG 2>&1 || { echo "STOPP: svaret kunne ikke tas i bruk" >> $LOG; exit 3; }
if ! $PY oppdrag/29-tekstur.py >> $LOG 2>&1; then echo "STOPP: skriptet feilet" >> $LOG; tilbake; exit 4; fi
if ! bygg; then tail -5 maalt-bygg.log | cut -c1-300 >> $LOG; echo "STOPP: bygget feilet" >> $LOG; tilbake; bygg; echo "bygd paa nytt uten endringene rc=$?" >> $LOG; exit 5; fi
echo "BYGG rc=0 $(date '+%H:%M:%S')" >> $LOG
grep 'TRAPPER\|^MAALT\|TVUNGET' maalt-bygg.log | cut -c1-120 >> $LOG
/usr/bin/python3 oppdrag/29-kontroll.py >> $LOG 2>&1
echo "SLUTT $(date '+%d.%m %H:%M:%S')" >> $LOG
