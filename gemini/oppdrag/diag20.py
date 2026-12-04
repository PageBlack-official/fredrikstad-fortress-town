import json, os, sys, math, re
G = os.path.expanduser('~/sot-maskin/gemini-ligner')
sys.path.insert(0, G); os.chdir(G)
import datalag
from shapely.geometry import Polygon, Point
d = datalag.alle()
ut = []
def p(*a):
    ut.append(' '.join(str(x) for x in a))
def kort(o, n=260):
    s = json.dumps(o, ensure_ascii=False, default=str)
    return s if len(s) <= n else s[:n] + ' ...'
adr = {}
for a in d['adresser']:
    adr.setdefault(a['bygg_id'], []).append(a['adresse'])
B = {x['id']: x for x in d['bygg']}
maal = [i for i, L in adr.items() if any(re.search(r'Toldbodgaten 2[4-9]\b', s) for s in L)]
p('ADRESSER Toldbodgaten 24-29:', {i: adr[i] for i in maal})
t26 = [i for i, L in adr.items() if any(re.fullmatch(r'Toldbodgaten 26[A-Z]?', s) for s in L)]
p('Toldbodgaten 26 =', t26)
t26 = t26 or ['bnr-193870317']
if not t26:
    open(os.path.expanduser('~/sot-maskin/gemini-test/oppdrag/20-diag.txt'), 'w').write('\n'.join(ut)); print('\n'.join(ut)); sys.exit()
x0 = B[t26[0]]
P0 = Polygon(x0['p']); c = P0.centroid
p('SENTER', round(c.x, 1), round(c.y, 1))
naer = []
for x in d['bygg']:
    if not x.get('p') or len(x['p']) < 3:
        continue
    try:
        P = Polygon(x['p'])
    except Exception:
        continue
    if P.distance(c) < 70:
        naer.append((x, P))
p('=== BYGG innen 70 m (id | adresse/navn | h | fasade_kilde | type | skjul | areal | senter | vind | polygon)')
for x, P in sorted(naer, key=lambda t: t[1].distance(c)):
    p(x['id'], '|', adr.get(x['id']) or x.get('navn'), '| h', x.get('h'), '|', x.get('fasade_kilde'), '|', x.get('type'), '| skjul', bool(x.get('skjul')), '| areal %.0f' % P.area,
      '| senter %.1f %.1f' % (P.centroid.x, P.centroid.y), '| vind', len(x.get('vind') or []), '| vegg', x.get('vegg'), '| p', kort([[round(q[0], 1), round(q[1], 1)] for q in x['p']], 240))
p('=== OVERLAPP mellom byggene (areal > 0,5 m2, ikke skjulte)')
for i in range(len(naer)):
    for j in range(i + 1, len(naer)):
        a, b = naer[i], naer[j]
        if a[0].get('skjul') or b[0].get('skjul'):
            continue
        try:
            ar = a[1].buffer(0).intersection(b[1].buffer(0)).area
        except Exception:
            continue
        if ar > 0.5:
            p(a[0]['id'], 'x', b[0]['id'], 'overlapp %.1f m2' % ar, '(%.0f %% av den minste)' % (100 * ar / min(a[1].area, b[1].area)))
p('=== ANDRE EMNER innen 90 m av senteret (emne | id | type/art | kort)')
def punkter(o):
    s = json.dumps(o)
    t = [float(v) for v in re.findall(r'-?\d+\.\d+', s)]
    return [(t[k], t[k + 1]) for k in range(0, len(t) - 1, 2)]
for emne, L in d.items():
    if emne in ('bygg', 'adresser', 'traer', 'brostein', 'bakke', 'logg', 'legende', 'landskap', 'veier', 'gront', 'flater', 'vann', 'vannfelt', 'voller'):
        continue
    L2 = L if isinstance(L, list) else (list(L.values()) if isinstance(L, dict) else [])
    for o in L2:
        if not isinstance(o, dict):
            continue
        pts = []
        for k in ('p', 'pos', 'xy', 'a', 'b', 'x'):
            v = o.get(k)
            if isinstance(v, list) and v and isinstance(v[0], list):
                pts += [q for q in v if len(q) >= 2 and isinstance(q[0], (int, float))]
            elif isinstance(v, list) and len(v) >= 2 and isinstance(v[0], (int, float)):
                pts.append(v)
        if 'x' in o and 'y' in o and isinstance(o['x'], (int, float)):
            pts.append([o['x'], o['y']])
        if pts and min(math.hypot(q[0] - c.x, q[1] - c.y) for q in pts) < 90:
            p(emne, '|', o.get('id'), '|', o.get('typ') or o.get('type'), o.get('art') or '', '| skjul', bool(o.get('skjul')), '|', kort({k: v for k, v in o.items() if k not in ('grunn', 'kilde')}, 300))
p('=== ORDET kanon / speil / stripe i dataene (emne: antall treff)')
for emne, L in d.items():
    s = json.dumps(L, ensure_ascii=False)
    n = len(re.findall('kanon', s, re.I))
    if n:
        p(emne, 'kanon', n)
open(os.path.expanduser('~/sot-maskin/gemini-test/oppdrag/20-diag.txt'), 'w').write('\n'.join(ut) + '\n')
print(len(ut), 'linjer')
