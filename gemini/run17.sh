#!/bin/sh
# Oppdrag 17: Gemini skriver skriptet som legger gatefronten på Dunkejongården inn i husarket. Så velg + bygg + ark. Publiserer ikke.
cd "$HOME/sot-maskin/gemini-test" || exit 1
G=../gemini-ligner
PY="$HOME/sot-maskin/py/bin/python"
LOG=oppdrag/17.log
caffeinate -i -s -w $$ &
echo "START $(date '+%d.%m %H:%M:%S')" > $LOG
cp $G/kilder/husark/bnr-193867588.json runder/husark-bnr-193867588-foer-oppdrag17.json
[ -f oppdrag/17-legg-inn.py ] || echo "# venter på oppdrag 17" > oppdrag/17-legg-inn.py
printf '%s' 'location.href.slice(0,40)' > oppdrag/url.js
osascript oppdrag/aktiver-fane.applescript "$PWD/.fane-id-spor" >> $LOG 2>&1
rm -f oppdrag/17-svar.md
H=$G/kilder/husark
/usr/bin/python3 gemini-spor.py oppdrag/17-oppgave.txt oppdrag/17-svar.md $H/bnr-193867588.json $G/datalag.py $H/bnr-193918239.json $H/bnr-193867820.json $H/bnr-193867405.json sv-alle/bnr-193867588-v0c.jpg sv-alle/bnr-193867588-v0b.jpg >> $LOG 2>&1
echo "SVAR $(date '+%H:%M:%S')" >> $LOG
if osascript gemini-js.applescript oppdrag/url.js .fane-id-spor 2>/dev/null | grep -q 'google.com/sorry'; then echo "STOPP: Google-kontroll" >> $LOG; exit 2; fi
if [ ! -s oppdrag/17-svar.md ]; then echo "STOPP: ikke noe svar fra Gemini" >> $LOG; exit 2; fi
head -c 700 oppdrag/17-svar.md | tr '\n' ' ' >> $LOG; echo >> $LOG
MINANDEL=0 /usr/bin/python3 oppdrag/04-bruk.py oppdrag/17-svar.md >> $LOG 2>&1 || { echo "STOPP: svaret kunne ikke tas i bruk" >> $LOG; exit 3; }
$PY oppdrag/17-legg-inn.py >> $LOG 2>&1 || { echo "STOPP: skriptet feilet, husarket satt tilbake" >> $LOG; cp runder/husark-bnr-193867588-foer-oppdrag17.json $G/kilder/husark/bnr-193867588.json; exit 4; }
TVING_ADR="Torvgaten" $PY velg.py > oppdrag/17-velg.log 2>&1; grep -i 'vegar\|tvunget' oppdrag/17-velg.log | cut -c1-160 >> $LOG
(cd $G && MAALT=../gemini-test/maalt-inn MAALT_TVING="$(cat ../gemini-test/tving-ider.txt)" $PY verktoy/bygg_maalt.py > ../gemini-test/maalt-bygg.log 2>&1; echo "BYGG rc=$? $(date '+%H:%M:%S')" >> ../gemini-test/$LOG)
grep 'BEHOLDT\|VINDU-NORM\|TVUNGET\|TRAPPER\|MAALT\|FEIL\|Error\|husark' maalt-bygg.log | cut -c1-240 >> $LOG
if ! grep -q 'BYGG rc=0' $LOG; then
  tail -6 maalt-bygg.log | cut -c1-300 >> $LOG
  echo "STOPP: bygget feilet (husarket står som Gemini skrev det; forrige ligger i runder/)" >> $LOG; exit 5
fi
grep 'bnr-193867588' maalt-vegger.log | cut -c1-200 >> $LOG
BILDER="bnr-193867588-v0c bnr-193867588-v0b bnr-193867588-v0" /usr/bin/python3 kontrollark.py 3 0 >> $LOG 2>&1
cp ark/maalt-kontroll.jpg "$HOME/Claude/dunkejon.jpg"
echo "SLUTT $(date '+%d.%m %H:%M:%S')" >> $LOG
