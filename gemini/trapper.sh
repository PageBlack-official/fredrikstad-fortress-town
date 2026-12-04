#!/bin/sh
# Trapper (Vegar 30.11 21:18): Gemini skriver tegneleddet, peker ut trappene i bildene (én fane, pause), så måles og bygges det lokalt.
# Stopper selv ved Google-kontroll eller to bom på rad. Publiserer bare hvis fila publiser-ja finnes (Vegars ja).
cd "$HOME/sot-maskin/gemini-test" || exit 1
G=../gemini-ligner
PY="$HOME/sot-maskin/py/bin/python"
LOG=trapper.log
PAUSE=${PAUSE:-8}
caffeinate -i -s -w $$ &
echo "START $(date '+%d.%m %H:%M:%S')" > $LOG
printf '%s' 'location.href.slice(0,40)' > oppdrag/url.js
kontroll() { osascript gemini-js.applescript oppdrag/url.js "$1" 2>/dev/null | grep -q 'google.com/sorry'; }

# 1) kodeoppdraget (09): trapper i bygg_maalt.py
cp $G/verktoy/bygg_maalt.py runder/bygg_maalt-v2.py
osascript oppdrag/aktiver-fane.applescript "$PWD/.fane-id-spor" >> $LOG 2>&1
rm -f oppdrag/09-svar.md
/usr/bin/python3 gemini-spor.py oppdrag/09-oppgave.txt oppdrag/09-svar.md $G/verktoy/bygg_maalt.py $G/datalag.py "$G/src/07_vinduer-dører-og-porter.js" maal.py >> $LOG 2>&1
if kontroll .fane-id-spor; then echo "STOPP: Google-kontroll på kodefanen $(date '+%H:%M:%S')" >> $LOG; exit 2; fi
if [ -s oppdrag/09-svar.md ] && MINANDEL=0.8 /usr/bin/python3 oppdrag/04-bruk.py oppdrag/09-svar.md >> $LOG 2>&1; then
  echo "KODE levert $(date '+%H:%M:%S')" >> $LOG
else
  echo "KODE ikke tatt i bruk, forrige versjon står $(date '+%H:%M:%S')" >> $LOG
fi
sleep 20

# 2) trappelesingen: én fane, pause mellom bildene
mkdir -p trapper
bom=0; n=0
for b in $(cat trapper-bilder.txt); do
  ut="trapper/$(basename "$b" .jpg).json"
  if [ -f "$ut" ] && grep -q '"status": "lest"' "$ut"; then continue; fi
  GEMINI_DEL=0 GEMINI_FANE=.fane-id-0 GEMINI_UT=trapper GEMINI_OPPGAVE="$PWD/trapper-oppgave.txt" /usr/bin/python3 gemini-les.py "$b" >> trapper-les.log 2>&1
  if [ -f "$ut" ] && grep -q '"status": "lest"' "$ut"; then bom=0; n=$((n+1)); else bom=$((bom+1)); fi
  if kontroll .fane-id-0; then echo "STOPP: Google-kontroll etter $n bilder $(date '+%H:%M:%S')" >> $LOG; exit 2; fi
  if [ $bom -ge 2 ]; then echo "STOPP: to bom på rad etter $n bilder $(date '+%H:%M:%S')" >> $LOG; exit 3; fi
  [ $n -gt 0 ] && [ $((n % 25)) -eq 0 ] && [ $bom -eq 0 ] && echo "LEST $n $(date '+%H:%M:%S')" >> $LOG
  sleep $PAUSE
done
echo "LESING FERDIG, $n nye $(date '+%H:%M:%S')" >> $LOG

# 3) mål, velg, bygg lokalt
$PY maal.py maal >> $LOG 2>&1
$PY maal.py test 0 >> $LOG 2>&1
$PY velg.py >> $LOG 2>&1
(cd $G && MAALT=../gemini-test/maalt-inn $PY verktoy/bygg_maalt.py > ../gemini-test/maalt-bygg.log 2>&1; echo "BYGG rc=$? $(date '+%H:%M:%S')" >> ../gemini-test/$LOG)
grep 'TRAPPER\|HOPPET\|MAALT' maalt-bygg.log >> $LOG
if grep -q 'rc=0' $LOG && [ -f publiser-ja ]; then sh publiser-lest.sh >> $LOG 2>&1; fi
echo "SLUTT $(date '+%d.%m %H:%M:%S')" >> $LOG
