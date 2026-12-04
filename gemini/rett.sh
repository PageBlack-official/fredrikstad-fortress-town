#!/bin/sh
# Oppdrag 10 (Vegar 01.12 02:39: «Rett dørene og vinduene»). Gemini utvider bygg_maalt.py: dør beholdes, vindusnorm fra kvartaltegning.
# Bygger og lager to kontrollark over alle 13 hus i Torvgaten. Publiserer IKKE; det gjøres etter at arket er sett.
cd "$HOME/sot-maskin/gemini-test" || exit 1
G=../gemini-ligner
PY="$HOME/sot-maskin/py/bin/python"
LOG=rett.log
caffeinate -i -s -w $$ &
echo "START $(date '+%d.%m %H:%M:%S')" > $LOG
cp $G/verktoy/bygg_maalt.py runder/bygg_maalt-foer-oppdrag10.py
printf '%s' 'location.href.slice(0,40)' > oppdrag/url.js
osascript oppdrag/aktiver-fane.applescript "$PWD/.fane-id-spor" >> $LOG 2>&1
rm -f oppdrag/10-svar.md
/usr/bin/python3 gemini-spor.py oppdrag/10-oppgave.txt oppdrag/10-svar.md $G/verktoy/bygg_maalt.py $G/datalag.py maalt-inn/bnr-13414904.json >> $LOG 2>&1
echo "SVAR $(date '+%H:%M:%S')" >> $LOG
if osascript gemini-js.applescript oppdrag/url.js .fane-id-spor 2>/dev/null | grep -q 'google.com/sorry'; then echo "STOPP: Google-kontroll" >> $LOG; exit 2; fi
if [ ! -s oppdrag/10-svar.md ]; then echo "STOPP: ikke noe svar fra Gemini" >> $LOG; exit 2; fi
MINANDEL=0.8 /usr/bin/python3 oppdrag/04-bruk.py oppdrag/10-svar.md >> $LOG 2>&1
rc=$?
if [ $rc -ne 0 ]; then echo "STOPP: svaret kunne ikke tas i bruk rc=$rc" >> $LOG; exit 3; fi
(cd $G && MAALT=../gemini-test/maalt-inn MAALT_TVING="$(cat ../gemini-test/tving-ider.txt)" $PY verktoy/bygg_maalt.py > ../gemini-test/maalt-bygg.log 2>&1; echo "BYGG rc=$? $(date '+%H:%M:%S')" >> ../gemini-test/$LOG)
grep 'BEHOLDT\|VINDU-NORM\|TRAPPER\|HOPPET\|MAALT\|FEIL\|Error' maalt-bygg.log | cut -c1-240 >> $LOG
if ! grep -q 'BYGG rc=0' $LOG || ! grep -q 'BEHOLDT' maalt-bygg.log; then
  tail -5 maalt-bygg.log | cut -c1-240 >> $LOG
  /usr/bin/python3 oppdrag/04-bruk.py --tilbake >> $LOG 2>&1
  echo "STOPP: bygget feilet eller regelen mangler, forrige fil satt tilbake (ikke bygd på nytt)" >> $LOG
  exit 4
fi
BILDER="bnr-13394024-v1 bnr-13414904-v5 bnr-193867588-v0 bnr-193867618-v3 bnr-193867626-v2 bnr-193867758-v8 bnr-193867766-v0" /usr/bin/python3 kontrollark.py 7 0 >> $LOG 2>&1
cp ark/maalt-kontroll.jpg "$HOME/Claude/torv-a.jpg"
BILDER="bnr-193867774-v0 bnr-193867790-v4 bnr-193867855-k5 bnr-193867863-v7 bnr-193868274-v1 bnr-193991718-v4" /usr/bin/python3 kontrollark.py 6 0 >> $LOG 2>&1
cp ark/maalt-kontroll.jpg "$HOME/Claude/torv-b.jpg"
echo "SLUTT $(date '+%d.%m %H:%M:%S')" >> $LOG
