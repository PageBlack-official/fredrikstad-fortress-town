#!/bin/sh
# Bygg /lest lokalt med gjeldende bygg_maalt.py og lag to kontrollark over alle hus i Torvgaten. Publiserer ikke.
cd "$HOME/sot-maskin/gemini-test" || exit 1
G=../gemini-ligner
PY="$HOME/sot-maskin/py/bin/python"
LOG=rett.log
caffeinate -i -s -w $$ &
echo "START bygg-ark $(date '+%d.%m %H:%M:%S')" > $LOG
(cd $G && MAALT=../gemini-test/maalt-inn MAALT_TVING="$(cat ../gemini-test/tving-ider.txt)" $PY verktoy/bygg_maalt.py > ../gemini-test/maalt-bygg.log 2>&1; echo "BYGG rc=$? $(date '+%H:%M:%S')" >> ../gemini-test/$LOG)
grep 'BEHOLDT\|VINDU-NORM\|TVUNGET\|TRAPPER\|HOPPET\|MAALT\|FEIL\|Error' maalt-bygg.log | cut -c1-240 >> $LOG
if ! grep -q 'BYGG rc=0' $LOG; then tail -5 maalt-bygg.log | cut -c1-240 >> $LOG; echo "STOPP: bygget feilet" >> $LOG; exit 4; fi
BILDER="bnr-13394024-v1 bnr-13414904-v5 bnr-193867588-v0 bnr-193867618-v3 bnr-193867626-v2 bnr-193867758-v8 bnr-193867766-v0" /usr/bin/python3 kontrollark.py 7 0 >> $LOG 2>&1
cp ark/maalt-kontroll.jpg "$HOME/Claude/torv-a.jpg"
BILDER="bnr-193867774-v0 bnr-193867790-v4 bnr-193867855-k5 bnr-193867863-v7 bnr-193868274-v1 bnr-193991718-v4" /usr/bin/python3 kontrollark.py 6 0 >> $LOG 2>&1
cp ark/maalt-kontroll.jpg "$HOME/Claude/torv-b.jpg"
echo "SLUTT $(date '+%d.%m %H:%M:%S')" >> $LOG
