#!/bin/sh
# 114 Mormors, steg 2: proevebygg med de leste arkene sluppet inn -> gemini-ligner/ut/lest-ark/. ut/lest og utfylling-v39.json settes tilbake.
# Arkene faar utfylling paa vegger de ikke leser (verktoy/utfylling_v39.py), ellers staar de veggene blanke.
cd "$HOME/sot-maskin/gemini-test" || exit 1
G=../gemini-ligner; PY="$HOME/sot-maskin/py/bin/python"; LOG=oppdrag/25-run.log
echo "START $(date '+%d.%m %H:%M:%S')" > $LOG
mkdir -p $G/ut/lest-naa $G/ut/lest-ark
[ -f $G/ut/lest-naa/index.html ] || cp -p $G/ut/lest/index.html $G/ut/lest-naa/index.html
[ -f runder/utfylling-v39-foer-oppdrag25.json ] || cp -p $G/kilder/husregister/utfylling-v39.json runder/utfylling-v39-foer-oppdrag25.json
[ -f runder/utfylling-md-foer-oppdrag25.md ] || cp -p $G/rapport/vinduer-2411/utfylling.md runder/utfylling-md-foer-oppdrag25.md
cp -p maalt-vegger.log oppdrag/25-maalt-vegger-foer.log; cp -p maalt-bygg.log oppdrag/25-maalt-bygg-foer.log
IDER=$(/usr/bin/python3 -c "import json;print(' '.join(json.load(open('oppdrag/25-kandidater.json'))['ok']))")
(cd $G && HUSARK_PROEVE="$IDER" $PY verktoy/utfylling_v39.py > ../gemini-test/oppdrag/25-utfylling.log 2>&1; echo "UTFYLLING rc=$? $(date '+%H:%M:%S')" >> ../gemini-test/$LOG)
tail -2 oppdrag/25-utfylling.log | cut -c1-240 >> $LOG
/usr/bin/python3 -c "import json;u=json.load(open('$G/kilder/husregister/utfylling-v39.json'));print('utfylling hus',len(u.get('hus',{})),'godkjent_ulest',len(u.get('godkjent_ulest',{})),'mormors','bnr-193867987' in u.get('godkjent_ulest',{}))" >> $LOG 2>&1
(cd $G && HUSARK_PROEVE="$IDER" MAALT=../gemini-test/maalt-inn MAALT_TVING="$(cat ../gemini-test/tving-ider.txt)" $PY verktoy/bygg_maalt.py > ../gemini-test/oppdrag/25-bygg.log 2>&1; echo "BYGG rc=$? $(date '+%H:%M:%S')" >> ../gemini-test/$LOG)
grep 'MAALT\|FEIL\|Error\|SystemExit' oppdrag/25-bygg.log | cut -c1-220 | tail -4 >> $LOG
if grep -q 'BYGG rc=0' $LOG; then cp -p $G/ut/lest/index.html $G/ut/lest-ark/index.html; echo "ARK-BYGG lagret" >> $LOG; fi
cp -p $G/kilder/husregister/utfylling-v39.json oppdrag/25-utfylling-proeve.json
cp -p runder/utfylling-v39-foer-oppdrag25.json $G/kilder/husregister/utfylling-v39.json
cp -p runder/utfylling-md-foer-oppdrag25.md $G/rapport/vinduer-2411/utfylling.md
cp -p $G/ut/lest-naa/index.html $G/ut/lest/index.html
cp -p maalt-vegger.log oppdrag/25-maalt-vegger-ark.log
cp -p oppdrag/25-maalt-vegger-foer.log maalt-vegger.log; cp -p oppdrag/25-maalt-bygg-foer.log maalt-bygg.log
echo "SLUTT $(date '+%d.%m %H:%M:%S')" >> $LOG
