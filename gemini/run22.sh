#!/bin/sh
# Oppdrag 22: Gemini lager testkroken window.__treff + verktoy/treff.mjs. Så spør vi kartet hva stripene under Provianthus-plattformen er. Publiserer ikke.
cd "$HOME/sot-maskin/gemini-test" || exit 1
G=../gemini-ligner
PY="$HOME/sot-maskin/py/bin/python"
LOG=oppdrag/22.log
caffeinate -i -s -w $$ &
echo "START $(date '+%d.%m %H:%M:%S')" > $LOG
cp $G/src/15_loop.js runder/15_loop-foer-oppdrag22.js
[ -f oppdrag/22-krok.py ] || echo "# venter på oppdrag 22" > oppdrag/22-krok.py
printf '%s' 'location.href.slice(0,40)' > oppdrag/url.js
osascript oppdrag/aktiver-fane.applescript "$PWD/.fane-id-spor" >> $LOG 2>&1
rm -f oppdrag/22-svar.md
/usr/bin/python3 gemini-spor.py oppdrag/22-oppgave.txt oppdrag/22-svar.md $G/src/00_oppsett.js $G/src/15_loop.js $G/src/16_interaksjon.js $G/verktoy/gatekamera.mjs >> $LOG 2>&1
echo "SVAR $(date '+%H:%M:%S')" >> $LOG
if osascript gemini-js.applescript oppdrag/url.js .fane-id-spor 2>/dev/null | grep -q 'google.com/sorry'; then echo "STOPP: Google-kontroll" >> $LOG; exit 2; fi
if [ ! -s oppdrag/22-svar.md ]; then echo "STOPP: ikke noe svar fra Gemini" >> $LOG; exit 2; fi
head -c 500 oppdrag/22-svar.md | tr '\n' ' ' >> $LOG; echo >> $LOG
MINANDEL=0 /usr/bin/python3 oppdrag/04-bruk.py oppdrag/22-svar.md >> $LOG 2>&1 || { echo "STOPP: svaret kunne ikke tas i bruk" >> $LOG; exit 3; }
$PY oppdrag/22-krok.py >> $LOG 2>&1 || { echo "STOPP: krokskriptet feilet, 15_loop.js satt tilbake" >> $LOG; cp runder/15_loop-foer-oppdrag22.js $G/src/15_loop.js; exit 4; }
(cd $G && MAALT=../gemini-test/maalt-inn MAALT_TVING="$(cat ../gemini-test/tving-ider.txt)" $PY verktoy/bygg_maalt.py > ../gemini-test/maalt-bygg.log 2>&1; echo "BYGG rc=$? $(date '+%H:%M:%S')" >> ../gemini-test/$LOG)
$PY oppdrag/kamera20.py krok >> $LOG 2>&1
export PW_GPU=1 PW_MODUL="$HOME/sot-maskin/repo/node_modules/playwright/index.js" BREDDE=900 HOYDE=900 PATH="/usr/local/bin:$PATH"
(cd $G && node verktoy/treff.mjs ut/lest/index.html ../gemini-test/kontroll-prov/standpunkter.json prov-striper 405,390 460,390 515,390 330,390 > ../gemini-test/oppdrag/22-treff.json 2> ../gemini-test/oppdrag/22-treff.err; echo "TREFF rc=$? $(date '+%H:%M:%S')" >> ../gemini-test/$LOG)
wc -c oppdrag/22-treff.json >> $LOG; tail -3 oppdrag/22-treff.err | cut -c1-300 >> $LOG
echo "SLUTT $(date '+%d.%m %H:%M:%S')" >> $LOG
