#!/usr/bin/env python3
"""114 Mormors, steg 1: hvilke leste, ikke-godkjente husark lar seg tegne? -> gemini-test/oppdrag/25-kandidater.json"""
import copy, json, os, sys
G = os.path.expanduser('~/sot-maskin/gemini-ligner')
T = os.path.expanduser('~/sot-maskin/gemini-test')
sys.path.insert(0, G); os.chdir(G)
import datalag
alle = datalag.husark_alle()
kand = [i for i, a in alle.items() if not (a.get('godkjent') or {}).get('ja')
        and sum(len(f.get('elementer') or []) for f in a.get('fasader') or [])]
data = {f[:-5]: datalag.les(f[:-5]) for f in sorted(os.listdir(os.path.join(G, 'data'))) if f.endswith('.json')}
rett = data.pop('rettelser', [])
grunn = [dict(x) for x in data['bygg']]
base = datalag.hoyden_styrer(datalag.legg_paa_rettelser(data, rett), grunn)
ok, feil = [], {}
for i in kand:
    try:
        datalag.legg_paa_husark(base, {i: datalag._flytt_fasader(copy.deepcopy(alle[i]))})
        ok.append(i)
    except BaseException as e:
        feil[i] = (type(e).__name__ + ': ' + str(e))[:220]
json.dump({'ok': ok, 'feil': feil}, open(os.path.join(T, 'oppdrag', '25-kandidater.json'), 'w'), ensure_ascii=False, indent=0)
print('KAND', len(kand), 'OK', len(ok), 'FEIL', len(feil))
for i, m in feil.items():
    print(i, '|', m[:170])
