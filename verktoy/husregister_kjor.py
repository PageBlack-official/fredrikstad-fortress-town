#!/usr/bin/env python3
"""Husregisteret, verktøyet (PAG-1738). Logikken står i husregister.py i rota (deles med regelsjekkene).

    python3 verktoy/husregister_kjor.py status    kilder/husregister/register.json (én post per hus: tilstand, kilde per felt,
                                             opphav per vindu) og rapport/husregister/status.md (tall per tilstand og klasse)
"""
import json, os, sys
from collections import Counter

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT)
sys.path.insert(0, os.path.join(ROT, "verktoy"))
import husregister as HR  # noqa: E402


def status():
    reg = HR.bygg_register()
    # tegningsgrunnlaget per hus (kartet bygges bare fra arkene, PAG-1738): godkjent husark, Vegars dom eller arkets tegning.
    # «foreldet»: råmaterialet (modell, rettelser, kilder) har endret seg siden huset ble lest inn i arket; kartet tegner arket
    # til huset er lest på nytt (python3 verktoy/husregister_ark.py --tegning <id>)
    import husregister_ark as HA
    import datalag
    god, dom, alle_ark = datalag.husark_ark(), datalag.dom_hus(), datalag.husark_alle()
    foreldet = set(HA.tegning(tort=True)[0])
    for h in reg:
        i = h['id']
        h['grunnlag'] = ('husark' if i in god else 'dom' if i in dom else
                         'arkets tegning' if (alle_ark.get(i) or {}).get('tegning') else 'mangler')
        h['tegning_foreldet'] = i in foreldet
    os.makedirs(HR.REG_DIR, exist_ok=True)
    with open(os.path.join(HR.REG_DIR, 'register.json'), 'w', encoding='utf8') as f:
        f.write('{"hus": [\n' + ',\n'.join(json.dumps(h, ensure_ascii=False, separators=(',', ':')) for h in reg) + '\n]}\n')
    T = Counter(h['tilstand'] for h in reg)
    FK = {f: Counter(h['felt'][f]['klasse'] for h in reg if f in h['felt']) for f in HR.FELT}
    VK = Counter()
    for h in reg:
        VK.update(h['vinduer']['per_klasse'])
    IK = Counter(f for h in reg for f in h['ikke_kildet'])
    L = ['# Husregisteret: status', '', f'{len(reg)} hus i Gamlebyen-avgrensningen (samme utvalg som husark-kalkylen).', '',
         '## Tilstand per hus', '', '| tilstand | hus |', '|---|---|']
    L += [f'| {t} | {T.get(t, 0)} |' for t in ('ferdig', 'ukontrollert', 'ukjent', 'roedt')]
    G = Counter(h['grunnlag'] for h in reg)
    L += ['', '## Hva kartet tegner huset fra', '', '| grunnlag | hus |', '|---|---|']
    L += [f'| {g} | {G.get(g, 0)} |' for g in ('arkets tegning', 'husark', 'dom', 'mangler')]
    L += ['', f"Tegning eldre enn råmaterialet (leses inn på nytt med `husregister_ark.py --tegning <id>`): "
              f"{sum(1 for h in reg if h['tegning_foreldet'])} hus."]
    L += ['', '## Kilde per felt (antall hus)', '', '| felt | ' + ' | '.join(HR.KILDET + ('utfylling', 'ukjent', 'justering')) + ' |',
          '|---' * (len(HR.KILDET) + 4) + '|']
    for f in HR.FELT:
        L.append(f'| {f} | ' + ' | '.join(str(FK[f].get(k, 0)) for k in HR.KILDET + ('utfylling', 'ukjent', 'justering')) + ' |')
    n = sum(VK.values())
    L += ['', f'## Vinduer, dører og porter: {n} elementer', '']
    L += [f'- {k}: {v} ({100 * v / max(n, 1):.0f} %)' for k, v in VK.most_common()]
    L += ['', '## Felt uten kilde (antall hus)', ''] + [f'- {f}: {v}' for f, v in IK.most_common()]
    M = [h for h in reg if h.get('motsier')]
    if M:
        L += ['', '## Rødt: kilden i husarket motsier kartet', '']
        L += [f"- {h['navn'] or h['id']} ({h['id']}): " + '; '.join(m['hva'] for m in h['motsier']) for h in M]
    KA = Counter(k['klasse'] for h in reg for k in (h.get('kilder_i_arket') or {}).values())
    if KA:
        L += ['', f"## Lest i husark som ikke er godkjent ennå ({sum(1 for h in reg if h.get('kilder_i_arket'))} hus, tegnes ikke)", '']
        L += [f'- {k}: {v} felt' for k, v in KA.most_common()]
    os.makedirs(os.path.join(ROT, 'rapport', 'husregister'), exist_ok=True)
    open(os.path.join(ROT, 'rapport', 'husregister', 'status.md'), 'w', encoding='utf8').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    {'status': status}[sys.argv[1] if len(sys.argv) > 1 else 'status']()
