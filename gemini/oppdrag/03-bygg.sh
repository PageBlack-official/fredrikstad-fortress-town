#!/bin/sh
# Etter oppdrag 03: ta svaret i bruk, omform alle lesingene, bygg lest. Lokalt, ingenting publiseres.
cd "$HOME/sot-maskin/gemini-test" || exit 1
echo "START $(date '+%H:%M:%S')" > oppdrag/03-bygg.log
/usr/bin/python3 oppdrag/03-bruk.py >> oppdrag/03-bygg.log 2>&1
echo "BRUKT $(date '+%H:%M:%S') rc=$?" >> oppdrag/03-bygg.log
/usr/bin/python3 skjema-til-merknad.py skudd-alle.json > merknader-gemini.ny 2> etter-omform.log
rc=$?
echo "OMFORMET $(date '+%H:%M:%S') rc=$rc" >> oppdrag/03-bygg.log
[ $rc -eq 0 ] && mv merknader-gemini.ny merknader-gemini.json
"$HOME/sot-maskin/py/bin/python" lest-bygg.py > etter-bygg.log 2>&1
echo "BYGD $(date '+%H:%M:%S') rc=$?" >> oppdrag/03-bygg.log
