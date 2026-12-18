#!/usr/bin/env python3
"""LIGNER (ligner-16122026, Vegar 16.12: «Det holder med at folk kjenner igjen huset», regel A6): sorterer alle husark som ikke er
godkjent i TEGNES og HOLDES, og skriver kilder/husark-ligner.json (id -> {ja, regel, grunn, dato}) og rapport/ligner/liste.md.

    ~/sot-maskin/py/bin/python verktoy/ligner.py            skriver kildefila og lista
    ~/sot-maskin/py/bin/python verktoy/ligner.py --tørt     bare lista (ingen kildefil)
    ~/sot-maskin/py/bin/python verktoy/ligner.py --hold id:grunn …   legger hus i HOLDES med grunn (nye røde linjer i reglene)

TEGNES: minst én lest fasade mot gate eller plass, og ingen hard stopp.
HARD STOPP: identitet uavklart / utgått / lagt inn i et annet ark • deler[] i arket som ikke er ført inn i tegningen • Vegars lag
(kilder/vegar.json, Vegars dom, tillegg.vind) eller MAALT_TVING • en lest fasade uten vegg i kartet, eller avvik mellom arkets og
kartets vegglengde over 1,5 m eller over 15 % • alle de leste åpningene måtte tas ut (ingenting igjen å tegne).
RETTES PER ELEMENT (fredag-1, 18.12, datalag._ligner_rett), holder ikke huset: åpning over kartets vegg, for nær hjørne (regel 04),
oppå hverandre (regel 48). Rytme (regel 17) og blank lest vegg (regel 44) stopper ikke. Hva som er rettet, står nederst i lista.
STOPPER IKKE: avvik under grensa, usette vegger, usikker valm/møneplass, manglende mottakskontroll, farge ikke dømt.
Idempotent: samme ark gir samme fil (datoen beholdes for hus som står som før). godkjent.ja i arkene røres ikke.
"""
import datetime
import json
import os
import re
import sys

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT)
import datalag  # noqa: E402

REGEL = 'A6 ligner (ligner-16122026)'
GRENSE_M, GRENSE_P = 1.5, 0.15
GATE = re.compile(r'gat|gaten|gate\b|plass|torv|kryss|brygg|kai|promenad|vindebro|vollgrav|innkjørsel|sti\b|stien|veien|vei\b|brua', re.I)
BAK = re.compile(r'mot (gården|gårdsplassen|gårdsrommet|hagen|nabo)', re.I)
IDENT = re.compile(r'feil hus|identitet\w* (er )?uavklar|uavklart identitet|forveksl|annet hus enn|ikke dette huset', re.I)
OPPSL = ['Torvet', 'Torvgat', 'Voldportgat', 'Kirkegat', 'Raadhusgat|Rådhusgat', 'Toldbodgat']


def mot_gate(F):
    v = F.get('vender') or ''
    if BAK.search(v) and not GATE.search(BAK.sub('', v)):
        return False
    # uten tekst i «vender»: fasaden er lest i et gatebilde (Street View tas fra gata)
    return bool(GATE.search(v)) or bool(F.get('bilde')) and not BAK.search(v)


def vegar_ider():
    s = set()
    p = os.path.join(ROT, 'kilder', 'vegar.json')
    if os.path.exists(p):
        s |= {r['id'] for r in json.load(open(p, encoding='utf8'))}
    t = os.path.join(os.path.dirname(ROT), 'gemini-test', 'tving-ider.txt')
    tving = set(os.environ.get('MAALT_TVING', '').replace(',', ' ').split())
    if os.path.exists(t):
        tving |= set(open(t).read().replace(',', ' ').split())
    return s, tving


def tell(vind, trapper):
    v = [w for w in vind or []]
    return dict(vinduer=sum(1 for w in v if w[9] in (0, 3)), dorer=sum(1 for w in v if w[9] == 1), porter=sum(1 for w in v if w[9] == 2),
                trapper=len(trapper or []))


def avgjor(id_, a, VEG, TVING, DOM, INN, U):
    """('TEGNES'|'HOLDES', grunn, info)."""
    T = (a.get('tegning') or {}).get('bygg')
    if not T:
        return 'HOLDES', 'arket har ingen tegning', {}
    if a.get('utgaatt') or id_ in INN or IDENT.search(json.dumps(a.get('godkjent'), ensure_ascii=False)):
        return 'HOLDES', 'identitet uavklart / arket peker på et annet hus', {}
    if id_ in VEG or id_ in DOM or ((a.get('tillegg') or {}).get('vind')):
        return 'HOLDES', 'Vegars lag (vegar.json / dom / tillegg.vind)', {}
    if id_ in TVING:
        return 'HOLDES', 'MAALT_TVING', {}
    if a.get('deler') and 'deler' not in (a.get('tegning') or {}):
        return 'HOLDES', 'deler[] i arket er ikke ført inn i tegningen', {}
    leste = [F for F in a.get('fasader') or [] if not datalag._ikke_maalt(F) and F.get('venstre')]
    if not leste:
        return 'HOLDES', 'ingen lest fasade', {}
    if not any(mot_gate(F) for F in leste):
        return 'HOLDES', 'ingen lest fasade mot gate eller plass', {}
    x = json.loads(json.dumps(T))
    datalag.legg_paa_tillegg(x, a); datalag.legg_paa_utfylling(x, U.get(id_))
    # sammensatt hus (fredag-2): hver fasade på kroppen veggen hører til, hovedkroppen eller en del
    D = json.loads(json.dumps(a['tegning'].get('deler') or []))
    UD = datalag.utfylling_deler(T, D, U.get(id_))
    for y in D:
        y['vind'] = list(y.get('vind') or []) + (UD.get(y['id']) or [])
    LA = datalag.ligner_fordel(x, D, a)
    K = [(k, LA[k['id']]) for k in [x] + D if k is x or LA[k['id']]['fasader']]
    ok, feil = [], []
    for k, ak in K:
        o, f = datalag.ligner_fasader(k, ak); ok += o; feil += f
    if feil:
        return 'HOLDES', f"lest fasade uten vegg i kartet ({feil[0][0]})", {}
    for r in ok:
        if r['avvik'] > GRENSE_M or r['avvik'] > GRENSE_P * r['L_ark']:
            return 'HOLDES', (f"veggavvik over grensa: «{r['F'].get('navn')}» arket {r['L_ark']} m, kartet {r['L_kart']} m "
                              f"(avvik {r['avvik']} m)"), {}
    def samle(hus, felt):
        return [w for k in hus for w in (k.get(felt) or [])]
    for0 = tell(samle([x] + D, 'vind'), samle([x] + D, 'trapper'))
    y = [datalag.legg_paa_ligner(json.loads(json.dumps(k)), ak) for k, ak in K] + [k for k in D if not LA[k['id']]['fasader']]
    # kontrollen retter elementet, ikke huset (fredag-1): loggen viser hva som er flyttet, senket og tatt ut
    logg = [q for k, ak in K for q in datalag.ligner_logg(k, ak)]
    if logg and not any(datalag.ligner_elementer(k, ak)[0] for k, ak in K):
        return 'HOLDES', f"alle leste åpninger måtte tas ut ({logg[0][2]})", {}
    if any(map(datalag.er_inngang, samle([x] + D, 'vind'))) and not any(map(datalag.er_inngang, samle(y, 'vind'))):
        return 'HOLDES', 'huset ville mistet den eneste døra', {}
    etter = tell(samle(y, 'vind'), samle(y, 'trapper'))
    return 'TEGNES', f"{len(ok)} leste vegger, største avvik {max(r['avvik'] for r in ok)} m", dict(
        vegger=len(ok), foer=for0, etter=etter, maks_avvik=max(r['avvik'] for r in ok), logg=logg)


def rekkefolge(a):
    t = ' '.join([a.get('navn') or ''] + [F.get('vender') or '' for F in a.get('fasader') or []])
    for i, m in enumerate(OPPSL):
        if re.search(m, t):
            return i
    return len(OPPSL)


def main():
    tort = '--tørt' in sys.argv or '--tort' in sys.argv
    hold = {}
    if '--hold' in sys.argv:
        for s in sys.argv[sys.argv.index('--hold') + 1:]:
            if s.startswith('--'):
                break
            i, g = s.split(':', 1); hold[i] = g
    A = datalag.husark_alle(); VEG, TVING = vegar_ider(); DOM = datalag.dom_hus(); INN = datalag.husark_inn()
    U = datalag.utfylling_v39() if datalag.UTFYLLING else {}
    gml = {}
    if os.path.exists(datalag.LIGNER_FIL):
        gml = json.load(open(datalag.LIGNER_FIL, encoding='utf8')).get('hus') or {}
        for i, r in gml.items():   # holdt for hånd tidligere (nye røde linjer): står til grunnen tas ut av fila
            if not r.get('ja') and r.get('manuell') and not r['grunn'].startswith('nye røde linjer i regel'):   # de rettes nå per element
                hold.setdefault(i, r['grunn'])
    idag = datetime.date.today().isoformat()
    tegnes, holdes, hus = [], [], {}
    for id_, a in sorted(A.items()):
        if (a.get('godkjent') or {}).get('ja') or not a.get('fasader'):
            continue
        dom, grunn, info = avgjor(id_, a, VEG, TVING, DOM, INN, U)
        if dom == 'TEGNES' and id_ in hold:
            dom, grunn = 'HOLDES', hold[id_]
        rad = dict(id=id_, navn=a.get('navn') or '', grunn=grunn, **info)
        (tegnes if dom == 'TEGNES' else holdes).append(rad)
        r = dict(ja=dom == 'TEGNES', regel=REGEL, grunn=grunn)
        if id_ in hold and dom == 'HOLDES':
            r['manuell'] = True
        g0 = gml.get(id_) or {}
        r['dato'] = g0['dato'] if g0 and {k: g0.get(k) for k in ('ja', 'grunn')} == {k: r.get(k) for k in ('ja', 'grunn')} else idag
        hus[id_] = r
    # lista
    ark = {r['id']: A[r['id']] for r in tegnes}
    tegnes.sort(key=lambda r: (rekkefolge(ark[r['id']]), r['navn']))
    sum_g = {}
    for r in holdes:
        k = re.sub(r'\s*\(.*$|:.*$', '', r['grunn'])
        sum_g[k] = sum_g.get(k, 0) + 1
    S = lambda key: sum(r[key][k] for r in tegnes for k in ('vinduer', 'dorer', 'porter'))
    L = [f"# LIGNER: hus som tegnes fra leste fasader uten godkjenning ({idag})", '',
         f"Regel {REGEL}. Kilde: kilder/husark-ligner.json. Skript: verktoy/ligner.py.", '',
         f"- TEGNES: {len(tegnes)}", f"- HOLDES: {len(holdes)}"] + [f"  - {k}: {v}" for k, v in sorted(sum_g.items(), key=lambda q: -q[1])]
    if tegnes:
        f0 = {k: sum(r['foer'][k] for r in tegnes) for k in ('vinduer', 'dorer', 'porter', 'trapper')}
        e0 = {k: sum(r['etter'][k] for r in tegnes) for k in ('vinduer', 'dorer', 'porter', 'trapper')}
        L += ['', 'Sum på TEGNES-husene, før → etter: ' + ', '.join(f"{k} {f0[k]} → {e0[k]}" for k in f0)]
    L += ['', '## TEGNES', '', '| id | navn/adresse | leste vegger | maks avvik m | vinduer | dører | porter | trapper |', '|---|---|---|---|---|---|---|---|']
    for r in tegnes:
        f, e = r['foer'], r['etter']
        L.append(f"| {r['id']} | {r['navn']} | {r['vegger']} | {r['maks_avvik']} | " + ' | '.join(f"{f[k]} → {e[k]}" for k in ('vinduer', 'dorer', 'porter', 'trapper')) + ' |')
    L += ['', '## HOLDES', '', '| id | navn | grunn |', '|---|---|---|'] + [f"| {r['id']} | {r['navn']} | {r['grunn']} |" for r in holdes]
    navn = {0: 'vindu', 1: 'dør', 2: 'port', 3: 'element'}
    L += ['', '## RETTET PER ELEMENT (datalag._ligner_rett)', '', '| id | element | hva | grunn |', '|---|---|---|---|']
    for r in tegnes:
        for v, hva, g in r['logg']:
            el = (f"{'dør/port' if datalag.er_inngang(v) else navn.get(int(v[9]), 'element')} {v[7]} × {v[8]} m ved ({v[0]}, {v[1]})" if isinstance(v, list)
                  else f"trapp ved ({v['x']}, {v['y']})")
            L.append(f"| {r['id']} | {el} | {hva} | {g} |")
    tall = {}
    for r in tegnes:
        for _, hva, _g in r['logg']:
            tall[hva] = tall.get(hva, 0) + 1
    print('rettet per element: ' + ', '.join(f'{k} {v}' for k, v in tall.items()))
    os.makedirs(os.path.join(ROT, 'rapport', 'ligner'), exist_ok=True)
    open(os.path.join(ROT, 'rapport', 'ligner', 'liste.md'), 'w', encoding='utf8').write('\n'.join(L) + '\n')
    if not tort:
        json.dump(dict(om=f"Regel {REGEL}: husark som tegnes på ligner (leste fasader, ikke godkjent). Skrevet av verktoy/ligner.py; "
                          "datalag.bygg_fra_arkene -> legg_paa_ligner. godkjent.ja i arkene røres ikke.", hus=hus),
                  open(datalag.LIGNER_FIL, 'w', encoding='utf8'), ensure_ascii=False, indent=1, sort_keys=True)
    print(f"TEGNES {len(tegnes)}, HOLDES {len(holdes)}: " + ', '.join(f"{k} {v}" for k, v in sum_g.items()))
    print(('(tørt) ' if tort else '') + 'rapport/ligner/liste.md')


if __name__ == '__main__':
    main()
