#!/bin/sh
# Rolig kjøring etter Google-kontrollen 30.11: én fane om gangen, pause mellom bildene.
# Stopper selv ved kontrollside (google.com/sorry) eller to bom på rad. Omgår ingenting. Publiserer ingenting.
cd "$HOME/sot-maskin/gemini-test" || exit 1
G=../gemini-ligner
PY="$HOME/sot-maskin/py/bin/python"
LOG=rolig.log
PAUSE=${PAUSE:-8}
caffeinate -i -s -w $$ &
echo "START $(date '+%d.%m %H:%M:%S')" > $LOG
printf '%s' 'location.href.slice(0,40)' > oppdrag/url.js
kontroll() { osascript gemini-js.applescript oppdrag/url.js "$1" 2>/dev/null | grep -q 'google.com/sorry'; }

# 1) kodeoppdraget (07): leddet som legger målte elementer inn i kartet
if [ ! -f $G/verktoy/bygg_maalt.py ]; then
  V=""
  for f in $G/datalag.py $G/verktoy/bygg_merknader.py $G/verktoy/vinduer_regler.py $G/verktoy/streetview_fasader.py $G/verktoy/vegger.py $G/verktoy/bygg_lest.py $G/verktoy/husark_maal.py maal.py maalt/bnr-193918239.json oppdrag/03-skudd.json; do
    [ -f $f ] && V="$V $f"
  done
  osascript oppdrag/aktiver-fane.applescript "$PWD/.fane-id-spor" >> $LOG 2>&1
  rm -f oppdrag/07-svar.md
  /usr/bin/python3 gemini-spor.py oppdrag/07-oppgave.txt oppdrag/07-svar.md $V >> $LOG 2>&1
  if kontroll .fane-id-spor; then echo "STOPP: Google-kontroll på kodefanen $(date '+%H:%M:%S')" >> $LOG; exit 2; fi
  [ -s oppdrag/07-svar.md ] && MINANDEL=0 /usr/bin/python3 oppdrag/04-bruk.py oppdrag/07-svar.md >> $LOG 2>&1
  if [ -f $G/verktoy/bygg_maalt.py ]; then
    echo "KODE levert $(date '+%H:%M:%S')" >> $LOG
    $PY maal.py maal >> $LOG 2>&1
    (cd $G && $PY verktoy/bygg_maalt.py > ../gemini-test/maalt-bygg.log 2>&1; echo "PRØVEBYGG rc=$? $(date '+%H:%M:%S')" >> ../gemini-test/$LOG)
  else
    echo "KODE mangler $(date '+%H:%M:%S')" >> $LOG
  fi
  sleep 20
fi

# 2) lesingen: én fane, pause mellom bildene
bom=0; n=0
for b in $(cat bokser-resten.txt); do
  ut="bokser/$(basename "$b" .jpg).json"
  if [ -f "$ut" ] && grep -q '"status": "lest"' "$ut"; then continue; fi
  GEMINI_DEL=0 GEMINI_FANE=.fane-id-0 GEMINI_UT=bokser GEMINI_OPPGAVE="$PWD/bokser-oppgave.txt" /usr/bin/python3 gemini-les.py "$b" >> bokser-rolig.log 2>&1
  if [ -f "$ut" ] && grep -q '"status": "lest"' "$ut"; then bom=0; n=$((n+1)); else bom=$((bom+1)); fi
  if kontroll .fane-id-0; then echo "STOPP: Google-kontroll etter $n bilder $(date '+%H:%M:%S')" >> $LOG; exit 2; fi
  if [ $bom -ge 2 ]; then echo "STOPP: to bom på rad etter $n bilder $(date '+%H:%M:%S')" >> $LOG; exit 3; fi
  [ $n -gt 0 ] && [ $((n % 25)) -eq 0 ] && [ $bom -eq 0 ] && echo "LEST $n $(date '+%H:%M:%S')" >> $LOG
  sleep $PAUSE
done
echo "LESING FERDIG, $n nye $(date '+%H:%M:%S')" >> $LOG

# 3) mål og bygg lokalt
$PY maal.py maal >> $LOG 2>&1
$PY maal.py test 0 >> $LOG 2>&1
if [ -f $G/verktoy/bygg_maalt.py ]; then
  (cd $G && $PY verktoy/bygg_maalt.py > ../gemini-test/maalt-bygg.log 2>&1; echo "BYGG rc=$? $(date '+%H:%M:%S')" >> ../gemini-test/$LOG)
fi
echo "SLUTT $(date '+%d.%m %H:%M:%S')" >> $LOG
