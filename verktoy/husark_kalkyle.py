#!/usr/bin/env python3
"""Husark, kalkylen (PAG-1737 steg 0, Vegar 21.11: «du måler og kalkulerer og deretter døgn etter døgn»).
Bildevalget fra husark_bilde.py (PAG-1724) kjørt over ALLE hus i Gamlebyen, uten husark: bare valg og telling.

    python3 verktoy/husark_kalkyle.py        -> rapport/hus2/kalkyle.csv (+ kalkyle.json med alle kandidater og grunner)

Husene: modellbygg (datalag.alle, ikke skjult) med midtpunkt i Gamlebyen-avgrensningen (register.omraade: innenfor vollene
+ Gamlebyen-rammen, samme flate som registeret og grunnmur.py bruker).
Fasadene: husark_bilde.fasader (fri vegg 3 m+ mot gate, sti eller plass). Panoramaene: husark_bilde.panoramaer.
Per fasade prøves hvert panorama med kravene i husark_bilde.velg (foran fasaden, 4–45 m, høyst 65° fra normalen, fri sikt til
begge hjørner og midten forbi andre hus, hele høyden i synsvinkelen), og i tillegg hindrene under (husark_bilde.hinder):
  voll   siktlinja krysser en voll (data/voller.json, kammen ± 5 m), kameraet står ikke selv på vollen
  mur    siktlinja krysser en mur, ruin eller et gjerde over 2 m (data/murer.json, data/gjerder.json)
  tre    siktlinja går gjennom en trekrone (data/traer.json, radius s) eller en hekk over 2 m, til minst 2 av 5 punkter
  bil    de siste 8 m foran fasaden er parkering (data/parkering.json, flatene) til minst 2 av 5 punkter
Det beste panoramaet som består, er valgt. Brukbar = det finnes, og opptaket er fra 2019 eller nyere (2010-bildene er 16 år).
Grunn hvis nei, i denne rekkefølgen:
  for gammelt bilde   det beste som består er eldre enn 2019
  ingen pano          ingen panorama står foran fasaden innen 45 m og 65°
  for nær             panoramaene står der, men ingen får med hele høyden (synsvinkel over 100°)
  hus/voll/mur/tre/bil  hindret som stopper det best rangerte panoramaet
Bil er lest av parkeringsflatene, ikke av bildet. Trær og hekker er målt i DOM−DTM 29.10. Ingen bilder er åpnet i steg 0."""
import csv, json, math, os, sys
from collections import Counter
import numpy as np
from shapely.geometry import Point, Polygon
from shapely.strtree import STRtree

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT, 'verktoy'))
import datalag, register  # noqa: E402
import vegger as VG  # noqa: E402
import husark_bilde as HB  # noqa: E402

NY = 2019
UT = os.path.join(ROT, 'rapport', 'hus2')


def main():
    A = datalag.alle(); omg = VG.Omgivelser(A['bygg'], A['veier'], A['gardsrom'])
    R, _ = register.omraade(Point(0, 0).buffer(1))   # bare avgrensningen; kartrammen (kommunekart.pdf) trengs ikke
    polys = [Polygon(b['p']).buffer(0) for b in A['bygg'] if b.get('p') and len(b['p']) > 2 and not b.get('skjul')]
    tre = STRtree(polys); PP = HB.panoramaer(); H = HB.Hinder(A)
    hus = [x for x in A['bygg'] if not x.get('skjul') and len(x.get('p') or []) > 2 and R.contains(Polygon(x['p']).buffer(0).centroid)]
    rader, alt = [], []
    for x in hus:
        FF = HB.fasader(x, omg, polys, tre); fas = []
        for F in FF:
            K, grunn = HB.velg(x, F, PP, polys, tre, hinder=H, med_grunn=True)
            ret = (math.degrees(math.atan2(F['n'][0], F['n'][1])) + 360) % 360
            kompass = ['N', 'NØ', 'Ø', 'SØ', 'S', 'SV', 'V', 'NV'][int((ret + 22.5) // 45) % 8]
            b = K[0] if K else None
            if b and (b.get('aar') or 0) >= NY:
                ok, hvorfor = True, ''
            elif b:
                ok, hvorfor = False, 'for gammelt bilde'
            else:
                ok, hvorfor = False, grunn
            fas.append(dict(vegg=F['vegg'], vender=kompass, mot=F['mot'], lengde=round(F['L'], 1), brukbar=ok, grunn=hvorfor,
                            beste=b and {k: b[k] for k in ('pano', 'dato', 'skraa', 'avstand', 'fov')}))
        n_ok = sum(f['brukbar'] for f in fas)
        status = 'ingen gatefasade' if not fas else 'alle' if n_ok == len(fas) else 'noen' if n_ok else 'ingen'
        alt.append(dict(id=x['id'], navn=x.get('navn') or (x.get('adr') or ''), type=x.get('type'), status=status, fasader=fas))
        celler = []
        for f in fas:
            b = f['beste']
            celler.append(f"v{f['vegg']} {f['vender']} {f['lengde']} m: " + (f"{b['dato']}, {b['skraa']}°, {b['avstand']} m" if b else '–')
                          + (' JA' if f['brukbar'] else f" NEI ({f['grunn']})"))
        rader.append([x['id'], alt[-1]['navn'], x.get('type') or '', len(fas), ' | '.join(celler),
                      f"{n_ok}/{len(fas)}", status, '; '.join(sorted({f['grunn'] for f in fas if not f['brukbar']}))])
        print(rader[-1][0], rader[-1][5], rader[-1][6], flush=True)
    os.makedirs(UT, exist_ok=True)
    S = Counter(a['status'] for a in alt)
    G = Counter(f['grunn'] for a in alt for f in a['fasader'] if not f['brukbar'])
    nf = sum(len(a['fasader']) for a in alt); nok = sum(f['brukbar'] for a in alt for f in a['fasader'])
    with open(os.path.join(UT, 'kalkyle.csv'), 'w', newline='', encoding='utf8') as fh:
        w = csv.writer(fh, delimiter=';')
        w.writerow(['bnr', 'navn', 'type', 'antall fasader', 'per fasade: beste SV-bilde (dato, vinkel mot fasadens normal, avstand), brukbar', 'brukbare', 'status', 'grunn hvis nei'])
        w.writerows(rader)
        w.writerow([])
        w.writerow(['SUM', f'{len(alt)} hus', '', f'{nf} gatefasader', f'{nok} brukbare fasader', '', '', ''])
        for k in ('alle', 'noen', 'ingen', 'ingen gatefasade'):
            w.writerow(['SUM', f'hus der {k}' if k != 'ingen gatefasade' else 'hus uten gatefasade', '', S.get(k, 0), '', '', k, ''])
        for g, n in G.most_common():
            w.writerow(['GRUNN', g, '', n, 'fasader', '', '', ''])
    json.dump(dict(om=__doc__, hus=alt, sum=dict(S), grunner=dict(G), fasader=nf, brukbare=nok),
              open(os.path.join(UT, 'kalkyle.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(alt), 'hus', nf, 'fasader', nok, 'brukbare', dict(S), dict(G))


if __name__ == '__main__':
    main()
