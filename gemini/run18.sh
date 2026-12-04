#!/bin/sh
# Oppdrag 18: Gemini skriver skriptet som legger Vegars rettelser ved Torvgaten 59B inn i data/rettelser.json. Så velg + bygg + ark. Publiserer ikke.
cd "$HOME/sot-maskin/gemini-test" || exit 1
G=../gemini-ligner
PY="$HOME/sot-maskin/py/bin/python"
LOG=oppdrag/18.log
caffeinate -i -s -w $$ &
echo "START $(date '+%d.%m %H:%M:%S')" > $LOG
cp $G/data/rettelser.json runder/rettelser-foer-oppdrag18.json
[ -f oppdrag/18-rettelser.py ] || echo "# venter på oppdrag 18" > oppdrag/18-rettelser.py
printf '%s' 'location.href.slice(0,40)' > oppdrag/url.js
osascript oppdrag/aktiver-fane.applescript "$PWD/.fane-id-spor" >> $LOG 2>&1
rm -f oppdrag/18-svar.md
/usr/bin/python3 gemini-spor.py oppdrag/18-oppgave.txt oppdrag/18-svar.md oppdrag/18-diag.txt $G/datalag.py $G/src/09_murer-plankegjerder-og-voller.js sv-alle/bnr-193991718-v4.jpg >> $LOG 2>&1
echo "SVAR $(date '+%H:%M:%S')" >> $LOG
if osascript gemini-js.applescript oppdrag/url.js .fane-id-spor 2>/dev/null | grep -q 'google.com/sorry'; then echo "STOPP: Google-kontroll" >> $LOG; exit 2; fi
if [ ! -s oppdrag/18-svar.md ]; then echo "STOPP: ikke noe svar fra Gemini" >> $LOG; exit 2; fi
head -c 900 oppdrag/18-svar.md | tr '\n' ' ' >> $LOG; echo >> $LOG
MINANDEL=0 /usr/bin/python3 oppdrag/04-bruk.py oppdrag/18-svar.md >> $LOG 2>&1 || { echo "STOPP: svaret kunne ikke tas i bruk" >> $LOG; exit 3; }
$PY oppdrag/18-rettelser.py >> $LOG 2>&1 || { echo "STOPP: skriptet feilet, rettelser.json satt tilbake" >> $LOG; cp runder/rettelser-foer-oppdrag18.json $G/data/rettelser.json; exit 4; }
TVING_ADR="Torvgaten" $PY velg.py > oppdrag/18-velg.log 2>&1; grep -i 'vegar' oppdrag/18-velg.log | cut -c1-160 >> $LOG
(cd $G && MAALT=../gemini-test/maalt-inn MAALT_TVING="$(cat ../gemini-test/tving-ider.txt)" $PY verktoy/bygg_maalt.py > ../gemini-test/maalt-bygg.log 2>&1; echo "BYGG rc=$? $(date '+%H:%M:%S')" >> ../gemini-test/$LOG)
grep 'BEHOLDT\|TVUNGET\|TRAPPER\|MAALT\|FEIL\|Error' maalt-bygg.log | cut -c1-240 >> $LOG
if ! grep -q 'BYGG rc=0' $LOG; then
  tail -6 maalt-bygg.log | cut -c1-300 >> $LOG
  cp runder/rettelser-foer-oppdrag18.json $G/data/rettelser.json
  echo "STOPP: bygget feilet, rettelser.json satt tilbake (ikke bygd på nytt)" >> $LOG; exit 5
fi
$PY - >> $LOG 2>&1 <<'EOF'
import sys, os, json
sys.path.insert(0, os.path.expanduser('~/sot-maskin/gemini-ligner')); os.chdir(os.path.expanduser('~/sot-maskin/gemini-ligner'))
import datalag
d = datalag.alle()
B = {x['id']: x for x in d['bygg']}
x = B['bnr-193991718']
print('59B dør-elementer:', [e for e in x['vind'] if e[9] == 1])
print('59B trapper:', json.dumps(x.get('trapper'), ensure_ascii=False)[:400])
print('pb-33 skjul:', B.get('pb-33', {}).get('skjul'), '| finnes:', 'pb-33' in B)
print('gjerder:', [json.dumps(g, ensure_ascii=False)[:260] for g in d['gjerder'] if str(g.get('id')).startswith('gj-vegar')])
EOF
grep 'bnr-193991718' maalt-vegger.log | cut -c1-160 >> $LOG
BILDER="bnr-193991718-v4 bnr-193867626-v2" /usr/bin/python3 kontrollark.py 2 0 >> $LOG 2>&1
cp ark/maalt-kontroll.jpg "$HOME/Claude/59b.jpg"
echo "SLUTT $(date '+%d.%m %H:%M:%S')" >> $LOG
