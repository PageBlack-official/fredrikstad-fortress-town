#!/bin/sh
# Oppdrag 23: Gemini gir kartet markiser og kafébord (datalag + src/07) og legger dem i Mormors café (bnr-193867987). Publiserer ikke.
cd "$HOME/sot-maskin/gemini-test" || exit 1
G=../gemini-ligner
PY="$HOME/sot-maskin/py/bin/python"
LOG=oppdrag/23.log
A=$G/kilder/husark/bnr-193867987.json
caffeinate -i -s -w $$ &
echo "START $(date '+%d.%m %H:%M:%S')" > $LOG
mkdir -p runder/foer-oppdrag23; cp $G/datalag.py $G/src/07_*.js $A runder/foer-oppdrag23/
tilbake() { cp runder/foer-oppdrag23/datalag.py $G/datalag.py; cp runder/foer-oppdrag23/07_*.js $G/src/; cp runder/foer-oppdrag23/bnr-193867987.json $A; echo "SATT TILBAKE: datalag.py, src/07, husarket" >> $LOG; }
bygg() { (cd $G && MAALT=../gemini-test/maalt-inn MAALT_TVING="$(cat ../gemini-test/tving-ider.txt)" $PY verktoy/bygg_maalt.py > ../gemini-test/maalt-bygg.log 2>&1); }
[ -f oppdrag/23-legg-inn.py ] || echo "# venter på oppdrag 23" > oppdrag/23-legg-inn.py
printf '%s' 'location.href.slice(0,40)' > oppdrag/url.js
osascript oppdrag/aktiver-fane.applescript "$PWD/.fane-id-spor" >> $LOG 2>&1
rm -f oppdrag/23-svar.md
/usr/bin/python3 gemini-spor.py oppdrag/23-oppgave.txt oppdrag/23-svar.md $A $G/datalag.py $G/src/07_*.js sv-alle/bnr-193867987-v6.jpg sv-alle/bnr-193867987-v7.jpg >> $LOG 2>&1
echo "SVAR $(date '+%H:%M:%S')" >> $LOG
if osascript gemini-js.applescript oppdrag/url.js .fane-id-spor 2>/dev/null | grep -q 'google.com/sorry'; then echo "STOPP: Google-kontroll" >> $LOG; exit 2; fi
if [ ! -s oppdrag/23-svar.md ]; then echo "STOPP: ikke noe svar fra Gemini" >> $LOG; exit 2; fi
head -c 900 oppdrag/23-svar.md | tr '\n' ' ' >> $LOG; echo >> $LOG
MINANDEL=0 /usr/bin/python3 oppdrag/04-bruk.py oppdrag/23-svar.md >> $LOG 2>&1 || { echo "STOPP: svaret kunne ikke tas i bruk" >> $LOG; exit 3; }
if ! $PY oppdrag/23-legg-inn.py >> $LOG 2>&1; then echo "STOPP: skriptet feilet" >> $LOG; tilbake; exit 4; fi
if ! bygg; then tail -5 maalt-bygg.log | cut -c1-300 >> $LOG; echo "STOPP: bygget feilet" >> $LOG; tilbake; bygg; echo "bygd på nytt uten endringene rc=$?" >> $LOG; exit 5; fi
echo "BYGG rc=0 $(date '+%H:%M:%S')" >> $LOG
BILDER="bnr-193867987-v7 bnr-193867987-v6" /usr/bin/python3 kontrollark.py 2 0 >> $LOG 2>&1
cp ark/maalt-kontroll.jpg "$HOME/Claude/18a-2.jpg"
echo "SLUTT $(date '+%d.%m %H:%M:%S')" >> $LOG
