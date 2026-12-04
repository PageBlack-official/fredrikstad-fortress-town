#!/usr/bin/env python3
"""Velger hvilke målte vegger som får gå inn i kartet (maalt/ -> maalt-inn/). Regel (30.11):
målt erstatter antatt, målt fyller tom vegg, målt overskriver aldri noe som er målt eller tegnet fra før.
  - hus med godkjent husark eller dom: røres ikke
  - vegg der kartet ikke har noe i dag: fylles
  - vegg på hus der fasaden er «antatt» (regler) eller uten kilde: erstattes
  - vegg med elementer fra kvartaltegning, gatevandring eller tidligere Street View-lesing: står
Kjøres med ~/sot-maskin/py/bin/python."""
import collections, glob, json, math, os, sys

HER = os.path.dirname(os.path.abspath(__file__))
_VV = os.path.join(HER, 'vegar-vegger.json')   # vegger Vegar har rettet selv (lagt i husarket): målingen brukes ikke der
VEGAR_VEGGER = [v[:2] for v in json.load(open(_VV))] if os.path.exists(_VV) else []
G = os.path.join(os.path.dirname(HER), 'gemini-ligner')
sys.path.insert(0, G)
import datalag  # noqa: E402

import re
D = datalag.alle()
B = {x['id']: x for x in D['bygg'] if isinstance(x, dict) and x.get('id')}
TV = os.environ.get('TVING_ADR')      # f.eks. Torvgaten: Vegar har sagt at gata skal rettes, også hus med godkjent ark
tving = set(a['bygg_id'] for a in D.get('adresser') or [] if TV and re.search(TV, a.get('adresse') or '', re.I))
open(os.path.join(HER, 'tving-ider.txt'), 'w').write(','.join(sorted(tving)))
laast = set(datalag.husark_ark().keys()) | set(datalag.dom_hus().keys())
UT = os.path.join(HER, 'maalt-inn')
os.makedirs(UT, exist_ok=True)
for f in glob.glob(os.path.join(UT, '*.json')):
    os.remove(f)
c = collections.Counter()
liste = []
for f in sorted(glob.glob(os.path.join(HER, 'maalt', '*.json'))):
    m = json.load(open(f))
    x = B.get(m['id'])
    if not x or not m['fasader']:
        continue
    if m['id'] in laast and m['id'] not in tving:
        c['hus låst (godkjent/dom)'] += 1
        continue
    kilde = x.get('fasade_kilde')
    inn = []
    for fa in m['fasader']:
        if [m['id'], fa.get('vegg')] in VEGAR_VEGGER:
            print('vegg rettet av Vegar, måling brukes ikke:', m['id'], fa.get('vegg'))
            continue
        a, b = fa['a'], fa['b']
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        ex, ey = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        kart = sum(1 for v in x.get('vind') or []
                   if abs((v[0] - a[0]) * -ey + (v[1] - a[1]) * ex) <= 0.6 and -0.2 <= (v[0] - a[0]) * ex + (v[1] - a[1]) * ey <= L + 0.2)
        _p = x.get('p') or []
        _ar = abs(sum(_p[i][0] * _p[(i + 1) % len(_p)][1] - _p[(i + 1) % len(_p)][0] * _p[i][1] for i in range(len(_p)))) / 2 if len(_p) >= 3 else 0
        if (x.get('h') or 0) < 2.0 or _ar < 20:
            c['for lite hus for måling (takfot under 2 m eller under 20 m2)'] += 1   # Vegar 01.12: vinduer havnet på treplata pb-40 ved Provianthuset
            continue
        tr = [e for e in fa['elementer'] if e['form'] == 'trapp']
        vd = [e for e in fa['elementer'] if e['form'] != 'trapp']
        if not any(e['form'] in ('vindu', 'dor', 'port') for e in vd):
            c['vegg uten vindu/dør målt'] += 1
            vd = []
        elif m['id'] in tving:
            c['tvunget vegg (%s)' % TV] += 1
        elif kart == 0:
            c['fyller tom vegg'] += 1
        elif kilde in ('antatt', None):
            c['erstatter antatt'] += 1
        else:
            c['står (målt/tegnet fra før: %s)' % kilde] += 1
            vd = []
        if m['id'] in tving:
            for e in [e for e in vd if e['form'] == 'dor']:
                if not any(abs(t['u'] - e['u']) < 1.2 for t in tr):
                    tr.append({'form': 'trapp', 'type': 'stein', 'etasje': 0, 'u': e['u'], 'z': 0.34, 'b': round(e['b'] + 0.4, 2), 'h': 0.34,
                               'trinn': 2, 'materiale': 'stein', 'til': 'dor', 'x': e['x'], 'y': e['y'], 'regel': 'Vegar 01.12: alle i %s har steintrapp' % TV})
                    c['trapp lagt under dør (regel for %s)' % TV] += 1
        if tr:
            c['trapper'] += len(tr)                      # kartet har ingen trapper på hus uten husark: målt trapp fyller alltid
        if vd or tr:
            inn.append(dict(fa, elementer=vd + tr))
    if inn:
        json.dump({'id': m['id'], 'fasader': inn}, open(os.path.join(UT, m['id'] + '.json'), 'w'), ensure_ascii=False, indent=1)
        liste.append((m['id'], x.get('navn') or x.get('adr') or '', len(inn), sum(len(fa['elementer']) for fa in inn)))
for k, v in c.most_common():
    print(v, k)
print('INN:', len(liste), 'hus,', sum(t[2] for t in liste), 'vegger,', sum(t[3] for t in liste), 'elementer')
json.dump(liste, open(os.path.join(HER, 'maalt-inn-liste.json'), 'w'), ensure_ascii=False, indent=1)
