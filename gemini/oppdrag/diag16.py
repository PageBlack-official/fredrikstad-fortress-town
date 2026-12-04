import json, os, sys, math, glob
HER = os.path.expanduser('~/sot-maskin/gemini-test')
G = os.path.expanduser('~/sot-maskin/gemini-ligner')
sys.path.insert(0, G)
os.chdir(G)
import datalag
def kort(o, n=300):
    s = json.dumps(o, ensure_ascii=False, default=str)
    return s if len(s) <= n else s[:n] + ' ...'
d = datalag.alle()
B = {x['id']: x for x in d['bygg']}
print('=== HUSARK bnr-193867588 (Torvgaten 60)')
a = json.load(open(os.path.join(G, 'kilder', 'husark', 'bnr-193867588.json')))
print('nøkler', sorted(a.keys()))
print('hus', kort(a.get('hus'), 1400))
print('felt', kort(a.get('felt'), 500))
for F in a['fasader']:
    print('FASADE', F.get('navn'), '|', F.get('vender'), '| venstre', F.get('venstre'), 'hoyre', F.get('hoyre'), '| bilde', F.get('bilde'), '| andre nøkler', [k for k in F if k not in ('navn', 'vender', 'venstre', 'hoyre', 'bilde', 'elementer')])
    for e in F.get('elementer', []):
        print('   ', kort({k: v for k, v in e.items() if k != 'merknad'}, 230), '|', (e.get('merknad') or '')[:60])
m = json.load(open(os.path.join(HER, 'maalt-inn', 'bnr-193867588.json')))
for f in m['fasader']:
    print('MÅLT vegg', f['vegg'], 'L=%.1f' % f['L'], 'a', f.get('a'), 'b', f.get('b'), [(e['form'], e.get('type'), e.get('etasje'), round(e['u'], 2), round(e['z'], 2), round(e['b'], 2), round(e.get('h') or 0, 2)) for e in f['elementer']])
x = B['bnr-193867588']
print('kart: h', x.get('h'), 'sokkel', x.get('sokkel'), 'baand', kort(x.get('baand'), 200), 'trapper', kort(x.get('trapper'), 500))
print('=== RUNDT 59B')
c = B['bnr-193991718']
cx = sum(q[0] for q in c['p']) / len(c['p']); cy = sum(q[1] for q in c['p']) / len(c['p'])
for y in d['bygg']:
    p = y.get('p') or []
    if p and min(math.hypot(q[0] - cx, q[1] - cy) for q in p) < 16:
        adr = [t['adresse'] for t in d['adresser'] if t['bygg_id'] == y['id']]
        print('BYGG', y['id'], adr, 'farge', y.get('farge'), 'h', y.get('h'), 'kilde', y.get('fasade_kilde'), 'vind', len(y.get('vind') or []), 'poly', kort([[round(q[0], 1), round(q[1], 1)] for q in p], 200))
for k in ('gjerder', 'murer', 'porter', 'teglmurer'):
    L = d[k] if isinstance(d[k], list) else list(d[k].values())
    for o in L:
        p = o.get('p') if isinstance(o, dict) else None
        pts = p if (p and isinstance(p[0], (list, tuple))) else ([p] if p else [])
        if isinstance(o, dict) and not pts:
            for kk in ('a', 'b', 'pos', 'xy'):
                if isinstance(o.get(kk), (list, tuple)) and len(o[kk]) >= 2 and isinstance(o[kk][0], (int, float)):
                    pts.append(o[kk])
        if pts and min(math.hypot(q[0] - cx, q[1] - cy) for q in pts) < 22:
            print(k.upper(), kort(o, 520))
print('=== ORD I LESMEG/src')
import re
for fil in ['LESMEG.md'] + sorted(glob.glob('src/*.js')):
    t = open(fil, encoding='utf-8').read()
    for ord_ in ('lisen', 'hjørnebord', 'hjornebord', 'pilaster', 'loddrett list', 'listverk', 'vertikal'):
        n = len(re.findall(ord_, t, re.I))
        if n:
            i = t.lower().find(ord_.lower())
            print(fil, ord_, n, '|', t[max(0, i - 90):i + 130].replace('\n', ' '))
