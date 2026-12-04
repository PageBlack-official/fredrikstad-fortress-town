Henter veggramme (a, b, vegg) direkte fra fasaden i målefila og hopper over fasader uten gyldig a og b.   bygg_maalt.py.txt+ 2Slår sammen vinduer i samme etasje kun når overlappet overstiger halv bredde av det smaleste, og korter ned/hopper over vinduer mot takfot etter midtpunktet.   bygg_maalt.py.txtTeller alle filtrerte og hoppede tilfeller i oppsummeringslinja HOPPET: ... rett før MAALT: ....   bygg_maalt.py.txtPython# FIL: verktoy/bygg_maalt.py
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


def _er_trygt_hus(x, god_ids, dom_ids):
    if not isinstance(x, dict):
        return False
    bid = x.get('id')
    if not bid or bid in god_ids or bid in dom_ids:
        return False
    if x.get('skjul') or x.get('del_av') or '~' in str(bid):
        return False
    if x.get('kirke') or x.get('oppriss'):
        return False
    if x.get('fasade_kilde') == 'kvartaltegning':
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


def _filtrer_og_normaliser(elementer, takfot, stats):
    """Validerer mål, oversetter form/type og slår sammen overlappende vinduer."""
    gyldige = []
    for raw in elementer or []:
        if not isinstance(raw, dict):
            continue
        form = str(raw.get('form') or 'vindu').strip().lower()
        if form in ('ark', 'takvindu'):
            stats['ark_takvindu'] += 1
            continue
        if form not in ('vindu', 'dor', 'port'):
            continue

        typ_str = str(raw.get('type') or 'vanlig').strip().lower()
        try:
            u = float(raw['u'])
            z_bunn = float(raw.get('z', 0.0))
            b = float(raw['b'])
            h = float(raw['h'])
        except (KeyError, TypeError, ValueError):
            continue

        if not (math.isfinite(u) and math.isfinite(z_bunn) and math.isfinite(b) and math.isfinite(h)):
            continue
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


def _anvend_maalinger(data):
    maalt_dir = _maalt_katalog()
    maale_filer = _last_maalinger(maalt_dir)

    god_ids = set(datalag.husark_ark().keys())
    dom_ids = set(datalag.dom_hus().keys())

    bygg_liste = data.get('bygg') or []
    bygg_oppslag = {x.get('id'): x for x in bygg_liste if isinstance(x, dict) and x.get('id')}
    omg = VG.Omgivelser(bygg_liste, data.get('veier') or [], data.get('gardsrom') or [])

    totalt_hus = 0
    totalt_vegger = 0
    totalt_elementer = 0
    stats = {
        'ark_takvindu': 0,
        'smalt_eller_lavt': 0,
        'for_bredt': 0,
        'over_takfot': 0,
        'slått_sammen': 0,
        'fasader_uten_ramme': 0,
        'hus_ikke_rores': 0,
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

            V = VG.vegger(x, omg, slaa_sammen=False)
            P = np.array(x['p'], dtype=float)
            takfot = x.get('h')
            gjeldende_vind = list(x.get('vind') or [])

            hus_endret = False
            for fasade in fasader:
                if not isinstance(fasade, dict):
                    continue
                vegg_idx, ramme = _vegg_ramme(x, V, fasade)
                if ramme is None:
                    stats['fasader_uten_ramme'] += 1
                    continue

                klargjorte = _filtrer_og_normaliser(fasade.get('elementer'), takfot, stats)
                if not klargjorte:
                    continue

                nye_vektorer = [_bygg_element_vektor(P, ramme, item) for item in klargjorte]
                if not nye_vektorer:
                    continue

                beholdt = []
                tatt_bort = 0
                for v in gjeldende_vind:
                    if _element_paa_vegg(v, ramme, V, vegg_idx):
                        tatt_bort += 1
                    else:
                        beholdt.append(v)

                gjeldende_vind = beholdt + nye_vektorer
                satt_inn = len(nye_vektorer)
                hus_endret = True
                totalt_vegger += 1
                totalt_elementer += satt_inn
                print(f"{bid}, {ramme['vegg_nr']}, {tatt_bort}, {satt_inn}")

            if hus_endret:
                x['vind'] = gjeldende_vind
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
