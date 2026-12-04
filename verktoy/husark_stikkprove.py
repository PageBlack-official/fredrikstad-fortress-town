#!/usr/bin/env python3
"""Stikkprøve på kalkylen (PAG-1737, CEO 22.11 00:44 pkt. 1): er en fasade som er «sett i dag» også lesbar i bildet?
Trekker 10 fasader fra 40–80 m og over 60° (CEOs gruppe) og 10 fra resten av de 619, med fast frø.
Skriver rapport/hus2/sv/<mappe>/skudd.json (argumenter: mappe frø n_fjern n_rest; standard stikk 2211 10 10) for verktoy/sv_hent.mjs (bildene er gitignorert)."""
import json, math, os, random, sys
import numpy as np
from shapely.geometry import Polygon
from shapely.strtree import STRtree
ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT, 'verktoy'))
import datalag  # noqa
import vegger as VG  # noqa
import husark_bilde as HB  # noqa
import husark_kalkyle_dok as KD  # noqa

d = json.load(open(os.path.join(ROT, 'rapport', 'hus2', 'kalkyle.json')))
P = [(h, f) for h in d['hus'] for f in h['fasader'] if f.get('idag')]
fjern = [(h, f) for h, f in P if 40 <= f['idag']['avstand'] <= 80 and f['idag']['skraa'] > 60]
rest = [(h, f) for h, f in P if (h, f) not in fjern]
MAPPE, FRO, NF, NR = (sys.argv[1:] + ['stikk', '2211', '10', '10'][len(sys.argv) - 1:])[:4]   # mappe frø n_fjern n_rest
rnd = random.Random(int(FRO))
utvalg = [('fjern', x) for x in rnd.sample(fjern, int(NF))] + [('rest', x) for x in rnd.sample(rest, int(NR))]
A = datalag.alle(); omg = VG.Omgivelser(A['bygg'], A['veier'], A['gardsrom'])
polys = [Polygon(b['p']).buffer(0) for b in A['bygg'] if b.get('p') and len(b['p']) > 2 and not b.get('skjul')]
tre = STRtree(polys); PP = {k: (p, v) for k, p, v in KD.panoramaer()}
B = {b['id']: b for b in A['bygg']}
skudd = []
for gr, (h, f) in utvalg:
    F = next(F for F in HB.fasader(B[h['id']], omg, polys, tre) if F['vegg'] == f['vegg'])
    m = (F['a'] + F['c']) / 2
    p, v = PP[f['idag']['pano']]
    dv = m - p; hd = (math.degrees(math.atan2(dv[0], dv[1])) + 360) % 360
    # fov: hele fasaden + 20 %, mellom 30 og 90
    va = [math.degrees(math.atan2(*(q - p))) for q in (F['a'], F['c'])]
    sp = abs((va[0] - va[1] + 180) % 360 - 180)
    skudd.append(dict(id=f"{gr}-{h['id']}-v{f['vegg']}", del_=0, lat=v['lat'], lon=v['lon'], pano=f['idag']['pano'],
                      heading=hd, fov=int(max(30, min(90, sp * 1.2))), pitch=93, navn=h['navn'], idag=f['idag'],
                      lengde=round(F['L'], 1), vender=f['vender']))
ut = os.path.join(ROT, 'rapport', 'hus2', 'sv', MAPPE); os.makedirs(ut, exist_ok=True)
json.dump(skudd, open(os.path.join(ut, 'skudd.json'), 'w'), ensure_ascii=False, indent=1)
print(len(fjern), 'i gruppa 40–80 m / >60°,', len(rest), 'i resten;', len(skudd), 'skudd')
for s in skudd:
    print(s['id'], s['navn'], s['idag'], s['fov'])
