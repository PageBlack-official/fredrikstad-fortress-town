#!/bin/sh
cd "$HOME/sot-maskin/gemini-test" || exit 1
G=../gemini-ligner; PY="$HOME/sot-maskin/py/bin/python"; LOG=rett.log
echo "START bygg-dunk $(date '+%d.%m %H:%M:%S')" > $LOG
$PY maal.py maal 2>&1 | grep FYLL >> $LOG
TVING_ADR="Torvgaten" $PY velg.py > oppdrag/17-velg.log 2>&1; grep -i 'vegar' oppdrag/17-velg.log | cut -c1-120 >> $LOG
(cd $G && MAALT=../gemini-test/maalt-inn MAALT_TVING="$(cat ../gemini-test/tving-ider.txt)" $PY verktoy/bygg_maalt.py > ../gemini-test/maalt-bygg.log 2>&1; echo "BYGG rc=$? $(date '+%H:%M:%S')" >> ../gemini-test/$LOG)
grep 'BEHOLDT\|VINDU-NORM\|TVUNGET\|TRAPPER\|MAALT\|FEIL\|Error' maalt-bygg.log | cut -c1-200 >> $LOG
grep 'bnr-193867626' maalt-vegger.log | cut -d'|' -f1,2,7,8,9 >> $LOG
BILDER="${BILDER:-bnr-193867626-v2 bnr-193867588-v0b bnr-193867588-v0c}" /usr/bin/python3 kontrollark.py 3 0 >> $LOG 2>&1
cp ark/maalt-kontroll.jpg "$HOME/Claude/dunkejon.jpg"
echo "SLUTT $(date '+%d.%m %H:%M:%S')" >> $LOG
