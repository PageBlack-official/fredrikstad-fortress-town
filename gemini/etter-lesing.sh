#!/bin/sh
# Etter hele-byen.sh: les de som feilet en gang til, omform, bygg lest. Alt lokalt, ingenting publiseres.
cd "$HOME/sot-maskin/gemini-test" || exit 1
echo "START $(date '+%H:%M:%S')" > etter.log
while pgrep -f hele-byen.sh >/dev/null; do sleep 5; done
echo "LESING1 FERDIG $(date '+%H:%M:%S')" >> etter.log
/usr/bin/python3 gemini-les.py sv-alle/*.jpg > etter-les2.log 2>&1
echo "LESING2 FERDIG $(date '+%H:%M:%S')" >> etter.log
/usr/bin/python3 skjema-til-merknad.py skudd-alle.json > merknader-gemini.json 2> etter-omform.log
echo "OMFORMET $(date '+%H:%M:%S') rc=$?" >> etter.log
"$HOME/sot-maskin/py/bin/python" lest-bygg.py > etter-bygg.log 2>&1
echo "BYGD $(date '+%H:%M:%S') rc=$?" >> etter.log
