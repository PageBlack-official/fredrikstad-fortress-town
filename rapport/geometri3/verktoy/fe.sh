#!/bin/sh
# fe.sh foer|etter [id ...]: under låsen, i geometri3-bygg: foer = arkene som på HEAD (ingen kopi), etter = forbered_bygg (GODKJ styrer
# hvilke som godkjennes i kopien). Bygg enkel, tegn modellen fra fire skråretninger per hus (skraa_mod2, trær innen 16 m skjult) -> sm-<fase>/<id>/
export PATH=$HOME/sot-maskin/py/bin:$PATH
V=$HOME/sot-maskin/geometri3-verktoy; F=$1; shift
IDS="$*"; [ -z "$IDS" ] && IDS=$(cat $V/ider.txt)
L=/tmp/geometri3-bygg.lock; n=0
until mkdir $L 2>/dev/null; do sleep 2; n=$((n+1)); [ $n -gt 900 ] && { echo "låsen henger"; exit 1; }; done
trap 'rmdir $L' EXIT
cd $HOME/sot-maskin/geometri3-bygg || exit 1
git checkout -- kilder/husark 2>/dev/null
[ "$F" = etter ] && python3 $V/forbered_bygg.py 2>&1 | grep -E "IKKE|godkjent i" | tail -16
python3 bygg.py enkel > /tmp/geometri3-fe.log 2>&1 || { echo BYGGING STOPPET; tail -5 /tmp/geometri3-fe.log; exit 1; }
sed -i "" "s/smoothstep(380.,600.,rr)/smoothstep(3800.,6000.,rr)/" ut/enkel/index.html
for i in $IDS; do python3 $V/skraa_mod2.py $i $V/sm-$F/$i 45 45 45 >/dev/null 2>&1 || echo "skraa_mod2 feilet $i"; done
git checkout -- kilder/husark ut 2>/dev/null
echo FERDIG $F
