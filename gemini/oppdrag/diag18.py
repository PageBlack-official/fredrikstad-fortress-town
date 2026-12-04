import json, os, sys
G = os.path.expanduser('~/sot-maskin/gemini-ligner')
sys.path.insert(0, G); os.chdir(G)
import datalag
d = datalag.alle()
B = {x['id']: x for x in d['bygg']}
ut = []
def p(*a):
    ut.append(' '.join(str(x) for x in a))
def kort(o, n=900):
    s = json.dumps(o, ensure_ascii=False, default=str)
    return s if len(s) <= n else s[:n] + ' ...'
x = B['bnr-193991718']
p('=== bnr-193991718 (Torvgaten 59B), slik datalag.alle() gir det')
p('nøkler:', sorted(x.keys()))
p('vegg (farge):', x.get('vegg'), '| h (takfot):', x.get('h'), '| fasade_kilde:', x.get('fasade_kilde'), '| sokkel:', x.get('sokkel'))
p('polygon p:', json.dumps(x['p']))
p('veggene: 0 A-B, 1 B-C, ... Vegg 4 er gavlen mot Torvgaten: fra [-17.85, 57.3] til [-22.47, 59.4] (5,1 m).')
p('vind (alle elementer, [x, y, z_midt, tx, ty, nx, ny, b, h, typ, bue, ant, farge...]):')
for e in x.get('vind') or []:
    p('  ', json.dumps(e))
p('trapper:', kort(x.get('trapper')))
p('=== pb-33 (det lille bygget med bue mellom 59B og 59A som skal bort)')
p(kort({k: v for k, v in B['pb-33'].items() if k in ('id', 'p', 'h', 'vegg', 'tak', 'type', 'fasade_kilde', 'takform')}, 700))
p('=== bnr-193867626 (Torvgaten 59A, det røde huset til høyre for gjerdet): polygon', json.dumps(B['bnr-193867626']['p']))
p('=== eksempel på trapp i x["trapper"] (fra et annet hus):')
for y in d['bygg']:
    if y.get('trapper'):
        p(kort(y['trapper'][0], 500)); break
p('=== eksempler fra data gjerder')
g = d['gjerder']
for art in ('plankegjerde', 'plankeport'):
    for o in [o for o in g if o.get('art') == art and not o.get('skjul')][:2]:
        p(kort(o, 420))
for o in [o for o in g if o.get('farge') and not o.get('skjul')][:3]:
    p('med farge:', kort(o, 420))
r = json.load(open('data/rettelser.json'))
p('=== eksempler fra data/rettelser.json (én linje per rettelse)')
for emne, op in (('gjerder', 'skjul'), ('bygg', 'skjul'), ('bygg', 'ny')):
    for o in [o for o in r if o.get('emne') == emne and o.get('op') == op][-1:]:
        p(kort(o, 500))
for o in [o for o in r if o.get('op') == 'sett' and o.get('felt') == 'trapper'][-1:]:
    p(kort(o, 500))
p('emner og operasjoner som finnes i dag:', sorted(set((o.get('emne'), o.get('op')) for o in r)))
open(os.path.expanduser('~/sot-maskin/gemini-test/oppdrag/18-diag.txt'), 'w').write('\n'.join(ut) + '\n')
print(len(ut), 'linjer')
