"""Kjeden for byggene i fast rekkefølge (LESMEG: «Byggene: kjeden»). Hvert steg flytter sine rettelser bakerst, så
rekkefølgen avgjør hvem som vinner: grunnmur < id < husdeling < rene tak < høyde < regler < Street View < tegning (håndkobling, så kontrollkoblingen: kilder/fasade-kobling-kontroll.json fra kontroll.py avvik) < ortofoto-tak < takfarge (per takflate, etter de rene takene) < veggfarge < fasadesegmenter < sokkel fra Street View < merknader < former fra tegningen
< landemerker < blanke frie vegger (blanke_vegger.py, 02.11) < hus med eget fasadeverktøy (datalag.EGNE_FASADER: Kaserna, verktoy/kaserna.py, 02.11) < gatevandringen (gate_avlesning.py, 06.11: nyeste kilde, sjekket mot riktig hus i samme bilde) (fasade_former.py og landemerker.py stod ikke i kjeden før 30.10, så linjene deres ble liggende foran og overstyrt).

    python3 verktoy/bygg_kjede.py            alt etter grunnmur.py (grunnmuren tar ~8 min; kjør den selv når omrissene endres)
    python3 verktoy/bygg_kjede.py --grunnmur alt, også grunnmur.py
"""
import subprocess, sys, os
ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEG = [['verktoy/bakke_dtm.py'], ['verktoy/grunnmur.py'], ['verktoy/id_flytt.py'], ['verktoy/husdeling.py'], ['verktoy/tak_enkel.py'], ['-I', 'rapport/hoyder/hent.py'], ['-I', 'rapport/hoyder/legg_inn.py'],
        ['verktoy/sv_kobling.py'], ['verktoy/streetview_fasader.py'], ['verktoy/streetview_farger.py'],
        ['verktoy/fasade_tegning.py', 'les_fra_kontroll'], ['verktoy/fasade_tegning.py', 'legg_inn'], ['verktoy/tak_fra_ortofoto.py'], ['verktoy/tak_farge.py'], ['verktoy/vegg_nye.py'], ['verktoy/fasadesegmenter.py'], ['verktoy/sokkel.py'], ['verktoy/bygg_merknader.py'],
        ['verktoy/fasade_former.py'], ['verktoy/landemerker.py'], ['verktoy/kaserna.py'], ['verktoy/register.py', 'kort'], ['verktoy/virksomheter_plassert.py'], ['verktoy/gate_avlesning.py'], ['verktoy/fasade_rett.py'], ['verktoy/avdobling.py']]
# Husregisteret (PAG-1738, Vegar 21.11: «ingen gjetting»): utfyllingsreglene vinduer_regler.py (rytme på antatte hus) og
# blanke_vegger.py (frie blanke vegger i husets rytme) står ikke lenger i kjeden. Linjene vinduer_regler.py skrev før, ligger i
# rettelseslaget, men datalag.legg_paa_register tegner dem ikke (opphavet leses av husregister.py). Regel 44 er rød om de kommer tilbake.
# blanke_vegger.py flyttet hit (PAG-1496): den fyller frie blanke vegger i husets rytme og må kjøre ETTER alle fasadekildene
# (gate_avlesning/fasade_rett), så vegger som en re-lest/målt fasade lot stå tomme (bnr-193868452 vegg 6) også blir fylt.
# verktøy som bygger på resultatet av alle de andre (blanke_vegger.py leser vinduene de andre har satt), tas ut før kjeden går,
# så de tidligere stegene ikke ser forrige kjørings linjer og kjeden gir det samme hver gang (regel 39, 02.11)
sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT, 'verktoy'))
import datalag, blanke_vegger, fasade_rett, avdobling  # noqa: E402
# fasade_rett.py (sist i kjeden, 07.11) setter vind på lest vegg; uten dette så streetview_fasader forrige kjørings vinduer (regel 39)
# avdobling.py (helt sist) skyver overlappende vinduer fra hverandre og leser alle de foregående stegenes vind; samme grunn (regel 39)
# PAG-1738: blanke_vegger.py kjører ikke lenger, så linjene den skrev, tas ut for godt – unntatt på hus med godkjent husark: der
# eier arket huset, og det som stod på veggene arket ikke leser (behold_ulest), skal stå som da arket ble godkjent
ARK = set(datalag.husark_ark())
FOER = datalag.les('rettelser')   # håndlinjene (under): hvem som vant før kjøringen
datalag.skriv_rettelser([r for r in datalag.les('rettelser') if r.get('grunn') not in (fasade_rett.GRUNN, avdobling.GRUNN)
                         and not (r.get('grunn') == blanke_vegger.GRUNN and r.get('id') not in ARK)])
for s in STEG:
    if s[0] == 'verktoy/grunnmur.py' and '--grunnmur' not in sys.argv:
        continue
    r = subprocess.run([sys.executable] + s, cwd=ROT, capture_output=True, text=True)
    siste = (r.stdout.strip().splitlines() or [''])[-1]
    print(f"{'OK  ' if r.returncode == 0 else 'FEIL'} {' '.join(s):40s} {siste[:150]}")
    if r.returncode:
        print(r.stderr[-1500:]); sys.exit(1)
# Håndlinjene (PAG-1738): linjer et menneske eller en agent skrev for hånd (hvem er ikke Claude, og ingen kjedesteg skrev dem).
# Kjedestegene flytter sine linjer bakerst, så en ny kjøring begravde dem under kjedelinjene (Fables Isegranhus 17.11 ble
# overskrevet av tak_enkel). Nå: en håndlinje som var den gjeldende for sitt felt før kjøringen, legges bakerst og gjelder
# fortsatt; en som var overstyrt, legges først og forblir overstyrt. Kjøringen endrer altså aldri hvem av hånd og kjede som vinner.
def _hand(r):
    return r.get('hvem') not in ('Claude', None) and not str(r.get('grunn', '')).startswith('Gatevandring')
def _nokkel(r):
    return (r.get('emne'), r.get('id'), r.get('felt') if r.get('op') == 'sett' else r.get('op'))
siste = {}
for j, r in enumerate(FOER):
    siste[_nokkel(r)] = j
vant = [r for j, r in enumerate(FOER) if _hand(r) and siste[_nokkel(r)] == j]
R = datalag.les('rettelser')
taper = [r for r in R if _hand(r) and r not in vant]
datalag.skriv_rettelser(taper + [r for r in R if not _hand(r)] + [r for r in R if _hand(r) and r in vant])
print(f"OK   håndlinjene                               {len(vant)} gjeldende lagt bakerst, {len(taper)} overstyrte først")
