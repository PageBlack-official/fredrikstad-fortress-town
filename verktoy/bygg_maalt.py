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


def _vegglogg_sti():
    return os.path.join(os.path.dirname(ROT), 'gemini-test', 'maalt-vegger.log')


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


def _er_laast_hus(x, god_ids, dom_ids):
    if not isinstance(x, dict):
        return False
    bid = x.get('id')
    if not bid:
        return False
    if bid in god_ids or bid in dom_ids:
        return True
    if x.get('skjul') or x.get('del_av') or '~' in str(bid):
        return True
    if x.get('kirke') or x.get('oppriss'):
        return True
    return False


def _er_trygt_hus(x, god_ids, dom_ids):
    if not isinstance(x, dict):
        return False
    bid = x.get('id')
    if bid and bid in _tvungne_hus_ider():
        return isinstance(x.get('p'), list) and len(x['p']) >= 3
    if _er_laast_hus(x, god_ids, dom_ids):
        return False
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


def _vektor_vektor_type(v):
    if not isinstance(v, (list, tuple)) or len(v) < 10:
        return None
    try:
        return float(v[9])
    except (TypeError, ValueError):
        return None


def _er_dor_eller_port_vektor(v):
    typ = _vektor_vektor_type(v)
    if typ is None:
        return False
    return abs(typ - 1.0) <= 1e-6 or abs(typ - 2.0) <= 1e-6


def _er_ark_eller_tak_element_vektor(v, ramme, V, vegg_idx, takfot, x):
    """Avgjør om et gammelt element på/over veggen tilhører ark/takflate over takfot og ikke selve veggflaten under takfoten."""
    if not isinstance(v, (list, tuple)) or len(v) < 9:
        return False
    try:
        vx, vy = float(v[0]), float(v[1])
        vz_midt = float(v[2])
        vh = float(v[8])
    except (TypeError, ValueError):
        return False

    typ = _vektor_vektor_type(v)
    if typ is not None and abs(typ - 3.0) <= 1e-6:
        return True

    over_takfot = False
    if takfot is not None:
        try:
            tf = float(takfot)
            if vz_midt > tf + 1e-6:
                over_takfot = True
        except (TypeError, ValueError):
            pass

    for ark_item in x.get('arker') or []:
        if isinstance(ark_item, (list, tuple)) and len(ark_item) >= 2:
            try:
                if over_takfot and math.hypot(vx - float(ark_item[0]), vy - float(ark_item[1])) < 1.8:
                    return True
            except (TypeError, ValueError):
                pass

    for fr in x.get('frontispiser') or []:
        if isinstance(fr, dict):
            fa, fb = fr.get('a'), fr.get('b')
            if isinstance(fa, (list, tuple)) and isinstance(fb, (list, tuple)) and len(fa) >= 2 and len(fb) >= 2:
                try:
                    mx, my = (float(fa[0]) + float(fb[0])) / 2.0, (float(fa[1]) + float(fb[1])) / 2.0
                    if over_takfot and math.hypot(vx - mx, vy - my) < max(1.8, float(fr.get('b') or 0.0) * 0.75 + 0.6):
                        return True
                except (TypeError, ValueError):
                    pass

    # Vinduer i arker kan ligge noe utenfor polygonet (f.eks. i ark-kvist over vegg) med z over takfot.
    if over_takfot and _element_paa_vegg(v, ramme, V, vegg_idx):
        return True

    return False


def _er_vanlig_kartvindu_paa_vegg(v, ramme, V, vegg_idx, takfot, x):
    if not _element_paa_vegg(v, ramme, V, vegg_idx):
        return False
    typ = _vektor_vektor_type(v)
    if typ is None:
        return False
    if abs(typ - 1.0) <= 1e-6 or abs(typ - 2.0) <= 1e-6 or abs(typ - 3.0) <= 1e-6:
        return False
    if _er_ark_eller_tak_element_vektor(v, ramme, V, vegg_idx, takfot, x):
        return False
    return True


def _tell_maalte_vinduer_paa_fasade(raw_elementer, takfot, norm):
    """Teller målte vinduer på fasaden (form 'vindu', alle typer) etter at de som hoppes over er tatt bort."""
    temp_stats = {
        'ark_takvindu': 0,
        'smalt_eller_lavt': 0,
        'for_bredt': 0,
        'over_takfot': 0,
        'slått_sammen': 0,
        'bredder_rettet': 0,
        'hoeyder_rettet': 0,
    }
    klargjorte = _filtrer_og_normaliser(raw_elementer, takfot, temp_stats, norm=norm)
    return sum(1 for item in klargjorte if item.get('form') == 'vindu')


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


def _er_tall(val):
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        return False
    return math.isfinite(float(val))


def _er_godkjent_husark(h):
    if not isinstance(h, dict) or not isinstance(h.get('fasader'), list):
        return False
    g = h.get('godkjent')
    if g is True:
        return True
    if isinstance(g, dict) and bool(g.get('ja')):
        return True
    return False


def _beregn_vindu_norm(data=None):
    """Beregner normbredde og normhøyde for vanlige vinduer fra godkjente husark."""
    fall_b, fall_h = 1.20, 1.60
    bredder = []
    hoeyder = []

    ark_kilde = {}
    if hasattr(datalag, 'husark_ark'):
        try:
            ark_kilde = datalag.husark_ark() or {}
        except Exception:
            ark_kilde = {}
    if not ark_kilde and isinstance(data, dict) and isinstance(data.get('bygg'), list):
        for b_item in data['bygg']:
            if isinstance(b_item, dict) and isinstance(b_item.get('husark'), dict):
                ark_kilde[b_item.get('id', '')] = b_item

    for h in ark_kilde.values():
        if not _er_godkjent_husark(h):
            continue
        for fa in h.get('fasader') or []:
            if not isinstance(fa, dict):
                continue
            for e in fa.get('elementer') or []:
                if not isinstance(e, dict):
                    continue
                if str(e.get('form') or '').strip().lower() != 'vindu':
                    continue
                typ_raw = e.get('type')
                typ_str = str(typ_raw).strip().lower() if typ_raw is not None else 'vanlig'
                if any(k in typ_str for k in ('kjeller', 'butikk', 'ark', 'tak', 'luke', 'port', 'dor', 'dør')):
                    continue
                b_raw, h_raw = e.get('b'), e.get('h')
                if not (_er_tall(b_raw) and _er_tall(h_raw)):
                    continue
                b, hh = float(b_raw), float(h_raw)
                if b <= 0.0 or hh <= 0.0:
                    continue
                bredder.append(b)
                hoeyder.append(hh)

    antall = len(bredder)
    if antall < 30:
        return fall_b, fall_h, antall

    b_norm = round(float(np.median(bredder)), 2)
    h_norm = round(float(np.median(hoeyder)), 2)
    return b_norm, h_norm, antall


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

    if h_norm > 0 and h > h_norm * 1.25:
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

        er_vanlig_vindu = form == 'vindu' and typ_str in ('', 'vanlig', 'none', 'null')
        if er_vanlig_vindu and norm is not None:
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


def _punkt_til_vegg_u(px, py, ramme):
    h = ramme['hoyre']
    v0 = ramme['v0']
    return float((px - v0[0]) * h[0] + (py - v0[1]) * h[1])


def _arver_utseende(ny_vektor, gammel_vektor):
    """Kopierer utseendefelt (indeks 10+, inkl. farge på indeks 12+) fra gammel_vektor til ny_vektor."""
    if not (isinstance(ny_vektor, list) and isinstance(gammel_vektor, (list, tuple))):
        return ny_vektor
    if len(gammel_vektor) <= 10:
        return ny_vektor
    while len(ny_vektor) < len(gammel_vektor):
        ny_vektor.append(None)
    for idx in range(10, len(gammel_vektor)):
        val = copy.deepcopy(gammel_vektor[idx])
        if idx == 10 and val in (None, 0, 0.0):
            continue
        ny_vektor[idx] = val
    return ny_vektor


def _koble_arvet_utseende_til_maalte_aapninger(gamle_vegg_elementer, nye_vektorer, ramme):
    """Lar målte dører og porter arve utseende fra nærmeste gamle dør/port på samme vegg innen 2,0 m. Returnerer antall arvede."""
    gamle_dorer = []
    gamle_porter = []
    for v in gamle_vegg_elementer:
        if not _er_dor_eller_port_vektor(v):
            continue
        typ = float(v[9])
        u = _punkt_til_vegg_u(float(v[0]), float(v[1]), ramme)
        if abs(typ - 1.0) <= 1e-6:
            gamle_dorer.append((u, v))
        elif abs(typ - 2.0) <= 1e-6:
            gamle_porter.append((u, v))

    arvet_antall = 0
    for vec in nye_vektorer:
        if not isinstance(vec, list) or len(vec) < 10:
            continue
        typ = _vektor_vektor_type(vec)
        if typ is None:
            continue
        er_ny_dor = abs(typ - 1.0) <= 1e-6
        er_ny_port = abs(typ - 2.0) <= 1e-6
        if not (er_ny_dor or er_ny_port):
            continue

        kandidater = gamle_dorer if er_ny_dor else gamle_porter
        if not kandidater:
            continue
        ny_u = _punkt_til_vegg_u(float(vec[0]), float(vec[1]), ramme)
        gammel_u, gammel_v = min(kandidater, key=lambda pair: abs(pair[0] - ny_u))
        avstand = abs(gammel_u - ny_u)
        if avstand <= 2.0 and len(gammel_v) > 10:
            _arver_utseende(vec, gammel_v)
            if er_ny_dor:
                arvet_antall += 1
    return arvet_antall


def _gjeninnsett_doerer_og_filtrer_vinduer(gamle_vegg_elementer, klargjorte, nye_vektorer, ramme):
    """Bevarer gamle dører uten målt dør på veggen og gamle porter uten målt port på veggen, og fjerner overlappende målte vinduer."""
    arvet_dorer = _koble_arvet_utseende_til_maalte_aapninger(gamle_vegg_elementer, nye_vektorer, ramme)

    har_maalt_dor = any(item['form'] == 'dor' for item in klargjorte)
    har_maalt_port = any(item['form'] == 'port' for item in klargjorte)

    gjeninnsatte_doerer = []
    for v in gamle_vegg_elementer:
        if not _er_dor_eller_port_vektor(v):
            continue
        typ = float(v[9])
        er_dor = abs(typ - 1.0) <= 1e-6
        er_port = abs(typ - 2.0) <= 1e-6
        if er_dor and not har_maalt_dor:
            gjeninnsatte_doerer.append(copy.deepcopy(v))
        elif er_port and not har_maalt_port:
            gjeninnsatte_doerer.append(copy.deepcopy(v))

    if not gjeninnsatte_doerer:
        return nye_vektorer, gjeninnsatte_doerer, arvet_dorer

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

    return filtrerte_vektorer + gjeninnsatte_doerer, gjeninnsatte_doerer, arvet_dorer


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


def _legg_til_trapper_for_vegg(raw_elementer, ramme, x, gjeldende_vind, gjeldende_trapper):
    """Legger inn målte trapper på en vegg og returnerer antall lagt inn, antall hoppet over og om noe ble endret."""
    lagt_inn = 0
    hoppet_over = 0
    endret = False

    for raw in raw_elementer or []:
        if not isinstance(raw, dict):
            continue
        if str(raw.get('form') or '').strip().lower() != 'trapp':
            continue
        try:
            u = float(raw['u'])
            b = float(raw['b'])
            z = float(raw['z'])
        except (KeyError, TypeError, ValueError):
            hoppet_over += 1
            continue
        if not (math.isfinite(u) and math.isfinite(b) and math.isfinite(z)):
            hoppet_over += 1
            continue
        if b < 0.4 or b > 6.0 or z > 2.5 or z < 0.1:
            hoppet_over += 1
            continue

        ny_u, fant_dor = _tilpass_dor_og_u(ramme, u, b, raw_elementer, gjeldende_vind)
        sentrum = ramme['v0'] + ramme['hoyre'] * ny_u
        if _har_eksisterende_trapp_naer(x, float(sentrum[0]), float(sentrum[1]), grense=1.0):
            hoppet_over += 1
            continue

        trinn = _trinn_antall(raw.get('trinn'), z)
        farge = _trapp_farge(raw)
        trapp_obj = _bygg_trapp_objekt(ramme, ny_u, b, z, trinn, farge)
        gjeldende_trapper.append(trapp_obj)
        lagt_inn += 1
        endret = True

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

    return lagt_inn, hoppet_over, endret


def _sikre_trapper_under_alle_doerer_paa_behandlet_vegg(
    bid, ramme, V, vegg_idx, gjeldende_vind, gjeldende_trapper, sjekk_doerer=None
):
    """Sikrer at hver dør (typ 1, ikke port) på behandlet vegg i tvunget hus har trapp innen 0,8 m sideveis."""
    if sjekk_doerer is None:
        doerer_paa_vegg = [
            v for v in gjeldende_vind
            if _element_paa_vegg(v, ramme, V, vegg_idx)
            and _vektor_vektor_type(v) is not None
            and abs(float(_vektor_vektor_type(v)) - 1.0) <= 1e-6
        ]
    else:
        doerer_paa_vegg = list(sjekk_doerer)

    lagt_under = 0
    endret = False
    for dor_vec in doerer_paa_vegg:
        dor_u = _punkt_til_vegg_u(float(dor_vec[0]), float(dor_vec[1]), ramme)
        dor_b = float(dor_vec[7]) if len(dor_vec) > 7 else 1.0
        dor_h = float(dor_vec[8]) if len(dor_vec) > 8 else 2.1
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
            lagt_under += 1
            endret = True
            _loeft_dor_til_terskel(
                gjeldende_vind,
                ramme,
                dor_u,
                dor_b,
                dor_h,
                trapp_z,
            )

    med_trapp = 0
    mangler = []
    for dor_vec in doerer_paa_vegg:
        dor_u = _punkt_til_vegg_u(float(dor_vec[0]), float(dor_vec[1]), ramme)
        if _har_trapp_sideveis_paa_vegg(gjeldende_trapper, ramme, dor_u, maks_u_avstand=0.8):
            med_trapp += 1
        else:
            mangler.append((bid, ramme['vegg_nr'], round(dor_u, 2)))

    return len(doerer_paa_vegg), med_trapp, lagt_under, endret, mangler


def _tell_kart_før_på_vegg(gamle_vind, ramme, V, vegg_idx):
    v_cnt = d_cnt = p_cnt = 0
    for v in gamle_vind:
        if not _element_paa_vegg(v, ramme, V, vegg_idx):
            continue
        typ = _vektor_vektor_type(v)
        if typ is None:
            continue
        if abs(typ - 1.0) <= 1e-6:
            d_cnt += 1
        elif abs(typ - 2.0) <= 1e-6:
            p_cnt += 1
        elif abs(typ - 0.0) <= 1e-6:
            v_cnt += 1
    return f"{v_cnt}/{d_cnt}/{p_cnt}"


def _tell_maalt_på_fasade(raw_elementer):
    v_cnt = d_cnt = p_cnt = 0
    for raw in raw_elementer or []:
        if not isinstance(raw, dict):
            continue
        form = str(raw.get('form') or '').strip().lower()
        typ_str = str(raw.get('type') or '').strip().lower()
        if form == 'port' or (form == 'dor' and typ_str in ('port', 'butikk')):
            p_cnt += 1
        elif form == 'dor':
            d_cnt += 1
        elif form == 'vindu':
            v_cnt += 1
    return f"{v_cnt}/{d_cnt}/{p_cnt}"


def _anvend_maalinger(data):
    maalt_dir = _maalt_katalog()
    maale_filer = _last_maalinger(maalt_dir)

    god_ids = set(datalag.husark_ark().keys())
    dom_ids = set(datalag.dom_hus().keys())

    bygg_liste = data.get('bygg') or []
    bygg_oppslag = {x.get('id'): x for x in bygg_liste if isinstance(x, dict) and x.get('id')}
    for x in bygg_liste:                  # regelens trapper (datalag.legg_paa_logikk) viker for de målte og legges på igjen til slutt
        if any(t.get('regel') for t in x.get('trapper') or []):
            x['trapper'] = [t for t in x['trapper'] if not t.get('regel')]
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

    vegger_beholdt_antall = 0
    hus_med_beholdt_vegg = set()

    tvungne_hus_behandlet = set()
    tvungne_doerer_paa_behandlet_vegg = 0
    tvungne_doerer_med_trapp = 0
    tvungne_mangler = []

    vegglogg_linjer = []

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
            fasader = mdata.get('fasader') if isinstance(mdata, dict) else None
            er_tvunget = _er_tvunget_hus(x) if x is not None else (bid in _tvungne_hus_ider())
            er_laast = _er_laast_hus(x, god_ids, dom_ids) if x is not None else False
            fasade_kilde = x.get('fasade_kilde') if isinstance(x, dict) else 'ukjent'

            if x is None or not _er_trygt_hus(x, god_ids, dom_ids):
                stats['hus_ikke_rores'] += 1
                if isinstance(fasader, list):
                    for fasade in fasader:
                        if not isinstance(fasade, dict):
                            continue
                        vegg_nr = fasade.get('vegg') if fasade.get('vegg') is not None else (fasade.get('bilde') or '')
                        L_val = fasade.get('L') if fasade.get('L') is not None else ''
                        kart_str = _tell_kart_før_på_vegg(x.get('vind') or [] if isinstance(x, dict) else [], {}, [], None) if False else '0/0/0'
                        maalt_str = _tell_maalt_på_fasade(fasade.get('elementer') or [])
                        grunn = 'mangler bygg' if x is None else ('låst/ikke trygt hus' if er_laast else 'ugyldig polygon')
                        vegglogg_linjer.append(
                            f"{bid} | {vegg_nr} | {L_val} | {fasade_kilde} | "
                            f"{'ja' if er_laast else 'nei'} | {'ja' if er_tvunget else 'nei'} | "
                            f"{kart_str} | {maalt_str} | HOPPET ({grunn}) | 0 | 0 | 0"
                        )
                continue

            if not isinstance(fasader, list) or not fasader:
                continue

            er_laast_i_tvungen = er_tvunget and er_laast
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
                    vegg_nr = fasade.get('vegg') if fasade.get('vegg') is not None else (fasade.get('bilde') or '')
                    L_val = fasade.get('L') if fasade.get('L') is not None else ''
                    maalt_str = _tell_maalt_på_fasade(fasade.get('elementer') or [])
                    vegglogg_linjer.append(
                        f"{bid} | {vegg_nr} | {L_val} | {fasade_kilde} | "
                        f"{'ja' if er_laast else 'nei'} | {'ja' if er_tvunget else 'nei'} | "
                        f"0/0/0 | {maalt_str} | HOPPET (mangler veggramme) | 0 | 0 | 0"
                    )
                    continue

                raw_elementer = fasade.get('elementer') or []
                kart_før_str = _tell_kart_før_på_vegg(gjeldende_vind, ramme, V, vegg_idx)
                maalt_str = _tell_maalt_på_fasade(raw_elementer)
                klargjorte = _filtrer_og_normaliser(raw_elementer, takfot, stats, norm=norm)
                nye_vektorer = [_bygg_element_vektor(P, ramme, item) for item in klargjorte]

                if nye_vektorer:
                    kart_vinduer_paa_vegg = [
                        v for v in gjeldende_vind
                        if _er_vanlig_kartvindu_paa_vegg(v, ramme, V, vegg_idx, takfot, x)
                    ]
                    antall_kart_vind = len(kart_vinduer_paa_vegg)
                    antall_maalt_vind = _tell_maalte_vinduer_paa_fasade(raw_elementer, takfot, norm)

                    behold_vegg = er_tvunget and (er_laast or x.get('fasade_kilde') not in (None, '', 'antatt')) and (antall_maalt_vind < antall_kart_vind - 1)

                    if behold_vegg:
                        vegger_beholdt_antall += 1
                        hus_med_beholdt_vegg.add(bid)

                        t_inn, t_over, t_endret = _legg_til_trapper_for_vegg(
                            raw_elementer,
                            ramme,
                            x,
                            gjeldende_vind,
                            gjeldende_trapper,
                        )
                        trapper_lagt_inn += t_inn
                        trapper_hoppet_over += t_over
                        if t_endret:
                            hus_endret = True

                        doerer_paa_vegg = [
                            v for v in gjeldende_vind
                            if _element_paa_vegg(v, ramme, V, vegg_idx)
                            and _vektor_vektor_type(v) is not None
                            and abs(float(_vektor_vektor_type(v)) - 1.0) <= 1e-6
                        ]

                        lagt_under_vegg = 0
                        if er_tvunget:
                            tvungne_hus_behandlet.add(bid)
                            n_d, n_med, n_lagt, d_endret, mangler = _sikre_trapper_under_alle_doerer_paa_behandlet_vegg(
                                bid, ramme, V, vegg_idx, gjeldende_vind, gjeldende_trapper, sjekk_doerer=doerer_paa_vegg
                            )
                            tvungne_doerer_paa_behandlet_vegg += n_d
                            tvungne_doerer_med_trapp += n_med
                            trapper_under_beholdt_doer += n_lagt
                            lagt_under_vegg = n_lagt
                            tvungne_mangler.extend(mangler)
                            if d_endret:
                                hus_endret = True

                        vegglogg_linjer.append(
                            f"{bid} | {ramme['vegg_nr']} | {round(ramme['L'], 2)} | {fasade_kilde} | "
                            f"{'ja' if er_laast else 'nei'} | {'ja' if er_tvunget else 'nei'} | "
                            f"{kart_før_str} | {maalt_str} | BEHOLDT (målt {antall_maalt_vind} < kart {antall_kart_vind}-1) | "
                            f"0 | 0 | {t_inn + lagt_under_vegg}"
                        )
                        continue

                    beholdt = []
                    gamle_paa_vegg = []
                    ark_tak_beholdt = []
                    tatt_bort = 0
                    for v in gjeldende_vind:
                        if _er_ark_eller_tak_element_vektor(v, ramme, V, vegg_idx, takfot, x):
                            ark_tak_beholdt.append(v)
                            beholdt.append(v)
                        elif _element_paa_vegg(v, ramme, V, vegg_idx):
                            tatt_bort += 1
                            gamle_paa_vegg.append(v)
                        else:
                            beholdt.append(v)

                    endelige_vegg_vektorer, gjeninnsatte_doerer, arvet_dorer = _gjeninnsett_doerer_og_filtrer_vinduer(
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

                    lagt_under_vegg = 0
                    if er_tvunget:
                        tvungne_hus_behandlet.add(bid)
                        alle_doerer_etter = [
                            vec for vec in endelige_vegg_vektorer
                            if _vektor_vektor_type(vec) is not None and abs(float(_vektor_vektor_type(vec)) - 1.0) <= 1e-6
                        ]
                        n_d, n_med, n_lagt, d_endret, mangler = _sikre_trapper_under_alle_doerer_paa_behandlet_vegg(
                            bid, ramme, V, vegg_idx, gjeldende_vind, gjeldende_trapper, sjekk_doerer=alle_doerer_etter
                        )
                        tvungne_doerer_paa_behandlet_vegg += n_d
                        tvungne_doerer_med_trapp += n_med
                        trapper_under_beholdt_doer += n_lagt
                        lagt_under_vegg = n_lagt
                        tvungne_mangler.extend(mangler)
                        if d_endret:
                            hus_endret = True

                    print(f"{bid}, {ramme['vegg_nr']}, {tatt_bort}, {satt_inn}")
                    vegglogg_linjer.append(
                        f"{bid} | {ramme['vegg_nr']} | {round(ramme['L'], 2)} | {fasade_kilde} | "
                        f"{'ja' if er_laast else 'nei'} | {'ja' if er_tvunget else 'nei'} | "
                        f"{kart_før_str} | {maalt_str} | ERSTATTET | "
                        f"{arvet_dorer} | {len(ark_tak_beholdt)} | {lagt_under_vegg}"
                    )
                else:
                    vegglogg_linjer.append(
                        f"{bid} | {ramme['vegg_nr']} | {round(ramme['L'], 2)} | {fasade_kilde} | "
                        f"{'ja' if er_laast else 'nei'} | {'ja' if er_tvunget else 'nei'} | "
                        f"{kart_før_str} | {maalt_str} | HOPPET (ingen gyldige elementer etter filtrering) | 0 | 0 | 0"
                    )

                t_inn, t_over, t_endret = _legg_til_trapper_for_vegg(
                    raw_elementer,
                    ramme,
                    x,
                    gjeldende_vind,
                    gjeldende_trapper,
                )
                trapper_lagt_inn += t_inn
                trapper_hoppet_over += t_over
                if t_endret:
                    hus_endret = True

            # Ettersjekk for MAALT_TVING: etter at alt annet er gjort på huset, skal hver dør (ikke port)
            # på behandlede vegger ha trapp innenfor 0,8 m sideveis på samme vegg.
            if er_tvunget:
                for fasade in fasader:
                    if not isinstance(fasade, dict):
                        continue
                    vegg_idx, ramme = _vegg_ramme(x, V, fasade)
                    if ramme is None:
                        continue
                    _, _, n_ekstra, ekstra_endret, _ = _sikre_trapper_under_alle_doerer_paa_behandlet_vegg(
                        bid, ramme, V, vegg_idx, gjeldende_vind, gjeldende_trapper
                    )
                    if n_ekstra > 0:
                        trapper_under_beholdt_doer += n_ekstra
                    if ekstra_endret:
                        hus_endret = True

            if hus_endret:
                if gjeldende_vind:
                    x['vind'] = gjeldende_vind
                if gjeldende_trapper:
                    x['trapper'] = gjeldende_trapper
                totalt_hus += 1
        except Exception as exc:
            print(f"FEIL {bid} {exc}")

    logg_sti = _vegglogg_sti()
    os.makedirs(os.path.dirname(logg_sti), exist_ok=True)
    with open(logg_sti, 'w', encoding='utf8') as f_logg:
        f_logg.write(
            "id | vegg | L | fasade_kilde | låst | tvunget | kart: vinduer/dører/porter | "
            "målt: vinduer/dører/porter | AVGJØRELSE | dører som arvet utseende | "
            "elementer i ark/tak beholdt | trapper lagt under dør\n"
        )
        for linje in vegglogg_linjer:
            f_logg.write(linje + "\n")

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
        f"VEGG BEHOLDT: {vegger_beholdt_antall} vegger på {len(hus_med_beholdt_vegg)} hus "
        f"(målt hadde færre vinduer enn kartet)."
    )
    print(
        f"DØR BEHOLDT: {doer_beholdt} dører på {len(vegger_med_beholdt_doer)} vegger, "
        f"{trapper_under_beholdt_doer} trapper lagt under."
    )
    print(
        f"VINDU-NORM: b={norm[0]:.2f} h={norm[1]:.2f} ({norm[2]} vinduer fra husark), "
        f"{stats['bredder_rettet']} bredder rettet, {stats['hoeyder_rettet']} høyder rettet."
    )
    print(f"TRAPPER: {trapper_lagt_inn} lagt inn, {trapper_hoppet_over} hoppet over")
    print(f"MAALT: {totalt_hus} hus, {totalt_vegger} vegger, {totalt_elementer} elementer")
    print(
        f"TVUNGET GATE: {len(tvungne_hus_behandlet)} hus, "
        f"{tvungne_doerer_paa_behandlet_vegg} dører på behandlede vegger, "
        f"{tvungne_doerer_med_trapp} av dem har trapp."
    )
    if tvungne_doerer_med_trapp < tvungne_doerer_paa_behandlet_vegg:
        for m_id, m_vegg, m_u in tvungne_mangler:
            print(f"MANGLER TRAPP: id={m_id} vegg={m_vegg} u={m_u}")
    datalag.legg_paa_logikk(data)         # trapp under dør og gesims på nytt, etter de målte dørene (fredag-3)
    return datalag.legg_paa_vegar(data)   # Vegars rettinger står også over målt-laget (kilder/vegar.json)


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
