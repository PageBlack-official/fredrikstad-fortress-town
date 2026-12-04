#!/bin/sh
# alle_sm.sh <id ...>: under låsen: kopier/godkjenn arkene i tegnusett2-bygg, bygg én gang, modellen fra fire skråretninger per hus, ark skråfoto | modell (NR i env, standard 9)
export PATH=$HOME/sot-maskin/py/bin:$HOME/sot-maskin/node/bin:$PATH
V=$HOME/sot-maskin/tegnusett2-verktoy
L=/tmp/tegnusett2-bygg.lock; n=0
until mkdir $L 2>/dev/null; do sleep 2; n=$((n+1)); [ $n -gt 900 ] && { echo "låsen henger"; exit 1; }; done
trap 'rmdir $L' EXIT
cd $HOME/sot-maskin/tegnusett2-bygg || exit 1
python3 $V/forbered_bygg.py 2>&1 | grep -E "IKKE|godkjent i" | tail -8
if python3 bygg.py enkel > /tmp/tegnusett2-bygg-siste.log 2>&1; then
  sed -i "" "s/smoothstep(380.,600.,rr)/smoothstep(3800.,6000.,rr)/" ut/enkel/index.html
  for i in "$@"; do python3 $V/skraa_mod.py $i $V/sm/$i ${D:-45} ${O:-45} ${PI:-45} >/dev/null 2>&1 || echo skraa_mod feilet $i; python3 $V/skraa_ark.py $i ${NR:-9}; done
else
  echo BYGGING STOPPET; tail -5 /tmp/tegnusett2-bygg-siste.log
fi
