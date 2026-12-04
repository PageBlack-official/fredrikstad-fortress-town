#!/bin/sh
# Forsøk: hva tegner de tre stripene under kanonplattformen? Bygger to varianter (uten kanoner/benk, uten hele plattformen), tar bilde, setter husarket tilbake.
cd "$HOME/sot-maskin/gemini-test" || exit 1
G=../gemini-ligner; PY="$HOME/sot-maskin/py/bin/python"; LOG=oppdrag/20-forsok.log
A=$G/kilder/husark/bnr-193870317.json
cp $A runder/husark-bnr-193870317-foer-forsok20.json
echo "START $(date '+%H:%M:%S')" > $LOG
for V in kanoner plattform; do
  cp runder/husark-bnr-193870317-foer-forsok20.json $A
  V=$V /usr/bin/python3 - <<'EOF'
import json, os
p = os.path.expanduser('~/sot-maskin/gemini-ligner/kilder/husark/bnr-193870317.json')
a = json.load(open(p))
if os.environ['V'] == 'kanoner':
    a['hus']['plattform'].pop('kanoner', None); a['hus']['plattform'].pop('benk', None)
else:
    a['hus'].pop('plattform', None)
json.dump(a, open(p, 'w'), ensure_ascii=False, indent=1)
EOF
  (cd $G && MAALT=../gemini-test/maalt-inn MAALT_TVING="$(cat ../gemini-test/tving-ider.txt)" $PY verktoy/bygg_maalt.py > ../gemini-test/oppdrag/20-forsok-bygg.log 2>&1; echo "BYGG $V rc=$? $(date '+%H:%M:%S')" >> ../gemini-test/$LOG)
  $PY oppdrag/kamera20.py forsok-$V >> $LOG 2>&1
  /usr/bin/python3 -c "
from PIL import Image
import os
im=Image.open(os.path.expanduser('~/Claude/prov-forsok-$V.jpg')); im.crop((250,250,700,550)).save(os.path.expanduser('~/Claude/prov-forsok-$V-1.jpg'),quality=85)"
done
cp runder/husark-bnr-193870317-foer-forsok20.json $A
echo "HUSARK SATT TILBAKE $(date '+%H:%M:%S')" >> $LOG
cmp -s runder/husark-bnr-193870317-foer-forsok20.json $A && echo "likt med før" >> $LOG
echo "SLUTT (ut/lest er nå bygd UTEN plattform: bygg på nytt før publisering)" >> $LOG
