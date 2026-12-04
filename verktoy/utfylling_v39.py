#!/usr/bin/env python3
"""utfylling-v39 (midlertidig) (PAG-1831, Vegar 24.11 06:27, valg A): hus uten godkjent husark får v39-vinduene tilbake.

    python3 verktoy/utfylling_v39.py --v39 <by.json fra d6cd102>   tar et nytt øyeblikksbilde av v39 (kilder/husregister/v39-vinduer.json)
    python3 verktoy/utfylling_v39.py                                skriver kilder/husregister/utfylling-v39.json og rapport/vinduer-2411/utfylling.md

Kilden er kartet slik v39 (d6cd102, /prove 19.11) tegnet det: blanke_vegger.py, vindusrytmen fra kvartaltegningene
(vinduer_regler.py), SV-auto og rettelsene, bygd med `python3 bygg.py server` i et eget worktree på d6cd102. Husregisteret
(PAG-1738) tok utfyllingen ut av kartet, så 278 hus sto med blanke vegger. Her legges den tilbake som et eget lag, merket.

For hvert v39-element (vindu, dør, port):
  1. Veggen: elementet festes til den veggen i dagens omriss det står på (under 0,6 m fra veggplanet, normalen samme vei,
     innenfor veggens lengde). Samme id går foran; ellers nærmeste vegg (omriss som er delt eller flyttet siden v39).
  2. Bare hus i registeret uten godkjent husark og utenfor Vegars dom. Godkjente hus røres ikke (arket eier dem).
  3. Det som dagens tegning alt har (samme type innen 0,3 m), legges ikke på igjen.
  4. Tas ut, og står i rapporten: over takfoten (regel 44), overlapp over 5 % med et element som står (regel 48).
  5. På godkjente hus: ikke på en vegg arket sier er «ikke sett» (felt_kilder.vegger_ikke_sett, vegglesning.ikke_sett_tekst).
Til slutt kjøres blanke_vegger.beregn på resultatet (samme regel som i v39-kjeden, dagens vegger), og blanke frie vegger som er
igjen på disse husene får vinduer i husets rytme, merket på samme måte.
Laget tegnes av datalag.bygg_fra_arkene (legg_paa_utfylling) på hus som tegnes fra arkets tegning. Godkjennes et ark, går huset
den andre veien, og utfyllingen forsvinner for det huset uten kodeendring.
"""
import json, math, os, sys
from datetime import date

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT, 'verktoy')); sys.path.insert(0, os.path.join(ROT, 'regler'))
os.environ['HUSREGISTER_UTFYLLING'] = '0'
import datalag  # noqa: E402
datalag.UTFYLLING = False
import husregister as HR  # noqa: E402
from vegglesning import LEST_GRENSE, paa_vegg, vegger_godkjent  # noqa: E402

SNAP = os.path.join(ROT, 'kilder', 'husregister', 'v39-vinduer.json')
UT = os.path.join(ROT, 'kilder', 'husregister', 'utfylling-v39.json')
RAPP = os.path.join(ROT, 'rapport', 'vinduer-2411')
KILDE = datalag.UTFYLLING_KILDE


def overlapp(a, b):   # = regel 48
    xa, ya, za, txa, tya, nxa, nya, wa, ha = a[:9]
    xb, yb, zb, nxb, nyb, wb, hb = b[0], b[1], b[2], b[5], b[6], b[7], b[8]
    if nxa * nxb + nya * nyb < 0.9:
        return 0.0
    dx, dy = xb - xa, yb - ya
    if abs(dx * nxa + dy * nya) > 0.6:
        return 0.0
    langs = dx * txa + dy * tya
    ox = min(wa / 2, langs + wb / 2) - max(-wa / 2, langs - wb / 2)
    oz = min(za + ha / 2, zb + hb / 2) - max(za - ha / 2, zb - hb / 2)
    if ox <= 0 or oz <= 0:
        return 0.0
    m = min(wa * ha, wb * hb)
    return ox * oz / m if m > 0 else 0.0


def vegger(x):
    """Kantene i omrisset med utovernormal: [(a, u, n, L)]."""
    P = x['p']; n = len(P)
    A2 = sum(P[k][0] * P[(k + 1) % n][1] - P[(k + 1) % n][0] * P[k][1] for k in range(n))
    s = 1 if A2 > 0 else -1          # mot klokka: utover = (uy, -ux)
    ut = []
    for k in range(n):
        a, c = P[k], P[(k + 1) % n]
        L = math.hypot(c[0] - a[0], c[1] - a[1])
        if L < 0.3:
            continue
        u = ((c[0] - a[0]) / L, (c[1] - a[1]) / L)
        ut.append((a, u, (s * u[1], -s * u[0]), L))
    return ut


def snapshot(sti):
    B = json.load(open(sti, encoding='utf8'))['bygg']
    S = {b['id']: b['vind'] for b in B if 'id' in b and not b.get('skjul') and b.get('vind')}
    json.dump(dict(kilde='v39: d6cd102 (/prove 19.11), bygd med «python3 bygg.py server» i eget worktree 24.11 (PAG-1831); '
                         'vind per bygg slik v39-kartet tegnet dem (ut/server/data/by.json)',
                   antall=sum(len(v) for v in S.values()), bygg=len(S), vind=S),
              open(SNAP, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print(f'øyeblikksbilde: {sum(len(v) for v in S.values())} elementer på {len(S)} bygg -> {SNAP}')


def main():
    S = json.load(open(SNAP, encoding='utf8'))['vind']
    D = datalag.alle()
    reg = {x['id'] for x in HR.registerhus(D)}
    GOD = datalag.husark_ark(); god, dom = set(GOD), set(datalag.dom_hus())
    mål = reg - god - dom
    VGOD = vegger_godkjent(D, GOD, dom)
    # vegger som skal fylles på godkjente hus: fri, ≥ 3 m, ingen fasade i arket langs dem (lest < 5 %), ingen kilde som sier blank
    # ... og ingen «ikke sett» i arket (felt_kilder.vegger_ikke_sett, PAG-1894): en vegg ingen kilde viser er ukjent og står blank
    MAAL_V = {i: [r['w'] for r in rs if r['lest'] < LEST_GRENSE and not r['kilde_blank'] and not r.get('ikke_sett')]
              for i, rs in VGOD.items()}
    LLG = {i: datalag.lest_linjer(GOD[i]) for i in VGOD}
    def ulest_vegg(idn, v):
        return any(paa_vegg(v, w) for w in MAAL_V.get(idn, [])) and datalag.ulest(v, LLG[idn])
    def under_tak(x, v):
        t = datalag.tak_t(x, v[0] - v[5] * 0.4, v[1] - v[6] * 0.4)
        return t is not None and v[2] + v[8] / 2 <= x['h'] + t * (x.get('th') or 0.82) - 0.1
    lagt_g = {}
    B = {x['id']: x for x in D['bygg'] if 'id' in x}
    synlige = [x for x in D['bygg'] if not x.get('skjul') and len(x.get('p') or []) > 2]
    W = {x['id']: vegger(x) for x in synlige}
    rute = {}   # 3 m-ruter med alle elementer som står (og de som legges til)
    def i_rute(v, eier):
        rute.setdefault((math.floor(v[0] / 3), math.floor(v[1] / 3)), []).append((eier, v))
    for x in synlige:
        for v in x.get('vind') or []:
            i_rute(v, x['id'])
    def overlapper(v):
        cx, cy = math.floor(v[0] / 3), math.floor(v[1] / 3)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for _, w in rute.get((cx + dx, cy + dy), ()):
                    if max(overlapp(v, w), overlapp(w, v)) > 0.05:
                        return True
        return False
    bbox = {x['id']: (min(q[0] for q in x['p']) - 1, min(q[1] for q in x['p']) - 1, max(q[0] for q in x['p']) + 1, max(q[1] for q in x['p']) + 1)
            for x in synlige}

    def finn_vegg(v, id39):
        best = None
        for x in synlige:
            b = bbox[x['id']]
            if not (b[0] <= v[0] <= b[2] and b[1] <= v[1] <= b[3]):
                continue
            for a, u, n, L in W[x['id']]:
                if v[5] * n[0] + v[6] * n[1] < 0.9:
                    continue
                d = (v[0] - a[0]) * n[0] + (v[1] - a[1]) * n[1]
                t = (v[0] - a[0]) * u[0] + (v[1] - a[1]) * u[1]
                if abs(d) < 0.6 and -0.3 < t < L + 0.3:
                    nøkkel = (x['id'] != id39, abs(d))
                    if best is None or nøkkel < best[0]:
                        best = (nøkkel, x['id'], a, u, n, L, d, t)
        return best

    lagt, logg = {}, dict(finnes=0, godkjent=0, dom=0, utenfor_registeret=0, ingen_vegg=0, over_takfoten=[], overlapp=[])
    for id39 in sorted(S):
        for v in S[id39]:
            f = finn_vegg(v, id39)
            if f is None:
                logg['ingen_vegg'] += 1; continue
            _, idn, a, u, n, L, d, t = f
            godkjent = idn in MAAL_V
            if idn not in mål and not (godkjent and ulest_vegg(idn, v)):
                logg['godkjent' if idn in god else 'dom' if idn in dom else 'utenfor_registeret'] += 1; continue
            x = B[idn]
            if any(w[9] == v[9] and math.hypot(w[0] - v[0], w[1] - v[1]) < 0.3 and abs(w[2] - v[2]) <= 1.5 for w in x.get('vind') or []):
                logg['finnes'] += 1; continue
            v = list(v)
            if abs(d) > 0.02:                 # veggen har flyttet seg litt siden v39: elementet på dagens veggplan
                v[0], v[1] = round(v[0] - d * n[0], 2), round(v[1] - d * n[1], 2)
            ark = x.get('arker') or []
            if v[9] != 3 and v[2] + v[8] / 2 > x['h'] - 0.1 and not any(math.hypot(v[0] - q[0], v[1] - q[1]) < 1.5 for q in ark) \
                    and not (godkjent and under_tak(x, v)):
                logg['over_takfoten'].append((idn, id39, v[:3])); continue
            if overlapper(v):
                logg['overlapp'].append((idn, id39, v[:3])); continue
            i_rute(v, idn)
            L_ = (lagt_g if godkjent else lagt).setdefault(idn, dict(vind=[], opphav=[]))
            L_['vind'].append(v); L_['opphav'].append(f'v39 {id39}' + (f' (veggen flyttet {abs(d):.2f} m)' if abs(d) > 0.02 else ''))

    # blanke frie vegger som er igjen (dagens omriss): blanke_vegger.beregn på kartet med laget lagt på, som i v39-kjeden
    import blanke_vegger as BV
    for idn, L_ in list(lagt.items()) + list(lagt_g.items()):
        B[idn]['vind'] = list(B[idn].get('vind') or []) + L_['vind']
    nye, bvlogg = BV.beregn(D)
    n_bv = n_bv_g = 0
    for idn, vs in nye.items():
        godkjent = idn in MAAL_V
        if idn not in mål and not godkjent:
            continue
        fra = len(B[idn].get('vind') or [])
        for v in vs[fra:]:
            if godkjent and not ulest_vegg(idn, v):
                continue                    # blank vegg som arket leser (eller som en kilde sier er blank): blank etter kilde
            if overlapper(v):
                logg['overlapp'].append((idn, 'blanke_vegger', v[:3])); continue
            i_rute(v, idn)
            if godkjent:
                n_bv_g += 1; B[idn]['vind'] = list(B[idn].get('vind') or []) + [v]
            else:
                n_bv += 1
            L_ = (lagt_g if godkjent else lagt).setdefault(idn, dict(vind=[], opphav=[]))
            L_['vind'].append(v); L_['opphav'].append('blanke_vegger.py (v39-regelen) på dagens vegg, husets rytme')
    # Vegger uten lesning som fortsatt er blanke (regel 44): v39 hadde ingen vinduer der, eller v39-vinduene står over den målte
    # takfoten (garasjer og uthus med takfot 1,9–2,4 m, der v39 tegnet 6,0 m), og blanke_vegger.py får ingen rad under takfoten.
    # Da legges vinduer i husets rytme på aksene til blanke_vegger (vinduer_regler.akser på den frie strekningen); står ingen rad
    # under takfoten, et lavt vindu (0,6 m høyt, toppen 0,3 m under takfoten), som et stallvindu. Merket som resten av laget.
    import numpy as np, vinduer_regler as VR, vegglesning as VL
    n_lav = 0
    for idn, rs in VL.blanke_godkjent(D).items():
        x = B[idn]; P = np.array(x['p'], float); b, hh, rader = BV.rytme(x)
        for r, st in rs:
            if st != 'uten':
                continue
            w = r['w']; lagt_her = 0
            for f0, f1 in w['fri']:
                if f1 - f0 < 1.5:
                    continue
                fra_ = lagt_her
                for t in [f0 + t_ for t_ in (VR.akser(f1 - f0) or [(f1 - f0) / 2])] + [None]:
                    if t is None:              # ingen akse klarte hjørnet (kort vegg, bredt vindu): ett vindu midt på strekningen
                        if lagt_her > fra_:
                            break
                        t = (f0 + f1) / 2
                    q = w['a'] + w['u'] * t
                    rad = [z for z in rader if z + hh / 2 <= x['h'] - 0.2]
                    if rad:
                        mål_ = [(z, b, hh) for z in rad]; hvordan = 'husets rytme'
                    else:
                        h2 = round(min(0.6, x['h'] - 1.0), 2); b2 = round(min(b, 0.6), 2)
                        if h2 < 0.3:
                            continue
                        mål_ = [(x['h'] - 0.3 - h2 / 2, b2, h2)]; hvordan = f'lavt vindu {b2:.1f} × {h2:.1f} m under takfoten {x["h"]:.1f} m'
                    for z, bb, hv in mål_:
                        if not VR.hjorne_ok(P, q, bb):
                            continue
                        v = VR.element(P, q, round(bb, 2), w['n'], z, round(bb, 2), round(hv, 2), 0)
                        if not ulest_vegg(idn, v) or overlapper(v):
                            continue
                        i_rute(v, idn); lagt_her += 1; n_lav += 1
                        x['vind'] = list(x.get('vind') or []) + [v]
                        L_ = lagt_g.setdefault(idn, dict(vind=[], opphav=[]))
                        L_['vind'].append(v); L_['opphav'].append(f'blanke_vegger.py (v39-regelen) på dagens vegg uten lesning, {hvordan}')
            if not lagt_her:
                print('  ikke fylt:', idn, r['az'], round(w['L'], 1), w['fri'])
    n_bv_g += n_lav
    # per godkjent hus: vegger lest | vegger med utfylling | vegger blanke etter kilde (Fable-mottak 24.11 07:20 pkt. 4)
    for idn, rs in VGOD.items():
        uv = (lagt_g.get(idn) or {}).get('vind') or []
        for r in rs:
            r['utfylling'] = sum(1 for v in uv if paa_vegg(v, r['w']))
            r['vind_naa'] = sum(1 for v in (B[idn].get('vind') or []) if paa_vegg(v, r['w'])) - r['utfylling']
        if idn in lagt_g:
            lagt_g[idn]['vegger'] = [dict(retning=r['az'], lengde=round(r['w']['L'], 1), elementer=r['utfylling'])
                                     for r in rs if r['utfylling']]

    n = sum(len(L_['vind']) for L_ in lagt.values())
    json.dump(dict(kilde=KILDE,
                   grunnlag='v39 (d6cd102) slik kartet tegnet det: blanke_vegger.py, kvartaltegningens vindusrytme, SV-auto og '
                            'rettelsene; kilder/husregister/v39-vinduer.json festet til dagens vegger (verktoy/utfylling_v39.py). '
                            'Gjettet, ikke lest: forsvinner for et hus når husarket godkjennes.',
                   laget=str(date.today()), sak='PAG-1831', antall=n, hus=dict(sorted(lagt.items())),
                   kilde_ulest=datalag.UTFYLLING_KILDE_ULEST,
                   grunnlag_ulest='Fable-mottak 24.11 07:20 (regel 44 på godkjente hus): fri vegg ≥ 3 m som det godkjente husarket ikke '
                                  'har en fasade langs, får v39-vinduene på den veggen (og blanke_vegger.py der v39 ikke hadde noen). '
                                  'Tegnes bare når elementet står over 0,6 m fra alle fasadene arket leser (datalag.utfylling_ulest_for).',
                   antall_ulest=sum(len(L_['vind']) for L_ in lagt_g.values()), godkjent_ulest=dict(sorted(lagt_g.items()))),
              open(UT, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    os.makedirs(RAPP, exist_ok=True)
    with open(os.path.join(RAPP, 'utfylling.md'), 'w', encoding='utf8') as f:
        f.write(f"# utfylling-v39 (midlertidig), {date.today()}\n\n"
                f"{n} elementer på {len(lagt)} hus ({n - n_bv} fra v39, {n_bv} fra blanke_vegger.py på dagens vegger). "
                f"Hus som kan få utfylling: {len(mål)} (registeret {len(reg)}, godkjent {len(god & reg)}, Vegars dom {len(dom & reg)}).\n\n"
                f"Ikke lagt på: finnes i tegningen {logg['finnes']}, på godkjent hus {logg['godkjent']}, på hus i Vegars dom {logg['dom']}, "
                f"utenfor registeret {logg['utenfor_registeret']}, ingen vegg i dagens omriss {logg['ingen_vegg']}, "
                f"over takfoten {len(logg['over_takfoten'])}, overlapp {len(logg['overlapp'])}.\n\n")
        ng = sum(len(L_['vind']) for L_ in lagt_g.values())
        f.write(f"## Godkjente husark: vegger uten lesning ({datalag.UTFYLLING_KILDE_ULEST})\n\n"
                f"{ng} elementer på {len(lagt_g)} godkjente hus ({ng - n_bv_g} fra v39, {n_bv_g} fra blanke_vegger.py). "
                "Frie vegger ≥ 3 m. «lest» = fasade i arket langs veggen (andel av lengden); «utfylling» = veggen uten lesning fikk "
                "elementer; «blank etter kilde» = arket leser veggen og den er blank, eller en kilde i arket sier at den er blank.\n\n"
                "| hus | vegger lest | vegger med utfylling | vegger blanke etter kilde | uleste vegger uten utfylling |\n|---|---|---|---|---|\n")
        def vt(r):
            return f"{r['az']}° {r['w']['L']:.1f} m"
        for idn, rs in VGOD.items():
            lest = [f"{vt(r)} ({r['vind_naa']})" for r in rs if r['lest'] >= 0.05 and r['vind_naa']]
            utf = [f"{vt(r)} (+{r['utfylling']})" for r in rs if r['utfylling']]
            bl = [vt(r) + (f" «{r['kilde_blank'][:60]}»" if r['kilde_blank'] else f" ikke sett «{r['ikke_sett'][:60]}»"
                           if r.get('ikke_sett') and r['lest'] < 0.05 else ' (lest: ' + ', '.join(r['fasader']) + ')')
                  for r in rs if not r['vind_naa'] and not r['utfylling'] and (r['lest'] >= 0.05 or r['kilde_blank'] or r.get('ikke_sett'))]
            rest = [vt(r) + (f" ({r['vind_naa']} fra før)" if r['vind_naa'] else '') for r in rs
                    if r['lest'] < 0.05 and not r['kilde_blank'] and not r.get('ikke_sett') and not r['utfylling']]
            nv = (GOD[idn].get('navn') or B[idn].get('navn') or '').replace('|', '/')
            f.write(f"| {idn} {nv} | {'; '.join(lest) or '–'} | {'; '.join(utf) or '–'} | {'; '.join(bl) or '–'} | {'; '.join(rest) or '–'} |\n")
        f.write('\n')
        for k in ('over_takfoten', 'overlapp'):
            if logg[k]:
                f.write(f"## {k.replace('_', ' ')}\n\n" + ''.join(f"- {a} (v39 {b}): {c}\n" for a, b, c in logg[k]) + '\n')
    print(f"godkjente, vegger uten lesning: {sum(len(L_['vind']) for L_ in lagt_g.values())} elementer på {len(lagt_g)} hus ({n_bv_g} fra blanke_vegger)")
    print(f"{n} elementer på {len(lagt)} hus ({n_bv} fra blanke_vegger); " +
          ', '.join(f"{k} {v if isinstance(v, int) else len(v)}" for k, v in logg.items()))


if __name__ == '__main__':
    if '--v39' in sys.argv:
        snapshot(sys.argv[sys.argv.index('--v39') + 1])
    else:
        main()
