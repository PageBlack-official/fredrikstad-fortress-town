#!/bin/sh
# Oppdrag 21: Gemini leser bakke-/terrengtegnerne og finner hva som tegner de tre stripene under Provianthus-plattformen. Publiserer ikke.
cd "$HOME/sot-maskin/gemini-test" || exit 1
G=../gemini-ligner
PY="$HOME/sot-maskin/py/bin/python"
LOG=oppdrag/21.log
caffeinate -i -s -w $$ &
echo "START $(date '+%d.%m %H:%M:%S')" > $LOG
mkdir -p runder/src-foer-oppdrag21; cp $G/src/03_*.js $G/src/04_*.js $G/src/08_*.js $G/src/17_*.js $G/src/19_*.js $G/src/09_*.js runder/src-foer-oppdrag21/
[ -f oppdrag/21-striper.py ] || echo "# venter på oppdrag 21" > oppdrag/21-striper.py
cp "$HOME/Claude/prov-foer-1.jpg" oppdrag/21-striper-bilde.jpg
printf '%s' 'location.href.slice(0,40)' > oppdrag/url.js
osascript oppdrag/aktiver-fane.applescript "$PWD/.fane-id-spor" >> $LOG 2>&1
rm -f oppdrag/21-svar.md
/usr/bin/python3 gemini-spor.py oppdrag/21-oppgave.txt oppdrag/21-svar.md oppdrag/21-striper-bilde.jpg $G/src/03_*.js $G/src/08_*.js $G/src/17_*.js $G/src/19_*.js $G/src/04_*.js $G/src/09_*.js >> $LOG 2>&1
echo "SVAR $(date '+%H:%M:%S')" >> $LOG
if osascript gemini-js.applescript oppdrag/url.js .fane-id-spor 2>/dev/null | grep -q 'google.com/sorry'; then echo "STOPP: Google-kontroll" >> $LOG; exit 2; fi
if [ ! -s oppdrag/21-svar.md ]; then echo "STOPP: ikke noe svar fra Gemini" >> $LOG; exit 2; fi
head -c 1500 oppdrag/21-svar.md | tr '\n' ' ' >> $LOG; echo >> $LOG
MINANDEL=0 /usr/bin/python3 oppdrag/04-bruk.py oppdrag/21-svar.md >> $LOG 2>&1 || { echo "STOPP: svaret kunne ikke tas i bruk" >> $LOG; exit 3; }
echo "--- skriptet sier:" >> $LOG
$PY oppdrag/21-striper.py 2>&1 | head -40 | cut -c1-300 >> $LOG
(cd $G && git status --short src | cut -c1-80) >> $LOG
(cd $G && MAALT=../gemini-test/maalt-inn MAALT_TVING="$(cat ../gemini-test/tving-ider.txt)" $PY verktoy/bygg_maalt.py > ../gemini-test/maalt-bygg.log 2>&1; echo "BYGG rc=$? $(date '+%H:%M:%S')" >> ../gemini-test/$LOG)
$PY oppdrag/brytere20.py '' 2>&1 | grep krempiksler >> $LOG
$PY oppdrag/kamera20.py etter21 >> $LOG 2>&1
echo "SLUTT $(date '+%d.%m %H:%M:%S')" >> $LOG
