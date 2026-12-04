import os, sys, json
ROT = os.path.expanduser('~/sot-maskin/vinduer-2411'); sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT,'verktoy'))
import datalag, husregister as HR
A = datalag.alle(); B = {x['id']: x for x in A['bygg']}
ARK = set(datalag.husark_ark()); DOM = set(datalag.dom_hus()); ALLE = datalag.husark_alle(); UTF = datalag.utfylling_v39()
n = m = 0; ikke = []
for x0 in HR.registerhus(A):
    i = x0['id']
    if i in ARK or i in DOM: continue
    T = (ALLE.get(i) or {}).get('tegning') or {}
    f = datalag.legg_paa_tillegg(json.loads(json.dumps(T['bygg'])), ALLE.get(i) or {})
    if json.dumps(f.get('vind'), sort_keys=True) != json.dumps(B[i].get('vind'), sort_keys=True):
        n += 1
        ekstra = [v for v in B[i]['vind'] if v not in (f.get('vind') or [])]
        utf = (UTF.get(i) or {}).get('vind') or []
        if all(v in utf for v in ekstra) and all(v in B[i]['vind'] for v in (f.get('vind') or [])): m += 1
        else: ikke.append(i)
print('vind ulik uten utfylling:', n, '; alle ekstra er utfylling-v39:', m, '; annet:', ikke)
