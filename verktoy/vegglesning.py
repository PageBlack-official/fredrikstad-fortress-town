"""Vegglesning på godkjente husark (PAG-1831, Fable-mottak 24.11 07:20): hvilke frie vegger arket leser, og hvilke det ikke har
noen lesning for. Brukes av verktoy/utfylling_v39.py (utfylling på vegger uten lesning) og regel 44 (blank fri vegg uten kilde
er rød også på godkjente hus). Ingen sideeffekter ved import.

En vegg er lest når en fasade i arket ligger langs den (samme normal, under 1 m fra veggplanet) over minst 5 % av lengden.
Blank etter kilde: veggen er lest og blank, eller en kilde i arket sier at den er blank (BLANK_ETTER_KILDE, lest av hånd).
"""
import os, sys
ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT, 'verktoy'))
import datalag  # noqa: E402

LEST_GRENSE = 0.05


def dekning(w, LL):
    """Andelen av veggen w (VG.vegger) som arket leser, og navnene på fasadene som ligger langs den."""
    a, u, n, L = w['a'], w['u'], w['n'], w['L']; iv = []
    for p0, p1, nn, navn in LL:
        if nn[0] * n[0] + nn[1] * n[1] < 0.9:
            continue
        if max(abs((p[0] - a[0]) * n[0] + (p[1] - a[1]) * n[1]) for p in (p0, p1)) > 1.0:
            continue
        t0, t1 = ((p[0] - a[0]) * u[0] + (p[1] - a[1]) * u[1] for p in (p0, p1))
        t0, t1 = max(0.0, min(t0, t1)), min(L, max(t0, t1))
        if t1 > t0:
            iv.append((t0, t1, navn))
    iv.sort(); tot, cur = 0.0, None
    for t0, t1, _ in iv:
        if cur is None or t0 > cur[1]:
            tot += (cur[1] - cur[0]) if cur else 0.0; cur = [t0, t1]
        else:
            cur[1] = max(cur[1], t1)
    tot += (cur[1] - cur[0]) if cur else 0.0
    return tot / L, sorted({str(nv) for *_, nv in iv})


def paa_vegg(v, w):
    a, u, n = w['a'], w['u'], w['n']
    return (v[5] * n[0] + v[6] * n[1] >= 0.9 and abs((v[0] - a[0]) * n[0] + (v[1] - a[1]) * n[1]) < 0.6
            and -0.3 < (v[0] - a[0]) * u[0] + (v[1] - a[1]) * u[1] < w['L'] + 0.3)


# Vegger på godkjente hus som en kilde i arket sier er blanke, uten at arket har en fasade langs dem (fritekst i arket; leses av
# hånd, PAG-1831). {id: [(retning i grader (utover-normalen), sitat fra arket)]}
BLANK_ETTER_KILDE = {}

# Garasjer unntatt (Vegar 24.11 10:49, svar på kortet ae2403da: «Legg på /prove, unnta garasjer»). Godkjente garasjer med lav
# takfot (1,9–2,6 m) som bare fikk utfylling fordi regel 44 krevde det (lave vinduer / blanke_vegger.py på vegger uten lesning).
# Alle frie vegger uten lesning på disse husene er blanke etter kilde: ingen utfylling, regel 44 godtar dem. Vegger arket leser
# er som før. Uthus (også de med tegning.bygg.type garage) er ikke med.
UNNTATT_GARASJER_KILDE = 'Vegar 24.11 10:49: unnta garasjer'
UNNTATT_GARASJER = {
    'bnr-16300365',    # Garasje ved Cicignongata 5 (takfot 2,36)
    'bnr-193820573',   # Dobbelgarasje ved Cicignongata 5 (2,2)
    'bnr-193870139',   # Garasje ved Lammers gate 2 (2,6)
    'bnr-193870163',   # garasje bak Lammers gate 4 / Heibergs gate 31 (1,9)
    'bnr-193874363',   # Garasje bak Heibergs gate 33 (2,2)
    'bnr-193874371',   # garasje bak Heibergs gate 35 (2,2)
    'bnr-193874398',   # garasje bak Heibergs gate 39 (2,2)
    'bnr-193874428',   # garasje/bod inntil General Ohmes vei 30 (2,1)
    'bnr-300216650',   # garasje ved Lammers gate 2–4 (2,35)
    'bnr-193820832',   # uthuset (PAG-1889 rev6 / PAG-1892: gavlene uleste, regel 52 rød på utfylling uten unntaket)
}


# «Ikke sett» i arket (PAG-1894 FLETT 10, Fable 25.11 23:40): en vegg som felt_kilder sier ingen kilde viser, er ukjent, ikke feil,
# og får ikke utfylling. Hovedkroppen: felt_kilder.vegger_ikke_sett; en del (deler[], bygg «<id>~<n>»): deler[n].felt_kilder.vegger.
# Teksten etter «ikke sett» leses: står det retninger i grader (f.eks. «19° (11,1 m)»), gjelder det veggene med den retningen
# (± 20°); står det ingen grader, gjelder det alle veggene uten lesning på kroppen.
IKKE_SETT_TOL = 20


def ikke_sett_tekst(x, ark=None):
    """(retninger | 'alle', tekst) for kroppen x, eller (None, None) når arket ikke sier «ikke sett»."""
    import re
    if x.get('husdel'):
        t = (x['husdel'].get('felt_kilder') or {}).get('vegger')
    else:
        # hovedkroppen: arkets felt_kilder; et hus som tegnes fra arkets tegning, kan ha merket i tegningen (PAG-1970, nye vegger
        # fra omriss_dom, bygg.vegger_ikke_sett)
        t = ((ark or {}).get('felt_kilder') or {}).get('vegger_ikke_sett') or x.get('vegger_ikke_sett')
    if not isinstance(t, str):
        return None, None
    m = re.search(r'ikke sett', t, re.I)
    if not m:
        return None, None
    g = [int(d) % 360 for d in re.findall(r'(\d{1,3})\s*°', t[m.start():])]
    return (g or 'alle'), t


def ikke_sett_vegg(az, retn):
    if retn is None:
        return False
    return retn == 'alle' or any(abs((az - r + 180) % 360 - 180) <= IKKE_SETT_TOL for r in retn)


def vegger_godkjent(D, god, dom):
    """Per godkjent hus: veggene (≥ 3 m, fri) og om arket leser dem. {id: [dict(w, lest, fasader, kilde_blank)]}."""
    import vegger as VG, blanke_vegger as BV
    omg = VG.Omgivelser(D['bygg'], D['veier'], D['gardsrom'])
    B = {x['id']: x for x in D['bygg'] if 'id' in x}
    ut = {}
    for id_ in sorted(god):
        if id_ in dom or id_ not in B or B[id_].get('skjul'):
            continue
        x = B[id_]; LL = datalag.lest_linjer(god[id_]); rad = []
        retn, itekst = ikke_sett_tekst(x, god[id_])
        for w in VG.vegger(x, omg, slaa_sammen=True):
            if w['L'] < BV.MIN_L or w['felles'] >= 0.5:
                continue
            cov, navn = dekning(w, LL)
            kb = next((t for r, t in BLANK_ETTER_KILDE.get(id_, []) if abs((BV.az(w['n']) - r + 180) % 360 - 180) < 40), None)
            if kb is None and id_ in UNNTATT_GARASJER:
                kb = UNNTATT_GARASJER_KILDE
            a_ = round(BV.az(w['n']))
            ik = itekst if cov < LEST_GRENSE and ikke_sett_vegg(a_, retn) else None
            rad.append(dict(w=w, lest=round(cov, 2), fasader=navn, kilde_blank=kb, az=a_, ikke_sett=ik))
        ut[id_] = rad
    return ut


def blanke_godkjent(D=None):
    """Regel 44 på godkjente hus: {id: [(vegg, status)]} for frie vegger ≥ 3 m uten vinduer, der status er «lest» (arket leser
    veggen, blank etter kilde), «kilde» (BLANK_ETTER_KILDE), «ikke_sett» (felt_kilder.vegger_ikke_sett: ukjent, ikke feil) eller
    «uten» (ingen lesning: rød). Samme unntak som blanke_vegger.beregn:
    vegg dekket av nabohusets vinduer, blank i tegningen/merknad/Street View, fasade_rett."""
    import blanke_vegger as BV, json, math
    D = D or datalag.alle()
    god, dom = datalag.husark_ark(), set(datalag.dom_hus())
    B = {x['id']: x for x in D['bygg'] if 'id' in x}
    M = {}
    for m in json.load(open(os.path.join(ROT, 'kilder', 'bygg-merknader.json'), encoding='utf8'))['hus']:
        M.setdefault(m['id'], []).extend(m.get('vegg') or [])
    rute = {}
    for b in D['bygg']:
        if not b.get('skjul'):
            for v in b.get('vind') or []:
                rute.setdefault((math.floor(v[0] / BV.RUTE_N), math.floor(v[1] / BV.RUTE_N)), []).append((b['id'], v))
    ut = {}
    for id_, rs in vegger_godkjent(D, god, dom).items():
        x = B[id_]
        if not x.get('gml') or x.get('kirke') or id_ in datalag.EGNE_FASADER:
            continue
        for r in rs:
            w = r['w']
            if BV.vind_paa(x, w) or BV.dekket_av_nabo(id_, w, rute) or BV.blank_i_kilde(x, w, x['p'], M.get(id_, [])):
                continue
            st = 'lest' if r['lest'] >= LEST_GRENSE else 'kilde' if r['kilde_blank'] else 'ikke_sett' if r.get('ikke_sett') else 'uten'
            ut.setdefault(id_, []).append((r, st))
    return ut


def blanke_deler_ikke_sett(D=None):
    """Regel 44 på delene (bygg «<id>~<n>» fra deler[] i godkjente ark): {id: [(retning, lengde, tekst)]} for blanke frie vegger som
    delens felt_kilder.vegger sier ikke er sett. Samme utvalg som blanke_vegger.beregn (fri, ≥ 3 m, ingen vinduer, ikke dekket av
    nabo, ikke blank i kilde)."""
    import blanke_vegger as BV, vegger as VG, json, math
    D = D or datalag.alle()
    omg = VG.Omgivelser(D['bygg'], D['veier'], D['gardsrom'])
    M = {}
    for m in json.load(open(os.path.join(ROT, 'kilder', 'bygg-merknader.json'), encoding='utf8'))['hus']:
        M.setdefault(m['id'], []).extend(m.get('vegg') or [])
    rute = {}
    for b in D['bygg']:
        if not b.get('skjul'):
            for v in b.get('vind') or []:
                rute.setdefault((math.floor(v[0] / BV.RUTE_N), math.floor(v[1] / BV.RUTE_N)), []).append((b['id'], v))
    ut = {}
    for x in D['bygg']:
        if not (x.get('husdel') or x.get('vegger_ikke_sett')) or x.get('skjul'):
            continue
        retn, t = ikke_sett_tekst(x)
        if retn is None:
            continue
        rett = set(x.get('fasade_rett') or [])
        for wi, w in enumerate(VG.vegger(x, omg, slaa_sammen=True)):
            if wi in rett or w['felles'] >= 0.5 or w['L'] < BV.MIN_L or BV.vind_paa(x, w):
                continue
            if BV.dekket_av_nabo(x['id'], w, rute) or BV.blank_i_kilde(x, w, x['p'], M.get(x['id'], [])):
                continue
            a_ = round(BV.az(w['n']))
            if ikke_sett_vegg(a_, retn):
                ut.setdefault(x['id'], []).append((a_, round(w['L'], 1), t))
    return ut
