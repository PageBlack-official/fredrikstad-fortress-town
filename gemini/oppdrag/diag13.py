import json, os, sys, math
HER = os.path.expanduser('~/sot-maskin/gemini-test')
sys.path.insert(0, os.path.expanduser('~/sot-maskin/gemini-ligner'))
sys.path.insert(0, HER)
import datalag
ut = []
def p(*a):
    ut.append(' '.join(str(x) for x in a))
def kort(o, n=400):
    s = json.dumps(o, ensure_ascii=False, default=str)
    return s if len(s) <= n else s[:n] + ' ...'
d = datalag.alle()
bygg = {x['id']: x for x in d['bygg']}
for i in ('bnr-193867855', 'bnr-193867790'):
    x = bygg[i]
    p('=== HUS', i, '| nøkler:', sorted(x.keys()))
    p('fasade_kilde', x.get('fasade_kilde'), '| h', x.get('h'), '| polygon', kort(x.get('p'), 600))
    pol = x.get('p') or []
    for j in range(len(pol)):
        a, b = pol[j], pol[(j + 1) % len(pol)]
        p('  vegg', j, 'L=%.1f' % math.hypot(b[0] - a[0], b[1] - a[1]))
    p('vind (%d):' % len(x.get('vind') or []))
    for e in x.get('vind') or []:
        p('  ', kort(e, 300))
    p('trapper:', kort(x.get('trapper'), 900))
    for k in ('arker', 'ark', 'kvister', 'tak'):
        if k in x:
            p(k + ':', kort(x[k], 600))
    m = os.path.join(HER, 'maalt-inn', i + '.json')
    if os.path.exists(m):
        mm = json.load(open(m))
        for f in mm['fasader']:
            p('MÅLT vegg', f['vegg'], 'L=%.1f' % f['L'], 'bilde', f['bilde'], '|', [(e['form'], e.get('type'), round(e['u'], 2), round(e['z'], 2), round(e['b'], 2), round(e.get('h') or 0, 2)) for e in f['elementer']])
p('=== datalag.husark_ark()')
try:
    h = datalag.husark_ark()
    p('type', type(h).__name__, 'antall', len(h))
    it = list(h.items())[:1] if isinstance(h, dict) else h[:1]
    p('første:', kort(it, 1500))
except Exception as e:
    p('FEIL', repr(e))
p('=== maal.godkjente()')
try:
    import maal
    g = maal.godkjente()
    p('type', type(g).__name__, 'antall', len(g))
    k = sorted(g)[0]
    p('første nøkkel', k, '| nøkler i arket:', sorted(g[k].keys()))
    p('første fasade:', kort(g[k]['fasader'][0], 1500))
    n = sum(1 for a in g.values() for f in a['fasader'] for e in f.get('elementer', []) if e.get('form') == 'vindu' and isinstance(e.get('b'), (int, float)) and isinstance(e.get('h'), (int, float)))
    p('vinduer med tall i b og h i godkjente husark:', n)
except Exception as e:
    p('FEIL', repr(e))
open(os.path.join(HER, 'oppdrag', '13-diag.txt'), 'w').write('\n'.join(ut) + '\n')
print(len(ut), 'linjer')
