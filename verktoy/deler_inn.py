#!/usr/bin/env python3
"""deler[] i husarket inn i arkets tegning, for hus som ikke er godkjent (fredag-2, 18.12).

Et hus som ikke er godkjent, tegnes fra arkets `tegning`. verktoy/geometri_dom_tegning.py skriver bare delene som er målt i DOM
(felt_kilder.deler «omriss_dom …») inn der. Dette skriptet gjør det samme med delene som står i arket fra lesningen:
  - hver del av type hus/mur blir en egen kropp «<id>~<n>» (tegning.deler) med arkets takfot, møne og takform
  - type bort tas ut av omrisset, type inn legger et annet bygg til hovedkroppen (tegning.inn; datalag.husark_inn skjuler det)
  - hovedkroppen får arkets takfot, møne og takform: kartets høyde var ett snitt over alle kroppene
  - fargene er kartets: delen arver husets (farge per vegg/del fra foto går via Vegars palett, ikke her). Arkets egen farge listes.
Tegningen leses som den står (tegning.bygg_udelt holder den udelte), så ingenting annet i arket eller kjeden følger med. Idempotent.

    ~/sot-maskin/py/bin/python verktoy/deler_inn.py [--tørt]     alle husark med deler[] som ikke står i tegningen
-> kilder/husark/<id>.json (tegning) og rapport/deler/liste.md"""
import json, os, sys

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT, 'verktoy'))
import datalag  # noqa: E402
import geometri_dom_tegning as GDT  # noqa: E402

AV = 'verktoy/deler_inn.py'
LISTE = os.path.join(ROT, 'rapport', 'deler', 'liste.md')


def kopi(v):
    return json.loads(json.dumps(v))


def del_opp(id_, a, data, ind):
    """(bygg, deler, logg) for huset med arkets deler som egne kropper."""
    T = a['tegning']; H = a['hus']
    x = kopi(T.get('bygg_udelt') or T['bygg'])
    inn = [d['fra'] for d in a['deler'] if d.get('type') == 'inn']
    if inn:
        datalag.husark_legg_inn(data, ind, x, a, id_)
    b = kopi(a); b['deler'] = [d for d in b['deler'] if d.get('type') != 'inn']; b.pop('omriss_dom_flytt', None); b.pop('geometri_kutt', None)
    b['geometri_dom'] = dict(verktoy=AV); b['felt_kilder'] = dict(b.get('felt_kilder') or {}, deler='omriss_dom')   # samme vei som DOM-delene
    for d in b['deler']:
        d.pop('vegg', None); d.pop('tak', None)
    x, deler, _ = GDT.legg_i_tegning(id_, x, b)
    x['h'] = float(H['takfot'])
    x['tak2'], x['gavl2'], x['th'] = datalag._husark_tak(x, b)
    x['takform'] = H['takform']['form']; x['sk'] = None
    for k in ('takakse', 'ph', 'tegnet_h'):
        x.pop(k, None)
    for felt in ('piper', 'arker'):
        if x.get(felt):
            x[felt] = [[q[0], q[1], round(x['h'] + (datalag.tak_t(x, q[0], q[1]) or 0) * x['th'], 2)] + list(q[3:]) for q in x[felt]]
    x['geometri_dom'] = dict(fil=f'kilder/husark/{id_}.json', deler=True, av=AV)
    for y in deler:
        y['husdel'].pop('geometri_dom', None); y['husdel']['av'] = AV
        y['geometri_dom'] = dict(av=AV)
    return x, deler, dict(av=AV, kilde=f'deler[] i kilder/husark/{id_}.json; arket er ikke godkjent', inn=inn,
                          deler=[dict(navn=d.get('navn'), type=d.get('type', 'hus'), takfot=d.get('takfot'), mone=d.get('mone'),
                                      form=(d.get('takform') or {}).get('form')) for d in a['deler']])


def main(tort=False):
    datalag.FRA_ARK = False
    data = datalag.alle(); ind = datalag.indeks(data['bygg'])
    datalag.FRA_ARK = True
    god, dom = datalag.husark_ark(), datalag.dom_hus()
    rader, feil = [], []
    for id_, a in sorted(datalag.husark_alle().items()):
        T = a.get('tegning') or {}
        if not a.get('deler') or not T.get('bygg') or id_ in god or id_ in dom:
            continue
        if 'deler' in T and T.get('deler_av') != AV:        # DOM-delene er alt skrevet inn av geometri_dom_tegning
            continue
        try:
            x, deler, logg = del_opp(id_, a, data, ind)
        except (SystemExit, KeyError, StopIteration, ValueError, TypeError) as e:
            feil.append((id_, a.get('navn') or '', f'{type(e).__name__}: {e}')); continue
        foer = T.get('bygg_udelt') or T['bygg']
        egne = [f"{d.get('navn')}: vegg {d['vegg']}" for d in a['deler'] if d.get('vegg')]
        rader.append((id_, (a.get('navn') or '').replace('|', '/')[:60], foer.get('h'), x['h'],
                      '; '.join(f"{d['type']} «{(d['navn'] or '')[:50]}» {d['takfot'] or ''}/{d['mone'] or ''} {d['form'] or ''}".strip() for d in logg['deler']),
                      '; '.join(egne)))
        a['tegning'] = dict(T, bygg_udelt=kopi(foer), bygg=x, deler=deler, inn=logg['inn'], deler_av=AV, deler_logg=logg)
        if not tort:
            json.dump(a, open(os.path.join(datalag.HUSARK_DIR, f'{id_}.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    L = ['# deler[] ført inn i tegningen som egne kropper', '', f'Skrevet av {AV}. {len(rader)} hus.', '',
         '| id | navn | takfot før | takfot nå (hovedkropp) | deler (takfot/møne form) | arkets egen delfarge, ikke brukt |', '|---|---|---|---|---|---|']
    L += ['| ' + ' | '.join(str(v) for v in r) + ' |' for r in rader]
    if feil:
        L += ['', '## Ikke ført inn', '', '| id | navn | grunn |', '|---|---|---|'] + [f'| {i} | {n} | {g} |' for i, n, g in feil]
    os.makedirs(os.path.dirname(LISTE), exist_ok=True)
    open(LISTE, 'w', encoding='utf8').write('\n'.join(L) + '\n')
    print(len(rader), 'hus delt', [r[0] for r in rader], '\nikke:', feil)


if __name__ == '__main__':
    main('--tørt' in sys.argv or '--tort' in sys.argv)
