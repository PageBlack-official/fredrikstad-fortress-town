import os, sys, json
ROT = os.path.expanduser('~/sot-maskin/vinduer-2411'); sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT,'verktoy'))
import datalag, takakse, husregister as HR
A = datalag.alle(); B = {x['id']: x for x in A['bygg']}
ARK = set(datalag.husark_ark()); DOM = set(datalag.dom_hus()); ALLE = datalag.husark_alle(); UTF = datalag.utfylling_v39()
foer = etter = 0; vindhus = []; andre = []
for x0 in HR.registerhus(A):
    i = x0['id']
    if i in ARK or i in DOM: continue
    x = B[i]
    T = (ALLE.get(i) or {}).get('tegning') or {}
    if not T.get('bygg'): continue
    f = datalag.legg_paa_utfylling(datalag.legg_paa_tillegg(json.loads(json.dumps(T['bygg'])), ALLE.get(i) or {}), UTF.get(i))
    if json.dumps(f, sort_keys=True) != json.dumps(x, sort_keys=True):
        foer += 1
        felt = sorted(k for k in set(f) | set(x) if json.dumps(f.get(k), sort_keys=True) != json.dumps(x.get(k), sort_keys=True))
        if 'vind' in felt: vindhus.append(i)
    g = takakse.rett_alle({'bygg': [json.loads(json.dumps(f))]})['bygg'][0]
    if json.dumps(g, sort_keys=True) != json.dumps(x, sort_keys=True):
        etter += 1
        felt = sorted(k for k in set(g) | set(x) if json.dumps(g.get(k), sort_keys=True) != json.dumps(x.get(k), sort_keys=True))
        andre.append((i, felt))
print('foer', foer, 'etter', etter, 'vindhus', len(vindhus))
for a in andre[:20]: print(a)
json.dump(dict(vindhus=vindhus, andre=andre), open(os.path.expanduser('~/sot-maskin/r52-verktoy/diag.json'),'w'))
