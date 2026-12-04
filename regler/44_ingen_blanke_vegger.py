"""Regel (02.11, avvik A13): ingen fri vegg på minst 3 m står uten vinduer, med mindre en kilde sier at den er blank.
Vegar via koordinator 02.11: «En blank vegg på et hus som har vinduer på de andre sidene er feil.»
Årsaken: fasadeverktøyene ga vinduer bare til vegger de hadde en kilde for (tegningen, Street View) eller til hus merket «antatt»;
hus fra tegningen med vegger tegningen ikke viser (bnr-16308102, Voldporten, bnr-194006187, Det nye rådhus …) og hus uten
fasadekilde (bnr-193972306, bnr-193972446) fikk blanke vegger. verktoy/blanke_vegger.py gir dem vinduer i husets egen rytme.
Regelen kjører samme sjekk som verktøyet (blanke_vegger.beregn) på dataene slik kartet viser dem, og er rød når den finner noe.
Blank etter kilde (tegningen, merknad, Street View) teller ikke. Rød også når et vindu står over takfoten uten å høre til en ark
(rader lest mot en eldre høyde, datalag.hoyden_styrer tar dem ut).
"""
import sys
from _felles import *
sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT, 'verktoy'))
import blanke_vegger as BV  # noqa: E402

import datalag, math  # noqa: E402
# Husregisteret (PAG-1738, Vegar 21.11: «ingen gjetting»): en vegg ingen kilde viser, tegnes nøkternt og står som ukjent i
# registeret (datalag.legg_paa_register, felt register_ukjent). Den er ikke lenger feil; den er en jobb (husark eller kilde).
# Feil er en blank vegg på et hus registeret ikke kjenner som ukjent, og en utfyllingsregel som står i kjeden igjen.
import husregister as HR  # noqa: E402
UKJENT = {b['id'] for b in HR.registerhus()}   # husene registeret eier: en vegg uten kilde der er ukjent, ikke feil
nye, logg = BV.beregn()
ARK = set(datalag.husark_ark())
# PAG-1831 (Vegar 24.11, valg A): like streng som v39. Hus uten godkjent husark har utfylling-v39 (midlertidig) på veggene som
# ingen kilde viser (datalag.legg_paa_utfylling), så en blank fri vegg der er feil igjen, også på hus registeret kjenner.
# Godkjent husark (Fable-mottak 24.11 07:20): et godkjent ark betyr at fasadene som ble lest er riktige, ikke at vegger ingen har
# lest er blanke. Per vegg: blank og lest i arket = blank etter kilde; blank uten lesning = rød (verktoy/vegglesning.py).
import vegglesning as VL  # noqa: E402
# Delene (deler[], «<id>~<n>», PAG-1894): en blank vegg som delens felt_kilder.vegger sier ikke er sett, er ukjent, ikke feil.
DIS = VL.blanke_deler_ikke_sett()
feil = []
# Mur-deler (deler[].type «mur», PAG-1898 GODKJENN 10, Fable 26.11: plankeveggen pb-67~1, plankeporten bnr-193867855~1): en mur eller
# plankevegg er ikke et hus. Den har ingen vinduer, så en blank vegg der er blank etter kilde (arket sier at delen er en mur), og en port
# eller dør i muren kan gå helt opp til murens topp (takfoten er murens høyde).
_ALLE = datalag.alle()['bygg']
MUR = {b['id'] for b in _ALLE if (b.get('husdel') or {}).get('type') == 'mur'}
# Glassveranda (deler[].glass, PAG-1978): veggene i delen er glass i ramme, ikke blanke. Kilden er delens felt_kilder.glass.
GLASS = {b['id'] for b in _ALLE if b.get('glass')}
mur_blank = []
for i, n, v, _ in logg:
    if i in ARK:
        continue
    if i in MUR:
        mur_blank.append(f"  mur {i}: {v} blanke vegger, blank etter kilde (deler[].type mur)")
        continue
    if i in GLASS:
        mur_blank.append(f"  glass {i}: {v} vegger uten vinduer er glassveranda etter kilde (deler[].glass)")
        continue
    k = len(DIS.get(i, []))
    if v - k > 0:
        feil.append(f"FEIL {i} ({n or ''}): {v - k} blanke frie vegger" + (f" ({k} til ikke sett etter arket)" if k else ''))
BG = VL.blanke_godkjent()
NAVN = {i: n for i, n, _, _ in logg}
ukjent_ark = [f"  del {i}: blank vegg {a}° {L:.1f} m, ikke sett etter arket (deler[].felt_kilder.vegger «{t[:80]}»)"
              for i, rs in sorted(DIS.items()) for a, L, t in rs]
for i, rs in sorted(BG.items()):
    for r, st in rs:
        hvor = f"vegg {r['az']}° {r['w']['L']:.1f} m"
        if st == 'uten':
            feil.append(f"FEIL {i} ({NAVN.get(i) or ''}): godkjent husark, blank fri {hvor} uten lesning i arket")
        elif st == 'ikke_sett':
            ukjent_ark.append(f"  husark {i}: blank {hvor}, ikke sett etter arket (felt_kilder.vegger_ikke_sett «{r['ikke_sett'][:80]}»)")
        else:
            ukjent_ark.append(f"  husark {i}: blank {hvor}, blank etter kilde (" +
                              (f"lest: {', '.join(r['fasader'])}" if st == 'lest' else f"«{r['kilde_blank'][:80]}»") + ')')
ukjent = []
k = open(os.path.join(ROT, 'verktoy', 'bygg_kjede.py'), encoding='utf8').read()
for v in ('blanke_vegger.py', 'vinduer_regler.py'):
    if f"'verktoy/{v}'" in k: feil.append(f'FEIL verktoy/{v} (utfyllingsregel) står i kjeden')
# vinduer over takfoten (A13): rader fra en eldre høyde som står i lufta over gesimsen
over = []
for b in _ALLE:
    if b.get('skjul') or b.get('kirke'): continue
    ark = b.get('arker') or []
    # husark (PAG-1724): vinduer i en frontispis og i en gavlvegg der taket står over vinduet (halvvalm, gavl over takfoten) står der med vilje
    def i_front(v):
        return any(abs((v[0] - F['a'][0]) * F['n'][1] - (v[1] - F['a'][1]) * F['n'][0]) <= math.hypot(F['b'][0] - F['a'][0], F['b'][1] - F['a'][1]) + 0.1
                   and abs((v[0] - F['a'][0]) * F['n'][0] + (v[1] - F['a'][1]) * F['n'][1]) < 0.3 for F in b.get('frontispiser') or [])
    def i_gavl(v):
        t = datalag.tak_t(b, v[0] - v[5] * 0.4, v[1] - v[6] * 0.4)
        return b.get('husark') is not None and t is not None and v[2] + v[8] / 2 <= b['h'] + t * (b.get('th') or 0.82) - 0.1
    def i_mur(v):   # port/dør i en mur-del opp til murens topp (PAG-1898)
        return b['id'] in MUR and v[9] in (1, 2) and v[2] + v[8] / 2 <= b['h'] + 0.05
    n = sum(1 for v in (b.get('vind') or []) if v[9] != 3 and v[2] + v[8] / 2 > b['h'] - 0.1 and not any(math.hypot(v[0] - a[0], v[1] - a[1]) < 1.5 for a in ark)
            and not i_front(v) and not i_gavl(v) and not i_mur(v))
    if n: over.append(f"FEIL {b['id']} ({b.get('navn') or ''}): {n} vinduer over takfoten")
feil += over
rapport('44_ingen_blanke_vegger', not feil, [f"{sum(1 for l in logg if l[0] not in ARK and l[0] not in MUR and l[0] not in GLASS and l[2] > len(DIS.get(l[0], [])))} hus uten godkjent husark med blanke frie vegger uten kilde; "
                                             f"{sum(1 for rs in BG.values() for _, st in rs if st == 'uten')} blanke frie vegger uten lesning på godkjente husark; "
                                             f"{sum(1 for rs in BG.values() for _, st in rs if st == 'ikke_sett') + sum(len(v) for v in DIS.values())} blanke vegger ikke sett etter arket (ukjent, ikke feil); "
                                             f"{sum(1 for l in ukjent_ark if 'blank etter kilde' in l)} blanke vegger etter kilde på godkjente husark; "
                                             f"{len(mur_blank)} mur- og glassdeler med vegger uten vinduer (etter kilde)"] + feil + ukjent_ark + mur_blank)
