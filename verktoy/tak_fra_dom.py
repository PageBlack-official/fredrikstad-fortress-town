#!/usr/bin/env python3
"""Tak for hele byen: endene på taket fra høydemodellen (oppdrag tak-hele-byen-16122026).

Leser kilder/husregister/tak_dom.json (målt endefall per ende, verktoy/tak_dom.py) og det kartet tegner uten dette laget
(datalag.alle() med TAK_DOM_ENDER=0), og finner hvert hus der målt endeform ≠ tegnet endeform. Per ende: gavl < 0,20 ≤ halvvalm
< 0,55 ≤ valm (grensene i tak_dom). Endefall over 1,0 er usikkert og hoppes over. Forskjellene skrives til kilder/tak-dom-ender.json, som datalag.legg_paa_tak_dom leser.

Halvvalm: inn = endefall × halv bredde (1,0–2,4 m), fall = inn × (møne − takfot) / halv bredde, avrundet til 0,1.
Tegnet endeform: høyden på takflaten 0,3 m inn fra midten av endeveggen, som andel av takets høyde: ≥ 0,9 gavl, ≥ 0,25 halvvalm,
ellers valm.

Hoppes over (står i lista med grunn): kan ikke måles, under 40 piksler, over 30 % under trekroner, møne − takfot under 1,5 m,
sammensatt (fløyer måles hver for seg), Vegars lag (vegar.json takform, Vegars dom), godkjent husark med takform.ender med tall,
og hus der formen er pult/flatt/knekk/vinkel/atrium. En ende som støter mot et nabohus (ingen fri gavl) beholder det kartet tegner.
Runde 2 (oppdrag tak-hele-byen-2, dom 18:56/19:04):
  - DOM-ruta må ha ett tydelig møne: tverrprofilet har sin topp i midtre 70 % av bredden, faller minst 30 % av (møne − takfot)
    mot begge langvegger og stiger ikke igjen (ingen ny topp over 25 %). Ellers hoppes huset over.
  - Omriss delt i flere takkropper fra DOM (geometri_dom.deler) hoppes over: målingen gjelder ikke én kropp.
  - Regel 1: en ende endres bare når skillet er sikkert (gavl ↔ ikke gavl). Tegnet valm/halvvalm og målt valm/halvvalm røres
    ikke («usikkert skille»).
  - Regel 2: en ende som tegnes valm/halvvalm på et hus med godkjent husark røres ikke («husark lest i foto»).

    ~/sot-maskin/py/bin/python verktoy/tak_fra_dom.py [--tørt]
-> kilder/tak-dom-ender.json og rapport/tak-dom/liste.md (--tørt: bare lista). Idempotent: leser alltid kartet uten laget."""
import json, math, os, sys
from collections import Counter

os.environ['TAK_DOM_ENDER'] = '0'
ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT, 'verktoy'))
import numpy as np  # noqa: E402
from shapely.geometry import LineString, Point, Polygon  # noqa: E402
from shapely.strtree import STRtree  # noqa: E402
import datalag  # noqa: E402

TD = os.path.join(ROT, 'kilder', 'husregister', 'tak_dom.json')
UT = datalag.TAK_DOM_FIL
LISTE = os.path.join(ROT, 'rapport', 'tak-dom', 'liste.md')
GAVL, HALV = 0.20, 0.55
MIN_PIKSLER, MIN_TAK, MAKS_TRE = 40, 1.5, 0.30
IKKE_FORM = ('pult', 'flatt', 'knekk', 'vinkel', 'atrium')


def form_av(r):
    return 'gavl' if r < GAVL else ('halvvalm' if r < HALV else 'valm')


def ett_mone(m):
    """None når DOM-ruta har ett tydelig møne på tvers, ellers grunnen."""
    v = np.array([t for t in m.get('tvers') or [] if t is not None], float)
    H = m['mone'] - m['takfot']
    if len(v) < 5 or H <= 0:
        return 'tverrprofilet er for kort'
    n = len(v); k = int(np.argmax(v))
    if not (0.15 * (n - 1) <= k <= 0.85 * (n - 1)):
        return 'toppen står ved langveggen'
    if v[k] - v[:k + 1].min() < 0.3 * H or v[k] - v[k:].min() < 0.3 * H:
        return 'faller ikke mot begge langvegger'
    for s in (v[:k + 1][::-1], v[k:]):
        if float(np.max(s - np.minimum.accumulate(s))) > 0.25 * H:
            return 'to møner'
    return None


def mone_vinkel(x, lr):
    """Vinkelen (grader, 0–90) mellom mønet kartet tegner og den målte lengdeaksen: mønet står vinkelrett på fallet i den største
    takflaten."""
    best = None
    for f in x.get('tak2') or []:
        if len(f) < 3:
            continue
        G = Polygon([q[:2] for q in f])
        if best is None or G.area > best[0]:
            best = (G.area, f)
    if best is None:
        return None
    f = best[1]
    A = np.array([[q[0], q[1], 1.0] for q in f]); z = np.array([q[2] for q in f])
    g = np.linalg.lstsq(A, z, rcond=None)[0][:2]
    if np.linalg.norm(g) < 1e-6:
        return None
    mone = np.array([-g[1], g[0]]) / np.linalg.norm(g)
    return math.degrees(math.acos(min(1.0, abs(float(mone @ lr)))))


def tegnet_ende(x, xy, inn_retning, B):
    """Formen kartet tegner i enden: høyeste takpunkt på tvers av enden, 0,3 m inn fra endeveggen, som andel av takets høyde."""
    tak = x.get('tak2') or []
    if not tak:
        return None
    tmax = max(q[2] for f in tak for q in f) or 1.0
    P = Polygon(x['p']).buffer(0); Pi = P.buffer(-0.05)
    tv = np.array([-inn_retning[1], inn_retning[0]])
    # gå inn fra målt endepunkt til første tverrlinje inne i omrisset (DOM-rektangelet og omrisset ligger ikke helt oppå hverandre)
    for d in np.arange(-1.0, 3.01, 0.1):
        pts = [np.array(xy) + inn_retning * d + tv * w for w in np.arange(-B / 2, B / 2 + 0.01, 0.25)]
        inne = [q for q in pts if Pi.contains(Point(*q))]
        if len(inne) >= max(3, len(pts) // 3):
            ts = [datalag.tak_t(x, *(q + inn_retning * 0.3)) or 0.0 for q in inne]
            r = max(ts) / tmax
            return 'gavl' if r >= 0.9 else ('halvvalm' if r >= 0.25 else 'valm')
    return None


def mot_nabo(x, xy, langs_retning, B, tre, polys, ider):
    """True når endeveggen står mot et annet hus (fri gavl mangler): et annet omriss innen 0,5 m dekker over 1 m av veggen."""
    tv = np.array([-langs_retning[1], langs_retning[0]])
    a = np.array(xy) - tv * B * 0.4; b = np.array(xy) + tv * B * 0.4
    L = LineString([a, b]).buffer(0.5, cap_style=2)
    for i in tre.query(L):
        if ider[i] == x['id'] or ider[i].split('~')[0] == x['id'].split('~')[0]:
            continue
        if polys[i].intersection(L).area > 0.5:
            return True
    return False


def main(tort=False):
    TDH = json.load(open(TD, encoding='utf8'))['hus']
    A = datalag.alle()
    bygg = [x for x in A['bygg'] if not x.get('skjul') and len(x.get('p') or []) > 2]
    ind = {x['id']: x for x in bygg}
    polys = [Polygon(x['p']).buffer(0) for x in bygg]; ider = [x['id'] for x in bygg]; tre = STRtree(polys)
    vegar = {r['id'] for r in datalag.vegar_linjer() if r['felt'] == 'takform'}
    dom = set(datalag.dom_hus())
    god = datalag.husark_ark()
    ut, rader, hopp, hende = {}, [], Counter(), Counter()

    def navn(id_):
        x = ind.get(id_) or {}
        return (x.get('navn') or x.get('adresse') or '').replace('|', '/')[:40]

    for id_, m in sorted(TDH.items()):
        x = ind.get(id_)
        grunn = None
        if x is None:
            grunn = 'ikke i kartet (skjult eller slått sammen)'
        elif id_ in vegar or id_ in dom:
            grunn = 'Vegars lag (takform i vegar.json / dom)'
        elif m.get('status') != 'målt':
            g = str(m.get('grunn', ''))
            grunn = ('over 30 % under trekroner' if 'trekroner' in g else 'kan ikke måles: ' + g[:60])
        elif str(m.get('form', '')).startswith('fløyer'):
            grunn = 'sammensatt (fløyer), ikke tatt i denne runden'
        elif (m.get('piksler') or 0) < MIN_PIKSLER:
            grunn = f'under {MIN_PIKSLER} piksler'
        elif (m.get('under_tre') or 0) > MAKS_TRE:
            grunn = 'over 30 % under trekroner'
        elif max(m.get('endefall') or [0]) > 1.0:
            grunn = 'endefall over 1,0 (profilen når ikke mønet innen halv bredde; usikkert)'
        elif m['mone'] - m['takfot'] < MIN_TAK:
            grunn = f'møne − takfot under {MIN_TAK} m'
        elif str(x.get('takform') or '').split(':')[-1].startswith(IKKE_FORM) or x.get('_knekk'):
            grunn = f"takformen er {x.get('takform') or 'knekk'} (pult/flatt/knekk/vinkel)"
        elif ett_mone(m):
            grunn = 'DOM-ruta har ikke ett tydelig møne: ' + ett_mone(m)
        elif (x.get('geometri_dom') or {}).get('deler'):
            grunn = 'omrisset er delt i flere takkropper (geometri_dom.deler)'
        elif not x.get('tak2'):
            grunn = 'kartet har ingen takflater'
        elif id_ in god and any(any(E.get(k) is not None for k in ('inn', 'fall', 'dybde'))
                                for E in ((god[id_].get('hus') or {}).get('takform') or {}).get('ender') or []):
            grunn = 'godkjent husark har takform.ender med tall'
        if grunn:
            hopp[grunn.split(':')[0]] += 1
            rader.append((id_, navn(id_), '', '', grunn))
            continue
        E0, E1 = np.array(m['ende_xy'], float)
        lr = (E1 - E0) / (np.linalg.norm(E1 - E0) or 1.0)
        hm = m['B'] / 2
        mv = mone_vinkel(x, lr)
        if mv is None or mv > 30:
            hopp['mønet i kartet står på tvers av målt lengdeakse (usikkert)'] += 1
            rader.append((id_, navn(id_), '', '', f'mønet i kartet {mv:.0f}° fra målt lengdeakse; usikkert, ikke dreid'
                          if mv is not None else 'mønets retning i kartet kan ikke leses'))
            continue
        foer, etter, merk = [], [], []
        for e, (xy, inn_r) in enumerate(((E0, lr), (E1, -lr))):
            maalt = form_av(m['endefall'][e])
            tegnet = tegnet_ende(x, xy, inn_r, m['B'])
            foer.append(tegnet or '?')
            if tegnet is None:
                etter.append(None); merk.append(f'ende {e + 1}: tegnet form kan ikke leses'); continue
            if maalt != tegnet and tegnet != 'gavl' and maalt != 'gavl':
                etter.append(tegnet); merk.append(f'ende {e + 1}: usikkert skille ({tegnet} / målt {maalt}), beholdt'); hende['regel 1: usikkert skille'] += 1; continue
            if maalt != tegnet and tegnet != 'gavl' and id_ in god:
                etter.append(tegnet); merk.append(f'ende {e + 1}: husark lest i foto ({tegnet}), beholdt'); hende['regel 2: husark lest i foto'] += 1; continue
            if maalt != tegnet and mot_nabo(x, xy, lr, m['B'], tre, polys, ider):
                etter.append(tegnet); merk.append(f'ende {e + 1} mot nabohus, beholdt'); hende['ende mot nabohus'] += 1; continue
            if maalt != tegnet:
                hende[f'{tegnet} → {maalt}'] += 1
            etter.append(maalt)
        if None in etter:
            hopp['tegnet form kan ikke leses'] += 1
            rader.append((id_, navn(id_), '/'.join(foer), '', '; '.join(merk)))
            continue
        if etter == foer:
            if merk:
                hopp['alle endringer holdt tilbake (' + ', '.join(sorted({q.split(': ')[-1].split(' (')[0].replace('ende 1 ', '').replace('ende 2 ', '')
                                                                       for q in merk})) + ')'] += 1
                rader.append((id_, navn(id_), '/'.join(foer), '', '; '.join(merk)))
            continue
        ender = []
        for e, xy in enumerate((E0, E1)):
            E = dict(xy=[round(float(xy[0]), 2), round(float(xy[1]), 2)], form=etter[e], endefall=m['endefall'][e])
            if etter[e] == 'halvvalm':
                inn = min(max(m['endefall'][e] * hm, 1.0), 2.4)
                E['inn'] = round(inn, 1); E['fall'] = round(inn * (m['mone'] - m['takfot']) / hm, 1)
            ender.append(E)
        th = math.atan2(lr[1], lr[0]) % (math.pi / 2)
        tf = '+'.join(sorted(set(etter), key=['gavl', 'halvvalm', 'valm'].index))
        ut[id_] = dict(th=round(th, 5), ender=ender, takform=tf, maalt_form=m['form'], mone=m['mone'], takfot=m['takfot'],
                       kilde='DOM − DTM 1 m (verktoy/tak_dom.py, tak_dom.json)')
        rader.append((id_, navn(id_), '/'.join(foer), '/'.join(etter), '; '.join(merk)))

    endret = [r for r in rader if r[3]]
    linjer = ['# Tak for hele byen: endene på taket fra høydemodellen', '',
              f'Skrevet av verktoy/tak_fra_dom.py. {len(endret)} hus endret, {sum(hopp.values())} hoppet over, '
              f'{len(TDH) - len(endret) - sum(hopp.values())} der kartet alt tegner det målte.', '',
              'Ende 1/ende 2 følger ende_xy i tak_dom.json. Halvvalm: inn/fall i kilder/tak-dom-ender.json.', '',
              '## Endret', '', '| id | navn/adresse | før | etter | merknad |', '|---|---|---|---|---|']
    linjer += [f'| {a} | {b} | {c} | {d} | {e} |' for a, b, c, d, e in endret]
    linjer += ['', '## Ender', '', 'Endret og holdt tilbake per ende (bare hus som er målt og ikke hoppet over).', '',
               '| ende | antall |', '|---|---|'] + [f'| {g} | {n} |' for g, n in sorted(hende.items())]
    linjer += ['', '## Hoppet over', '', '| grunn | antall |', '|---|---|'] + [f'| {g} | {n} |' for g, n in hopp.most_common()]
    linjer += ['', '| id | navn/adresse | før | grunn |', '|---|---|---|---|']
    linjer += [f'| {a} | {b} | {c} | {e} |' for a, b, c, d, e in rader if not d]
    os.makedirs(os.path.dirname(LISTE), exist_ok=True)
    open(LISTE, 'w', encoding='utf8').write('\n'.join(linjer) + '\n')
    if not tort:
        json.dump(dict(meta=dict(om=__doc__.split('\n\n')[0], kilde='kilder/husregister/tak_dom.json', grenser=dict(gavl=GAVL, halvvalm=HALV)),
                       hus=ut), open(UT, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print(len(endret), 'endret', Counter(v['takform'] for v in ut.values()), dict(hopp), dict(hende))
    return ut


if __name__ == '__main__':
    main('--tørt' in sys.argv or '--tort' in sys.argv)
