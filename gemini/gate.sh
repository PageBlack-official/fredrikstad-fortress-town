#!/bin/sh
# Én gate om gangen (Vegar 01.12 00:12). Bruk: sh gate.sh Torvgaten
# Gemini peker ut vinduer, dører og trapper i alle bildene av husene i gata (én fane, pause), så måles, velges og bygges det,
# også for hus med godkjent ark i denne gata. Publiserer til /lest bare hvis fila publiser-ja finnes. Stopper selv ved Google-kontroll.
GATE=${1:-Torvgaten}
cd "$HOME/sot-maskin/gemini-test" || exit 1
G=../gemini-ligner
PY="$HOME/sot-maskin/py/bin/python"
LOG=gate.log
PAUSE=${PAUSE:-8}
caffeinate -i -s -w $$ &
echo "START $GATE $(date '+%d.%m %H:%M:%S')" > $LOG
printf '%s' 'location.href.slice(0,40)' > oppdrag/url.js
kontroll() { osascript gemini-js.applescript oppdrag/url.js "$1" 2>/dev/null | grep -q 'google.com/sorry'; }

GATE="$GATE" $PY - >> $LOG 2>&1 <<'EOF'
import glob, os, re, sys
sys.path.insert(0, '../gemini-ligner')
import datalag
ids = sorted(set(a['bygg_id'] for a in datalag.alle().get('adresser') or [] if re.search(os.environ['GATE'], a.get('adresse') or '', re.I)))
open('gate-bilder.txt', 'w').write(' '.join(f for i in ids for f in sorted(glob.glob('sv-alle/%s-*.jpg' % i))))
EOF
echo "BILDER $(wc -w < gate-bilder.txt)" >> $LOG

les() {   # $1 = mappe, $2 = oppgavefil
  bom=0; n=0
  for b in $(cat gate-bilder.txt); do
    ut="$1/$(basename "$b" .jpg).json"
    if [ -f "$ut" ] && grep -q '"status": "lest"' "$ut"; then continue; fi
    GEMINI_DEL=0 GEMINI_FANE=.fane-id-0 GEMINI_UT=$1 GEMINI_OPPGAVE="$PWD/$2" /usr/bin/python3 gemini-les.py "$b" >> gate-les.log 2>&1
    if [ -f "$ut" ] && grep -q '"status": "lest"' "$ut"; then bom=0; n=$((n+1)); else bom=$((bom+1)); fi
    if kontroll .fane-id-0; then echo "STOPP: Google-kontroll ($1, $n lest) $(date '+%H:%M:%S')" >> $LOG; exit 2; fi
    if [ $bom -ge 2 ]; then echo "STOPP: to bom på rad ($1, $n lest) $(date '+%H:%M:%S')" >> $LOG; exit 3; fi
    sleep $PAUSE
  done
  echo "LEST $1: $n nye $(date '+%H:%M:%S')" >> $LOG
}
mkdir -p bokser trapper
les bokser bokser-oppgave.txt
les trapper trapper-oppgave.txt

$PY maal.py maal >> $LOG 2>&1
TVING_ADR="$GATE" $PY velg.py >> $LOG 2>&1
(cd $G && MAALT=../gemini-test/maalt-inn MAALT_TVING="$(cat ../gemini-test/tving-ider.txt)" $PY verktoy/bygg_maalt.py > ../gemini-test/maalt-bygg.log 2>&1; echo "BYGG rc=$? $(date '+%H:%M:%S')" >> ../gemini-test/$LOG)
grep 'TRAPPER\|HOPPET\|MAALT\|FEIL' maalt-bygg.log | cut -c1-240 >> $LOG
if grep -q 'BYGG rc=0' $LOG && [ -f publiser-ja ]; then sh publiser-lest.sh >> $LOG 2>&1; fi
BILDER="$(tr ' ' '\n' < gate-bilder.txt | sed 's#.*/##; s#\.jpg##' | awk 'NR%3==1' | head -4 | tr '\n' ' ')" /usr/bin/python3 kontrollark.py 4 0 >> $LOG 2>&1
cp ark/maalt-kontroll.jpg "ark/gate-$GATE-kontroll.jpg" 2>/dev/null
echo "SLUTT $(date '+%d.%m %H:%M:%S')" >> $LOG
