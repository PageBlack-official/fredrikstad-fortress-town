#!/bin/sh
# Oppdrag 29, del 2: Geminis skript (oppdrag/29-tekstur.py, tre rettelser fra gjennomlesing lagt inn av 29-rett.py) -> bygg -> kontroll. Publiserer ikke.
cd "$HOME/sot-maskin/gemini-test" || exit 1
G=../gemini-ligner
PY="$HOME/sot-maskin/py/bin/python"
LOG=oppdrag/29.log
echo "DEL 2 START $(date '+%d.%m %H:%M:%S')" >> $LOG
tilbake() { cp runder/foer-oppdrag29/datalag.py $G/datalag.py; cp runder/foer-oppdrag29/00_oppsett.js runder/foer-oppdrag29/05_bygg.js runder/foer-oppdrag29/07_*.js $G/src/; echo "SATT TILBAKE: datalag.py, src/00, 05, 07" >> $LOG; }
bygg() { (cd $G && MAALT=../gemini-test/maalt-inn MAALT_TVING="$(cat $HOME/sot-maskin/gemini-test/tving-ider.txt)" $PY verktoy/bygg_maalt.py > ../gemini-test/maalt-bygg.log 2>&1); }
/usr/bin/python3 oppdrag/29-rett.py >> $LOG 2>&1 || { echo "STOPP: rettelsene passet ikke" >> $LOG; exit 3; }
if ! $PY oppdrag/29-tekstur.py >> $LOG 2>&1; then echo "STOPP: skriptet feilet" >> $LOG; tilbake; exit 4; fi
if ! bygg; then tail -5 maalt-bygg.log | cut -c1-300 >> $LOG; echo "STOPP: bygget feilet" >> $LOG; tilbake; bygg; echo "bygd paa nytt uten endringene rc=$?" >> $LOG; exit 5; fi
echo "BYGG rc=0 $(date '+%H:%M:%S')" >> $LOG
grep 'TRAPPER\|^MAALT\|TVUNGET' maalt-bygg.log | cut -c1-120 >> $LOG
/usr/bin/python3 oppdrag/29-kontroll.py >> $LOG 2>&1
echo "SLUTT $(date '+%d.%m %H:%M:%S')" >> $LOG
