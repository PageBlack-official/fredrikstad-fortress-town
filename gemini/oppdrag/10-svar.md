Lagt til Regel 1 (gjeninnsetting av manglende dører/porter på veggen, filtrering av overlappende målte vinduer, 2-trinns steintrapp under gjeninnsatt dør ved MAALT_TVING og ny DØR BEHOLDT-linje).
Lagt til Regel 2 (beregning av vindusnorm fra kvartaltegning-hus med fallback til størrelsesfilter og 1,10×1,50 m, justering av vanlig-vinduer med bevart midtpunkt og ny VINDU-NORM-linje).
Oppdatert oppsummeringsutskriften i _anvend_maalinger med de to nye linjene før TRAPPER- og MAALT-linjene.Python# FIL: verktoy/bygg_maalt.py
#!/usr/bin/env python3
"""Bygger ut/lest/index.html i minnet med oppmålte fasadeelementer fra maalt/*.json."""
import copy
import glob
import json
import math
import os
import runpy
import shutil
import sys
import numpy as np

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROT not in sys.path:
    sys.path.insert(0, ROT)
VERKTOY_DIR = os.path.join(ROT, 'verktoy')
if VERKTOY_DIR not in sys.path:
    sys.path.insert(0, VERKTOY_DIR)

import datalag  # noqa: E402
import vegger as VG  # noqa: E402
import vinduer_regler as VR  # noqa: E402

_REAL_ALLE = datalag.alle

STEINGRAA = [150, 146, 140]
MATERIAL_FARGER = {
    'stein': STEINGRAA,
    'betong': [162, 160, 156],
    'tre': [132, 108, 82],
    'metall': [86, 90, 96],
    'ukjent': STEINGRAA,
}


def _maalt_katalog():
    env_sti = os.environ.get('MAALT')
    if env_sti:
        return env_sti
    return os.path.join(os.path.dirname(ROT), 'gemini-test', 'maalt')


def _last_maalinger(maalt_dir):
    if not os.path.isdir(maalt_dir):
        return []
    ut = []
    for sti in sorted(glob.glob(os.path.join(maalt_dir, '*.json'))):
        try:
            ut.append((os.path.basename(sti), json.load(open(sti, encoding='utf8'))))
        except Exception as exc:
            print(f"FEIL {os.path.basename(sti)} kunne ikke leses: {exc}")
    return ut


def _tvungne_hus_ider():
    return set(filter(None, os.environ.get('MAALT_TVING', '').split(',')))


def _er_tvunget_hus(x):
    bid = x.get('id') if isinstance(x, dict) else None
    return bool(bid and bid in _tvungne_hus_ider())


def _er_trygt_hus(x, god_ids, dom_ids):
    if not isinstance(x, dict):
        return False
    bid = x.get('id')
    if bid and bid in _tvungne_hus_ider():
        return isinstance(x.get('p'), list) and len(x['p']) >= 3
    if not bid or bid in god_ids or bid in dom_ids:
        return False
    if x.get('skjul') or x.get('del_av') or '~' in str(bid):
        return False
    if x.get('kirke') or x.get('oppriss'):
        return False
    # hvilke vegger som slipper inn avgjøres av gemini-test/velg.py (maalt-inn/)
    p = x.get('p')
    if not isinstance(p, list) or len(p) < 3:
        return False
    return True


def _vegg_ramme(x, V, fasade):
    if not isinstance(fasade.get('a'), (list, tuple)) or not isinstance(fasade.get('b'), (list, tuple)):
        return None, None
    if len(fasade['a']) < 2 or len(fasade['b']) < 2:
        return None, None
    try:
        a = np.array(fasade['a'][:2], dtype=float)
        b = np.array(fasade['b'][:2], dtype=float)
    except (TypeError, ValueError):
        return None, None
    if not (np.all(np.isfinite(a)) and np.all(np.isfinite(b))):
        return None, None

    vegg_idx = fasade.get('vegg')
    w_obj = None
    if isinstance(vegg_idx, int) and 0 <= vegg_idx < len(V):
        w_obj = V[vegg_idx]

    L = float(np.linalg.norm(b - a))
    if L < 0.05:
        return None, None
    ex, ey = (b - a) / L
    nx, ny = ey, -ex

    poly = np.array(x['p'], dtype=float)
    cx, cy = float(np.mean(poly[:, 0])), float(np.mean(poly[:, 1]))
    if (cx - a[0]) * nx + (cy - a[1]) * ny > 0:
        nx, ny = -nx, -ny

    hoyre = np.array([-ny, nx], dtype=float)
    sa = float(a[0] * hoyre[0] + a[1] * hoyre[1])
    sb = float(b[0] * hoyre[0] + b[1] * hoyre[1])
    v0 = a if sa < sb else b

    bilde = fasade.get('bilde') or ''
    ramme = {
        'a': a,
        'b': b,
        'v0': v0,
        'L': L,
        'hoyre': hoyre,
        'n': np.array([nx, ny], dtype=float),
        'w_obj': w_obj,
        'vegg_nr': vegg_idx if vegg_idx is not None else bilde,
    }
    return vegg_idx, ramme


def _element_paa_vegg(v, ramme, V, vegg_idx):
    q = np.array(v[:2], dtype=float)
    if isinstance(vegg_idx, int) and V:
        k, _ = VG.naermeste_vegg(V, q, maks=0.85)
        if k == vegg_idx:
            return True
    a, b = ramme['a'], ramme['b']
    ab = b - a
    denom = float(ab @ ab)
    if denom < 1e-9:
        return False
    t = float(np.clip(((q - a) @ ab) / denom, 0.0, 1.0))
    proj = a + ab * t
    return float(np.linalg.norm(q - proj)) <= 0.65


def _er_dor_eller_port_vektor(v):
    if not isinstance(v, (list, tuple)) or len(v) < 10:
        return False
    try:
        typ = float(v[9])
    except (TypeError, ValueError):
        return False
    return abs(typ - 1.0) <= 1e-6 or abs(typ - 2.0) <= 1e-6


def _slå_sammen_vinduer(vind_maal, stats):
    """Slår sammen vinduer i samme etasje når overlappet overstiger halve bredden av det smaleste."""
    if not vind_maal:
        return []
    sortert = sorted(
        vind_maal,
        key=lambda e: (
            e.get('etasje') if e.get('etasje') is not None else 0,
            float(e['u']) - float(e['b']) / 2.0,
        ),
    )
    sammenslaatt = []
    for e in sortert:
        etg = e.get('etasje') if e.get('etasje') is not None else 0
        u0 = float(e['u']) - float(e['b']) / 2.0
        u1 = float(e['u']) + float(e['b']) / 2.0
        z0 = float(e['z_bunn'])
        z1 = z0 + float(e['h'])
        slått = False
        for idx, prev in enumerate(sammenslaatt):
            p_etg = prev.get('etasje') if prev.get('etasje') is not None else 0
            if p_etg != etg:
                continue
            pu0 = float(prev['u']) - float(prev['b']) / 2.0
            pu1 = float(prev['u']) + float(prev['b']) / 2.0
            overlapp = min(u1, pu1) - max(u0, pu0)
            min_bredde = min(float(e['b']), float(prev['b']))
            if overlapp > 0.5 * min_bredde + 1e-9:
                pz0 = float(prev['z_bunn'])
                pz1 = pz0 + float(prev['h'])
                nu0 = min(u0, pu0)
                nu1 = max(u1, pu1)
                nz0 = min(z0, pz0)
                nz1 = max(z1, pz1)
                sammenslaatt[idx] = {
                    **prev,
                    'u': round((nu0 + nu1) / 2.0, 2),
                    'b': round(nu1 - nu0, 2),
                    'z_bunn': round(nz0, 2),
                    'h': round(nz1 - nz0, 2),
                }
                stats['slått_sammen'] += 1
                slått = True
                break
        if not slått:
            sammenslaatt.append({
                **e,
                'u': round(float(e['u']), 2),
                'b': round(float(e['b']), 2),
                'z_bunn': round(z0, 2),
                'h': round(float(e['h']), 2),
            })
    return sammenslaatt


def _vindu_maal_er_midt(raw):
    """Avgjør ut fra feltene i målefila om z angir senter/midt i stedet for underkant."""
    if not isinstance(raw, dict):
        return False
    for noekkel in ('z_er_midt', 'z_midt', 'er_midt'):
        if raw.get(noekkel) is True:
            return True
    z_type = str(raw.get('z_type') or raw.get('z_referanse') or raw.get('z_konvensjon') or '').strip().lower()
    if z_type in ('midt', 'senter', 'center', 'midtpunkt'):
        return True
    return False


def _beregn_vindu_norm(data):
    """Beregner normbredde og normhøyde for vanlige vinduer fra hus med fasade_kilde == 'kvartaltegning'."""
    fall_b, fall_h = 1.10, 1.50
    bredder = []
    hoeyder = []
    kilde_vinduer = []

    for x in data.get('bygg') or []:
        if not isinstance(x, dict):
            continue
        if x.get('fasade_kilde') != 'kvartaltegning':
            continue
        for v in x.get('vind') or []:
            if not isinstance(v, (list, tuple)) or len(v) < 10:
                continue
            try:
                b = float(v[7])
                h = float(v[8])
                typ = float(v[9])
            except (TypeError, ValueError):
                continue
            if not (math.isfinite(b) and math.isfinite(h) and math.isfinite(typ)):
                continue
            if b <= 0.0 or h <= 0.0:
                continue

            # Dør (typ 1) og port (typ 2) er aldri vanlige vinduer.
            if abs(typ - 1.0) <= 1e-6 or abs(typ - 2.0) <= 1e-6:
                continue

            ant = 0
            bue = 0
            if len(v) >= 11:
                try:
                    bue = int(round(float(v[10])))
                except (TypeError, ValueError):
                    bue = 0
            if len(v) >= 12:
                try:
                    ant = int(round(float(v[11])))
                except (TypeError, ValueError):
                    ant = 0

            # Sjekker kjente markører for ark/takvindu, butikkvindu, kjellervindu og bue i datalag / VR.
            er_tak_eller_ark = abs(typ - 3.0) <= 1e-6 or (len(v) >= 13 and str(v[12]).strip().lower() in ('ark', 'takvindu'))
            er_bue = bue != 0
            er_butikk = (
                (abs(typ - 0.0) <= 1e-6 and ant == 2)
                or (b >= 2.2 and h >= 2.2)
                or (len(v) >= 13 and str(v[12]).strip().lower() == 'butikk')
            )
            er_kjeller = (
                (abs(typ - 0.0) <= 1e-6 and ant == 3)
                or h < 0.85
                or (len(v) >= 13 and str(v[12]).strip().lower() == 'kjeller')
            )

            if not (er_tak_eller_ark or er_bue or er_butikk or er_kjeller):
                kilde_vinduer.append((b, h))

            if 0.6 <= b <= 1.6 and 0.9 <= h <= 2.2:
                fall_b_kand = (b, h)
                bredder.append(fall_b_kand[0])
                hoeyder.append(fall_b_kand[1])

    if len(kilde_vinduer) >= 30:
        b_norm = round(float(np.median([q[0] for q in kilde_vinduer])), 2)
        h_norm = round(float(np.median([q[1] for q in kilde_vinduer])), 2)
        return b_norm, h_norm, len(kilde_vinduer)

    if len(bredder) >= 30 and len(hoeyder) >= 30:
        b_norm = round(float(np.median(bredder)), 2)
        h_norm = round(float(np.median(hoeyder)), 2)
        return b_norm, h_norm, len(bredder)

    return fall_b, fall_h, len(kilde_vinduer)


def _tilpass_vindu_til_norm(raw, b, h, z_raw, norm, stats):
    """Justerer bredde/høyde på 'vanlig'-vinduer etter normen og bevarer midtpunktet i (u, z)."""
    b_norm, h_norm, _ = norm
    er_midt = _vindu_maal_er_midt(raw)
    z_senter = z_raw if er_midt else (z_raw + h / 2.0)

    ny_b = b
    ny_h = h

    if b_norm > 0 and b > b_norm * 1.20:
        ny_b = b_norm
        stats['bredder_rettet'] += 1

    if h_norm > 0 and abs(h - h_norm) > h_norm * 0.25:
        ny_h = h_norm
        stats['hoeyder_rettet'] += 1

    ny_z_bunn = z_senter - ny_h / 2.0
    return ny_b, ny_h, ny_z_bunn


def _filtrer_og_normaliser(elementer, takfot, stats, norm=None):
    """Validerer mål, oversetter form/type og slår sammen overlappende vinduer."""
    gyldige = []
    for raw in elementer or []:
        if not isinstance(raw, dict):
            continue
        form = str(raw.get('form') or 'vindu').strip().lower()
        if form == 'trapp':
            continue
        if form in ('ark', 'takvindu'):
            stats['ark_takvindu'] += 1
            continue
        if form not in ('vindu', 'dor', 'port'):
            continue

        typ_str = str(raw.get('type') or 'vanlig').strip().lower()
        try:
            u = float(raw['u'])
            z_raw = float(raw.get('z', 0.0))
            b = float(raw['b'])
            h = float(raw['h'])
        except (KeyError, TypeError, ValueError):
            continue

        if not (math.isfinite(u) and math.isfinite(z_raw) and math.isfinite(b) and math.isfinite(h)):
            continue

        if form == 'vindu' and typ_str == 'vanlig' and norm is not None:
            b, h, z_bunn = _tilpass_vindu_til_norm(raw, b, h, z_raw, norm, stats)
        else:
            z_bunn = z_raw

        if b < 0.3 or h < 0.3:
            stats['smalt_eller_lavt'] += 1
            continue

        maks_b = 6.0 if (form == 'port' or typ_str == 'butikk') else 4.0
        if b > maks_b:
            stats['for_bredt'] += 1
            continue

        z_bunn_norm = max(0.0, z_bunn)
        h_norm = h

        if form in ('dor', 'port'):
            z_bunn_norm = 0.0
            if form == 'port' or typ_str in ('port', 'butikk'):
                elem_typ = 2
            else:
                elem_typ = 1
            bue = 1 if typ_str in ('bue', 'rund') else 0
        else:
            elem_typ = 0
            bue = 1 if typ_str in ('bue', 'rund') else 0
            if takfot is not None:
                tf = float(takfot)
                if (z_bunn_norm + h_norm) > tf + 1e-6:
                    midten = z_bunn_norm + h_norm / 2.0
                    if midten > tf:
                        stats['over_takfot'] += 1
                        continue
                    h_norm = max(0.0, (tf - 0.05) - z_bunn_norm)
                    if h_norm < 0.3:
                        stats['smalt_eller_lavt'] += 1
                        continue

        gyldige.append({
            'form': form,
            'typ_str': typ_str,
            'etasje': raw.get('etasje'),
            'u': u,
            'z_bunn': z_bunn_norm,
            'b': b,
            'h': h_norm,
            'elem_typ': elem_typ,
            'bue': bue,
        })

    vinduer = [e for e in gyldige if e['form'] == 'vindu']
    andre = [e for e in gyldige if e['form'] != 'vindu']
    return andre + _slå_sammen_vinduer(vinduer, stats)


def _bygg_element_vektor(P, ramme, item):
    sentrum = ramme['v0'] + ramme['hoyre'] * item['u']
    z_senter = item['z_bunn'] + item['h'] / 2.0
    vektor = VR.element(
        P,
        sentrum,
        item['b'],
        ramme['n'],
        z_senter,
        item['b'],
        item['h'],
        item['elem_typ'],
    )
    if len(vektor) >= 11 and item['bue']:
        vektor[10] = item['bue']
    return vektor


def _gjeninnsett_doerer_og_filtrer_vinduer(gamle_vegg_elementer, klargjorte, nye_vektorer, ramme):
    """Bevarer gamle dører/porter uten målt dør/port innen 1,5 m og fjerner målte vinduer som overlapper."""
    maalte_doerer = [
        item for item in klargjorte
        if item['form'] in ('dor', 'port')
    ]

    gjeninnsatte_doerer = []
    for v in gamle_vegg_elementer:
        if not _er_dor_eller_port_vektor(v):
            continue
        gammel_u = _punkt_til_vegg_u(float(v[0]), float(v[1]), ramme)
        finnes_maalt = any(abs(float(d['u']) - gammel_u) <= 1.5 for d in maalte_doerer)
        if not finnes_maalt:
            gjeninnsatte_doerer.append(copy.deepcopy(v))

    if not gjeninnsatte_doerer:
        return nye_vektorer, gjeninnsatte_doerer

    filtrerte_vektorer = []
    for vec in nye_vektorer:
        if not isinstance(vec, (list, tuple)) or len(vec) < 9:
            filtrerte_vektorer.append(vec)
            continue
        try:
            v_typ = float(vec[9])
        except (TypeError, ValueError):
            filtrerte_vektorer.append(vec)
            continue

        # Bare målte vinduer (typ 0) sjekkes mot gjeninnsatte dører.
        if abs(v_typ - 0.0) > 1e-6:
            filtrerte_vektorer.append(vec)
            continue

        v_u = _punkt_til_vegg_u(float(vec[0]), float(vec[1]), ramme)
        v_b = float(vec[7])
        v_z_midt = float(vec[2])
        v_h = float(vec[8])
        v_underkant = v_z_midt - v_h / 2.0

        overlappende = False
        for dor_vec in gjeninnsatte_doerer:
            d_u = _punkt_til_vegg_u(float(dor_vec[0]), float(dor_vec[1]), ramme)
            d_b = float(dor_vec[7])
            d_z_midt = float(dor_vec[2])
            d_h = float(dor_vec[8])
            d_overkant = d_z_midt + d_h / 2.0

            avstand_u = abs(v_u - d_u)
            if avstand_u < (d_b / 2.0 + v_b / 2.0 + 0.1) and v_underkant < d_overkant:
                overlappende = True
                break

        if not overlappende:
            filtrerte_vektorer.append(vec)

    return filtrerte_vektorer + gjeninnsatte_doerer, gjeninnsatte_doerer


def _trinn_antall(raw_trinn, z):
    if raw_trinn is not None and not isinstance(raw_trinn, bool):
        try:
            n = int(raw_trinn)
            if n >= 1:
                return n
        except (TypeError, ValueError):
            pass
    return max(1, int(round(z / 0.17)))


def _trapp_dybde(trinn):
    return round(0.3 * max(1, int(trinn)), 2)


def _trapp_farge(raw):
    mat_str = str(raw.get('materiale') or raw.get('type') or 'ukjent').strip().lower()
    if mat_str in ('stein', 'ukjent', ''):
        return list(STEINGRAA)
    return list(MATERIAL_FARGER.get(mat_str, STEINGRAA))


def _punkt_til_vegg_u(px, py, ramme):
    h = ramme['hoyre']
    v0 = ramme['v0']
    return float((px - v0[0]) * h[0] + (py - v0[1]) * h[1])


def _har_eksisterende_trapp_naer(x, px, py, grense=1.0):
    for t in x.get('trapper') or []:
        if not isinstance(t, dict):
            continue
        tx, ty = t.get('x'), t.get('y')
        if tx is None or ty is None:
            continue
        try:
            if math.hypot(float(px) - float(tx), float(py) - float(ty)) <= grense:
                return True
        except (TypeError, ValueError):
            continue
    return False


def _har_trapp_sideveis_paa_vegg(trapper_liste, ramme, dor_u, maks_u_avstand=0.8):
    for t in trapper_liste or []:
        if not isinstance(t, dict):
            continue
        tx, ty = t.get('x'), t.get('y')
        if tx is None or ty is None:
            continue
        try:
            tu = _punkt_til_vegg_u(float(tx), float(ty), ramme)
        except (TypeError, ValueError):
            continue
        if abs(tu - dor_u) <= maks_u_avstand:
            return True
    return False


def _bygg_trapp_objekt(ramme, u, b, z, trinn, farge):
    sentrum = ramme['v0'] + ramme['hoyre'] * u
    nx, ny = float(ramme['n'][0]), float(ramme['n'][1])
    return {
        'x': round(float(sentrum[0]), 2),
        'y': round(float(sentrum[1]), 2),
        'n': [round(nx, 4), round(ny, 4)],
        'b': round(float(b), 2),
        'h': round(float(z), 2),
        'dyp': _trapp_dybde(trinn),
        'trinn': int(trinn),
        'farge': list(farge),
        'skygge': None,
        'stein': farge == STEINGRAA,
        'rekkverk': None,
    }


def _tilpass_dor_og_u(ramme, u, b, elementer, gjeldende_vind):
    """Flytter trappa sideveis til midt under en målt dør innenfor 1 m, og løfter døra til terskel z."""
    kandidater = []
    for raw in elementer or []:
        if not isinstance(raw, dict):
            continue
        if str(raw.get('form') or '').strip().lower() != 'dor':
            continue
        try:
            du = float(raw['u'])
            dh = float(raw['h'])
            db = float(raw['b'])
        except (KeyError, TypeError, ValueError):
            continue
        if not (math.isfinite(du) and math.isfinite(dh) and math.isfinite(db)):
            continue
        if abs(du - u) <= 1.0:
            kandidater.append((abs(du - u), du, db, dh))
    if not kandidater:
        return u, False
    _, dor_u, dor_b, dor_h = min(kandidater, key=lambda item: item[0])
    ny_u = dor_u
    return ny_u, True


def _loeft_dor_til_terskel(gjeldende_vind, ramme, ny_u, dor_b, dor_h, z):
    if not gjeldende_vind:
        return
    h = ramme['hoyre']
    v0 = ramme['v0']
    dor_xy = v0 + h * ny_u
    for v in gjeldende_vind:
        if not isinstance(v, (list, tuple)) or len(v) < 9:
            continue
        try:
            typ = float(v[9])
            vx, vy = float(v[0]), float(v[1])
            vh = float(v[8])
        except (TypeError, ValueError):
            continue
        if abs(typ - 1.0) > 1e-6:
            continue
        if math.hypot(vx - float(dor_xy[0]), vy - float(dor_xy[1])) <= max(0.8, dor_b):
            if abs(vh - dor_h) <= 0.4:
                v[2] = round(float(z) + vh / 2.0, 2)


def _anvend_maalinger(data):
    maalt_dir = _maalt_katalog()
    maale_filer = _last_maalinger(maalt_dir)

    god_ids = set(datalag.husark_ark().keys())
    dom_ids = set(datalag.dom_hus().keys())

    bygg_liste = data.get('bygg') or []
    bygg_oppslag = {x.get('id'): x for x in bygg_liste if isinstance(x, dict) and x.get('id')}
    omg = VG.Omgivelser(bygg_liste, data.get('veier') or [], data.get('gardsrom') or [])

    norm = _beregn_vindu_norm(data)

    totalt_hus = 0
    totalt_vegger = 0
    totalt_elementer = 0
    trapper_lagt_inn = 0
    trapper_hoppet_over = 0
    doer_beholdt = 0
    vegger_med_beholdt_doer = set()
    trapper_under_beholdt_doer = 0
    stats = {
        'ark_takvindu': 0,
        'smalt_eller_lavt': 0,
        'for_bredt': 0,
        'over_takfot': 0,
        'slått_sammen': 0,
        'fasader_uten_ramme': 0,
        'hus_ikke_rores': 0,
        'bredder_rettet': 0,
        'hoeyder_rettet': 0,
    }

    for filnavn, mdata in maale_filer:
        bid = mdata.get('id') if isinstance(mdata, dict) else None
        if not bid:
            bid = filnavn[:-5] if filnavn.endswith('.json') else filnavn
        try:
            x = bygg_oppslag.get(bid)
            if x is None or not _er_trygt_hus(x, god_ids, dom_ids):
                stats['hus_ikke_rores'] += 1
                continue

            fasader = mdata.get('fasader') if isinstance(mdata, dict) else None
            if not isinstance(fasader, list) or not fasader:
                continue

            er_tvunget = _er_tvunget_hus(x)
            V = VG.vegger(x, omg, slaa_sammen=False)
            P = np.array(x['p'], dtype=float)
            takfot = x.get('h')
            gjeldende_vind = list(x.get('vind') or [])
            gjeldende_trapper = list(x.get('trapper') or [])

            hus_endret = False
            for fasade in fasader:
                if not isinstance(fasade, dict):
                    continue
                vegg_idx, ramme = _vegg_ramme(x, V, fasade)
                if ramme is None:
                    stats['fasader_uten_ramme'] += 1
                    continue

                raw_elementer = fasade.get('elementer') or []
                klargjorte = _filtrer_og_normaliser(raw_elementer, takfot, stats, norm=norm)
                nye_vektorer = [_bygg_element_vektor(P, ramme, item) for item in klargjorte]

                if nye_vektorer:
                    beholdt = []
                    gamle_paa_vegg = []
                    tatt_bort = 0
                    for v in gjeldende_vind:
                        if _element_paa_vegg(v, ramme, V, vegg_idx):
                            tatt_bort += 1
                            gamle_paa_vegg.append(v)
                        else:
                            beholdt.append(v)

                    endelige_vegg_vektorer, gjeninnsatte_doerer = _gjeninnsett_doerer_og_filtrer_vinduer(
                        gamle_paa_vegg,
                        klargjorte,
                        nye_vektorer,
                        ramme,
                    )

                    gjeldende_vind = beholdt + endelige_vegg_vektorer
                    satt_inn = len(endelige_vegg_vektorer)
                    hus_endret = True
                    totalt_vegger += 1
                    totalt_elementer += satt_inn

                    if gjeninnsatte_doerer:
                        doer_beholdt += len(gjeninnsatte_doerer)
                        vegger_med_beholdt_doer.add((bid, repr(ramme['vegg_nr'])))

                        if er_tvunget:
                            for dor_vec in gjeninnsatte_doerer:
                                dor_u = _punkt_til_vegg_u(float(dor_vec[0]), float(dor_vec[1]), ramme)
                                dor_b = float(dor_vec[7])
                                dor_h = float(dor_vec[8])
                                if not _har_trapp_sideveis_paa_vegg(gjeldende_trapper, ramme, dor_u, maks_u_avstand=0.8):
                                    trapp_z = 0.34
                                    trapp_b = round(dor_b + 0.4, 2)
                                    trapp_obj = _bygg_trapp_objekt(
                                        ramme,
                                        dor_u,
                                        trapp_b,
                                        trapp_z,
                                        2,
                                        list(STEINGRAA),
                                    )
                                    gjeldende_trapper.append(trapp_obj)
                                    trapper_under_beholdt_doer += 1
                                    _loeft_dor_til_terskel(
                                        gjeldende_vind,
                                        ramme,
                                        dor_u,
                                        dor_b,
                                        dor_h,
                                        trapp_z,
                                    )

                    print(f"{bid}, {ramme['vegg_nr']}, {tatt_bort}, {satt_inn}")

                for raw in raw_elementer:
                    if not isinstance(raw, dict):
                        continue
                    if str(raw.get('form') or '').strip().lower() != 'trapp':
                        continue
                    try:
                        u = float(raw['u'])
                        b = float(raw['b'])
                        z = float(raw['z'])
                    except (KeyError, TypeError, ValueError):
                        trapper_hoppet_over += 1
                        continue
                    if not (math.isfinite(u) and math.isfinite(b) and math.isfinite(z)):
                        trapper_hoppet_over += 1
                        continue
                    if b < 0.4 or b > 6.0 or z > 2.5 or z < 0.1:
                        trapper_hoppet_over += 1
                        continue

                    ny_u, fant_dor = _tilpass_dor_og_u(ramme, u, b, raw_elementer, gjeldende_vind)
                    sentrum = ramme['v0'] + ramme['hoyre'] * ny_u
                    if _har_eksisterende_trapp_naer(x, float(sentrum[0]), float(sentrum[1]), grense=1.0):
                        trapper_hoppet_over += 1
                        continue

                    trinn = _trinn_antall(raw.get('trinn'), z)
                    farge = _trapp_farge(raw)
                    trapp_obj = _bygg_trapp_objekt(ramme, ny_u, b, z, trinn, farge)
                    gjeldende_trapper.append(trapp_obj)
                    trapper_lagt_inn += 1
                    hus_endret = True

                    if fant_dor:
                        for d_raw in raw_elementer:
                            if isinstance(d_raw, dict) and str(d_raw.get('form') or '').strip().lower() == 'dor':
                                try:
                                    du = float(d_raw['u'])
                                    if abs(du - u) <= 1.0:
                                        _loeft_dor_til_terskel(
                                            gjeldende_vind,
                                            ramme,
                                            ny_u,
                                            float(d_raw['b']),
                                            float(d_raw['h']),
                                            z,
                                        )
                                        break
                                except (KeyError, TypeError, ValueError):
                                    continue

            if hus_endret:
                if gjeldende_vind:
                    x['vind'] = gjeldende_vind
                if gjeldende_trapper:
                    x['trapper'] = gjeldende_trapper
                totalt_hus += 1
        except Exception as exc:
            print(f"FEIL {bid} {exc}")

    print(
        f"HOPPET: ark/takvindu {stats['ark_takvindu']}, "
        f"for smalt eller lavt {stats['smalt_eller_lavt']}, "
        f"for bredt {stats['for_bredt']}, "
        f"over takfot {stats['over_takfot']}, "
        f"slått sammen {stats['slått_sammen']}, "
        f"fasader uten ramme {stats['fasader_uten_ramme']}, "
        f"hus som ikke kan røres {stats['hus_ikke_rores']}"
    )
    print(
        f"DØR BEHOLDT: {doer_beholdt} dører på {len(vegger_med_beholdt_doer)} vegger, "
        f"{trapper_under_beholdt_doer} trapper lagt under."
    )
    print(
        f"VINDU-NORM: b={norm[0]:.2f} h={norm[1]:.2f} ({norm[2]} vinduer fra kvartaltegning), "
        f"{stats['bredder_rettet']} bredder rettet, {stats['hoeyder_rettet']} høyder rettet."
    )
    print(f"TRAPPER: {trapper_lagt_inn} lagt inn, {trapper_hoppet_over} hoppet over")
    print(f"MAALT: {totalt_hus} hus, {totalt_vegger} vegger, {totalt_elementer} elementer")
    return data


_FERDIG_DATA = None


def alle_maalt(raa=False):
    global _FERDIG_DATA
    if raa:
        return _REAL_ALLE(raa=True)
    if _FERDIG_DATA is None:
        _FERDIG_DATA = copy.deepcopy(_REAL_ALLE(raa=False))
    return _FERDIG_DATA


def main():
    global _FERDIG_DATA
    raw_data = _REAL_ALLE(raa=False)
    _FERDIG_DATA = _anvend_maalinger(copy.deepcopy(raw_data))

    datalag.alle = alle_maalt
    sys.argv = [os.path.join(ROT, 'bygg.py'), 'enkel']
    runpy.run_path(os.path.join(ROT, 'bygg.py'), run_name='__main__')

    ut_dir = os.path.join(ROT, 'ut', 'lest')
    os.makedirs(ut_dir, exist_ok=True)
    shutil.copy2(os.path.join(ROT, 'ut', 'enkel', 'index.html'), os.path.join(ut_dir, 'index.html'))


if __name__ == '__main__':
    main()
# SLUTT FIL
