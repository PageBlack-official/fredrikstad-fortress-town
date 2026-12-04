#!/usr/bin/env python3
"""Sammenligner det som er målt nå (maalt/) med det kartet har på samme vegg i dag, gruppert etter hvor kartet har fasaden fra
(fasade_kilde). Kilder som er målt fra før (kvartaltegning, gatevandring-maalt) er en uavhengig fasit. Kjøres med ~/sot-maskin/py/bin/python."""
import collections, glob, json, math, os, statistics, sys

HER = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(os.path.dirname(HER), 'gemini-ligner')
sys.path.insert(0, G)
import datalag  # noqa: E402

B = {x['id']: x for x in datalag.alle()['bygg'] if isinstance(x, dict) and x.get('id')}
god = set(datalag.husark_ark().keys())
R = collections.defaultdict(list)
for f in glob.glob(os.path.join(HER, 'maalt', '*.json')):
    m = json.load(open(f))
    x = B.get(m['id'])
    if not x:
        continue
    kilde = 'godkjent husark' if m['id'] in god else str(x.get('fasade_kilde'))
    for fa in m['fasader']:
        a, b = fa['a'], fa['b']
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        ex, ey = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        kart = []
        for v in x.get('vind') or []:
            u = (v[0] - a[0]) * ex + (v[1] - a[1]) * ey
            d = abs((v[0] - a[0]) * -ey + (v[1] - a[1]) * ex)
            if d <= 0.6 and -0.2 <= u <= L + 0.2:
                kart.append(u)
        ny = [(e['x'] - a[0]) * ex + (e['y'] - a[1]) * ey for e in fa['elementer'] if e['form'] in ('vindu', 'dor', 'port')]
        if not ny:
            continue
        avv = statistics.median([min(abs(u - k) for k in kart) for u in ny]) if kart else None
        R[kilde].append((len(kart), len(ny), avv))
for kilde, r in sorted(R.items(), key=lambda t: -len(t[1])):
    av = [t[2] for t in r if t[2] is not None]
    print('%-20s vegger %3d | kartet har ingenting %3d | likt antall %3d | innenfor 1 %3d | median avvik %s m | elementer kart %d, nå %d' % (
        kilde, len(r), sum(t[0] == 0 for t in r), sum(t[0] == t[1] for t in r), sum(abs(t[0] - t[1]) <= 1 for t in r),
        round(statistics.median(av), 2) if av else None, sum(t[0] for t in r), sum(t[1] for t in r)))
