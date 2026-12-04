#!/bin/sh
# ark.sh <id> <del> [del ...]   (env: NR=1 gir <id>-1-<del>.jpg, BAK, OYE, MERKE, NOTE, SKJUL)
# Holder låsen over hele løpet: kopierer ALLE rev7-arkene inn i geometri9-bygg, godkjenner i kopien de som har fasader og går gjennom legg_paa_husark,
# bygger (et ark som stopper byggingen settes ugodkjent i kopien og meldes), lastetest, tegner foto | modell.
export PATH=$HOME/sot-maskin/py/bin:$PATH
L=/tmp/geometri9-bygg.lock; n=0
until mkdir $L 2>/dev/null; do sleep 2; n=$((n+1)); [ $n -gt 900 ] && { echo "låsen henger"; exit 1; }; done
trap 'rmdir $L' EXIT
cd $HOME/sot-maskin/geometri9-bygg || exit 1
python3 $HOME/sot-maskin/geometri9-verktoy/forbered_bygg.py 2>&1 | grep -v '^$' | grep -E 'IKKE|godkjent i' | tail -16
for i in 1 2 3 4 5 6 7 8; do
  if python3 bygg.py enkel > /tmp/geometri9-bygg-siste.log 2>&1; then break; fi
  ID0=$(grep -o 'husark [a-z0-9-]*' /tmp/geometri9-bygg-siste.log | head -1 | cut -d' ' -f2)
  [ -z "$ID0" ] && { echo BYGGING STOPPET; tail -8 /tmp/geometri9-bygg-siste.log; exit 1; }
  echo "$ID0 IKKE godkjent i kopien, stopper byggingen: $(grep -o "husark $ID0.*" /tmp/geometri9-bygg-siste.log | head -1 | cut -c1-300)"
  python3 -c "import json;f='kilder/husark/$ID0.json';a=json.load(open(f));a['godkjent']['ja']=False;json.dump(a,open(f,'w'),ensure_ascii=False,indent=1)"
done
sed -i "" "s/smoothstep(380.,600.,rr)/smoothstep(3800.,6000.,rr)/" ut/enkel/index.html
cp $HOME/sot-maskin/vinduer-2411/kilder/husregister/omriss_dom.json kilder/husregister/; node verktoy/last-test.mjs ut/enkel/index.html 2>&1 | tail -1


for it in "$@"; do ID=$(echo $it | cut -d: -f1); NRx=$(echo $it | cut -d: -f2); D=$(echo $it | cut -d: -f3)
  NR=$NRx python3 $HOME/sot-maskin/geometri9-verktoy/kontroll.py $ID $D; done
