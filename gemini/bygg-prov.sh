#!/bin/sh
cd "$HOME/sot-maskin/gemini-test" || exit 1
G=../gemini-ligner; PY="$HOME/sot-maskin/py/bin/python"; LOG=rett.log
echo "START bygg-prov $(date '+%d.%m %H:%M:%S')" > $LOG
TVING_ADR="Torvgaten" $PY velg.py > oppdrag/20-velg.log 2>&1; grep -i 'for lite\|Traceback\|Error' oppdrag/20-velg.log | cut -c1-160 >> $LOG
(cd $G && MAALT=../gemini-test/maalt-inn MAALT_TVING="$(cat ../gemini-test/tving-ider.txt)" $PY verktoy/bygg_maalt.py > ../gemini-test/maalt-bygg.log 2>&1; echo "BYGG rc=$? $(date '+%H:%M:%S')" >> ../gemini-test/$LOG)
grep 'BEHOLDT\|TVUNGET\|TRAPPER\|MAALT\|FEIL\|Error' maalt-bygg.log | cut -c1-200 >> $LOG
grep -c '^pb-40' maalt-vegger.log >> $LOG
$PY oppdrag/kamera20.py etter >> $LOG 2>&1
echo "SLUTT $(date '+%d.%m %H:%M:%S')" >> $LOG
