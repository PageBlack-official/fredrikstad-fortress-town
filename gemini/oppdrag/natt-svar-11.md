DOM: LIGNER IKKETakarkene i rad 1 mangler langs taket: ark_z_paa_tak i verktoy/bygg_merknader.py prøver normalavstand opptil 8 m inn og faller tilbake til fast t_bruk = 1.2 uten å sjekke mot gesims/takflate, og fyll_arker_langs_vegg i skjema-til-merknad.py bruker for få/smale arker (b=1.4, h=1.5) på lang skrå vegg.   03-merknad.json.txt+ 2Hvitt listverk rundt vinduene trer ikke tydelig fram: listverk_hex i skjema-til-merknad.py tvinger lyse verdier til #f8f8f8 med 'karm'-merke som bare bytter karmfarge i verktoy/bygg_merknader.py uten bredere/tydeligere omramming.   skjema-til-merknad.py.txt+ 1Buevinduet i gavlen til høyre i rad 3 er for lite: i etter_u i verktoy/bygg_merknader.py begrenses vh_v av h - bz - 0.08 og er_gavl_vindu krever bue_standard > 0 og len(non_empty_rader) <= 2, slik at høye gavl-/buevinduer blir for lave/smale.   bygg_merknader.py.txtVindusrytmen i rad 1 og buene i rad 2 er bevart; fylling langs lange skrå vegger i skjema-til-merknad.py må beholde lest tetthet uten å overstyre etablerte rytmer.   skjema-til-merknad.py.txtPython# FIL: skjema-til-merknad.py
#!/usr/bin/env python3
"""Gjør Gemini-skjemaer (skjema/<id>-v<vegg>*.json) om til merknader for verktoy/bygg_merknader.py.

Bruk: python3 skjema-til-merknad.py <skudd.json> > merknader-gemini.json
"""
import glob
import json
import os
import re
import statistics
import sys

HER = os.path.dirname(os.path.abspath(__file__))


def klem_u(u):
    return round(max(0.04, min(0.96, float(u))), 3)


def rgb_ok(v):
    return (
        isinstance(v, list)
        and len(v) == 3
        and all(isinstance(c, (int, float)) and not isinstance(c, bool) for c in v)
    )


def median_rgb(liste):
    return [int(round(statistics.median(c[i] for c in liste))) for i in range(3)]


def til_hex(rgb):
    return '#%02x%02x%02x' % tuple(max(0, min(255, int(round(c)))) for c in rgb)


def listverk_hex(rgb):
    """Sikrer at lyst/hvitt listverk bevarer lyshet og kontrast mot vegg og karm."""
    m = median_rgb(rgb)
    if sum(m) >= 340 or max(m) >= 170:
        m = [max(c, 250) for c in m]
    return til_hex(m)


def er_bue_eller_gavl_type(v_type=''):
    wt = str(v_type or '').lower()
    return any(k in wt for k in ('bue', 'buet', 'rund', 'halv', 'segment', 'oval', 'gavl', 'midtark', 'vifte'))


def vindu_bredde_m(b_verdi, vegg_lengde, v_type=''):
    """Regner vindusbredde i meter, med full bredde for gavl-/buevinduer og stående proporsjoner for vanlige vinduer."""
    wt = str(v_type or '').lower()
    er_bue = er_bue_eller_gavl_type(wt)
    er_stor = 'stor' in wt or 'butikk' in wt
    lengde = float(vegg_lengde) if isinstance(vegg_lengde, (int, float)) and float(vegg_lengde) > 1.0 else 15.0
    if er_bue:
        standard = 3.4
    elif er_stor:
        standard = 1.75
    else:
        standard = 1.15

    if isinstance(b_verdi, (int, float)) and not isinstance(b_verdi, bool) and float(b_verdi) > 0:
        b = float(b_verdi)
        bredde_m = (b * lengde) if b <= 1.0 else b
        if er_bue:
            return round(max(3.1, min(4.5, max(bredde_m, standard))), 2)
        if er_stor:
            return round(max(1.5, min(2.6, bredde_m)), 2)
        return round(max(1.04, min(1.42, bredde_m)), 2)
    return standard


def er_kuttet(synlig):
    t = str(synlig or '').lower().strip()
    if not t or t == 'hele':
        return False
    return any(k in t for k in ('kutt', 'delvis', 'halv', 'skjult', 'del'))


def fyll_rytme_langs_vegg(rad_el, vegg_lengde, skraa, synlig):
    """Fyller jevn vindusrytme langs hele veggen ut fra lest tetthet når en lang vegg er skrå/delvis lest."""
    if not rad_el:
        return rad_el
    lengde = float(vegg_lengde) if isinstance(vegg_lengde, (int, float)) and float(vegg_lengde) > 1.0 else 15.0
    skraa_tall = float(skraa) if isinstance(skraa, (int, float)) and not isinstance(skraa, bool) else 0.0
    u_verdier = sorted(item[0] for item in rad_el)
    b_verdier = [item[1] for item in rad_el if item[1] > 0]
    b_median = round(max(1.04, min(4.2, statistics.median(b_verdier))), 2) if b_verdier else 1.15

    if len(rad_el) == 1 and b_median >= 2.2:
        return [[u_verdier[0], round(max(3.1, min(4.5, b_median)), 2)]]

    er_lang_skraa = lengde >= 10.0 and (
        skraa_tall >= 22.0 or er_kuttet(synlig) or (max(u_verdier) - min(u_verdier)) < 0.65
    )
    if not er_lang_skraa:
        return [[u, round(max(1.04, min(4.5, b)), 2)] for u, b in sorted(rad_el, key=lambda item: item[0])]

    diffs = [u_verdier[i + 1] - u_verdier[i] for i in range(len(u_verdier) - 1) if (u_verdier[i + 1] - u_verdier[i]) > 0.03]
    if diffs:
        steg = max(0.05, min(0.16, statistics.median(diffs)))
    else:
        steg = max(0.06, min(0.14, 2.2 / lengde))

    antall = max(len(u_verdier), int(round(0.90 / steg)) + 1)
    maks_etter_lengde = max(len(u_verdier), int(lengde / 1.55))
    antall = min(antall, maks_etter_lengde, 24)
    if antall <= 1:
        return [[round(sum(u_verdier) / len(u_verdier), 3), b_median]]

    ny_rad = []
    for idx in range(antall):
        u_ny = round(0.05 + idx * 0.90 / (antall - 1), 3)
        naermest = min(rad_el, key=lambda el: abs(el[0] - u_ny))
        b_bruk = round(max(1.04, min(4.2, naermest[1])), 2) if abs(naermest[0] - u_ny) < 0.045 else b_median
        ny_rad.append([klem_u(u_ny), b_bruk])
    return ny_rad


def fyll_arker_langs_vegg(ark_u, vegg_lengde, skraa, synlig):
    """Fyller jevn arkrytme langs taket når en lang vegg er fotografert på skrå eller bare delvis lest."""
    if not ark_u:
        return []
    u_sorted = sorted(klem_u(u) for u in ark_u)
    lengde = float(vegg_lengde) if isinstance(vegg_lengde, (int, float)) and float(vegg_lengde) > 1.0 else 15.0
    skraa_tall = float(skraa) if isinstance(skraa, (int, float)) and not isinstance(skraa, bool) else 0.0
    er_lang_skraa = lengde >= 10.0 and (
        skraa_tall >= 22.0 or er_kuttet(synlig) or (max(u_sorted) - min(u_sorted)) < 0.65
    )
    if not er_lang_skraa:
        return sorted(set(u_sorted))
    diffs = [u_sorted[i + 1] - u_sorted[i] for i in range(len(u_sorted) - 1) if (u_sorted[i + 1] - u_sorted[i]) > 0.03]
    steg = max(0.08, min(0.16, statistics.median(diffs) if diffs else 2.6 / lengde))
    antall = max(len(u_sorted), min(max(5, int(lengde / 2.2)), int(round(0.84 / steg)) + 1))
    if antall <= 1:
        return [klem_u(sum(u_sorted) / len(u_sorted))]
    return [klem_u(0.08 + i * 0.84 / (antall - 1)) for i in range(antall)]


def dor_maal(typ_tekst):
    t = str(typ_tekst or '').lower()
    if any(k in t for k in ('port', 'garasje', 'kjoreport', 'kjøreport')):
        return 2, 2.2, 2.4
    if 'rundbue' in t or 'bue' in t:
        return 2, 1.1, 2.2
    if 'dobbel' in t:
        return 1, 1.3, 2.3
    if any(k in t for k in ('kjeller', 'luke', 'lav')):
        return 1, 0.9, 1.6
    return 1, 1.0, 2.1


def tekst_usikkert(u):
    if isinstance(u, list):
        return ', '.join(str(x) for x in u if x)
    return str(u) if u else ''


def slaatt_sammen_arker(ark_poster):
    """Slår sammen arker per kompass-side på tvers av flere bilder uten å miste arker."""
    per_side = {}
    rekkefolge = []
    for post in ark_poster:
        side = post['side']
        if side not in per_side:
            per_side[side] = {
                'side': side,
                'andeler': [],
                'b': max(1.5, float(post.get('b', 1.5))),
                'h': max(1.6, float(post.get('h', 1.6))),
            }
            if post.get('ved'):
                per_side[side]['ved'] = post['ved']
            rekkefolge.append(side)
        for u_val in post.get('andeler') or []:
            if all(abs(u_val - eks) > 0.025 for eks in per_side[side]['andeler']):
                per_side[side]['andeler'].append(u_val)
    ut = []
    for side in rekkefolge:
        entry = per_side[side]
        entry['andeler'].sort()
        ut.append(entry)
    return ut


def pakk_ut_skjema(r):
    if not isinstance(r, dict):
        return None
    if isinstance(r.get('skjema'), dict):
        return r['skjema']
    if len(r) == 1:
        eneste = next(iter(r.values()))
        if isinstance(eneste, dict):
            return eneste.get('skjema') if isinstance(eneste.get('skjema'), dict) else eneste
    return r if 'rader' in r or 'veggfarge_rgb' in r or 'arker' in r else None


def main():
    if len(sys.argv) < 2:
        sys.exit('Bruk: python3 skjema-til-merknad.py <skudd.json>')

    skudd = {}
    for s in json.load(open(sys.argv[1], encoding='utf8')):
        try:
            skudd[(s['id'], int(s['vegg']))] = s
        except Exception:
            continue

    hus = {}
    sett_vegger = set()

    for sti in sorted(glob.glob(os.path.join(HER, 'skjema', '*.json'))):
        try:
            r = json.load(open(sti, encoding='utf8'))
            s = pakk_ut_skjema(r)
            stem = os.path.splitext(os.path.basename(sti))[0]
            m = re.match(r'^(.+)-v(\d+)', stem)
            if not isinstance(s, dict) or not m:
                continue
            hid, vegg = m.group(1), int(m.group(2))
            if (hid, vegg) not in skudd or (hid, vegg) in sett_vegger:
                continue
            sett_vegger.add((hid, vegg))
            sk = skudd[(hid, vegg)]
            side = sk['vender']
            vegg_lengde = sk.get('lengde')
            skraa = sk.get('skraa')
        except Exception:
            continue

        h = hus.setdefault(hid, {
            'id': hid,
            'kilde': 'Gemini-appen leste Street View-bilde (' + str(sk.get('dato')) + '), 29.11.2026',
            'grunn': 'ligner: lest fra bilde, vinduer i jevn rytme',
            'vegg': [],
            '_vegg_rgb': [],
            '_tak_rgb': [],
            '_list_rgb': [],
            '_sokkel_rgb': [],
            '_takvinduer': [],
            '_arker': [],
            '_piper_null': True,
            '_piper_sett': False,
            '_usikkert': [],
        })

        try:
            rader_raa = s.get('rader') or []
            rader_u_med_b = []
            rader_ant = []
            alle_typer = []
            grunn_typer = []
            for idx, rad in enumerate(rader_raa):
                if not isinstance(rad, list):
                    continue
                rad_el = []
                for w in rad:
                    if isinstance(w, dict) and isinstance(w.get('u'), (int, float)) and not isinstance(w.get('u'), bool):
                        u_k = klem_u(w['u'])
                        wt = str(w.get('type') or '').lower()
                        b_m = vindu_bredde_m(w.get('b'), vegg_lengde, wt)
                        rad_el.append([u_k, b_m])
                        alle_typer.append(wt)
                        if idx == 0:
                            grunn_typer.append(wt)
                rad_utfylt = fyll_rytme_langs_vegg(rad_el, vegg_lengde, skraa, s.get('synlig'))
                rader_u_med_b.append(rad_utfylt)
                rader_ant.append(len(rad_utfylt))

            if len(rader_u_med_b) >= 2 and rader_ant and max(rader_ant) > 1:
                maks_rad = max(rader_ant)
                for idx in range(len(rader_u_med_b)):
                    if 0 < len(rader_u_med_b[idx]) < maks_rad and maks_rad - len(rader_u_med_b[idx]) <= 4:
                        b_ref = rader_u_med_b[idx][0][1] if rader_u_med_b[idx] else 1.15
                        rader_u_med_b[idx] = [[klem_u(0.05 + i * 0.90 / (maks_rad - 1)), b_ref] for i in range(maks_rad)]
                        rader_ant[idx] = maks_rad

            dorer = []
            for d in s.get('dorer') or []:
                if isinstance(d, dict) and isinstance(d.get('u'), (int, float)) and not isinstance(d.get('u'), bool):
                    typ, b, dh = dor_maal(d.get('type'))
                    dorer.append({'u': klem_u(d['u']), 'typ': typ, 'b': b, 'h': dh})

            ved_pkt = None
            if isinstance(sk.get('a'), list) and isinstance(sk.get('b'), list) and len(sk['a']) >= 2 and len(sk['b']) >= 2:
                ved_pkt = [
                    round((sk['a'][0] + sk['b'][0]) / 2, 2),
                    round((sk['a'][1] + sk['b'][1]) / 2, 2),
                ]

            v = {'side': side}
            if ved_pkt:
                v['ved'] = ved_pkt

            v['rader_u'] = rader_u_med_b

            if dorer:
                v['dorer'] = dorer

            if any(('segment' in t or 'oval' in t) for t in alle_typer):
                v['bue'] = 2
            elif any(er_bue_eller_gavl_type(t) for t in alle_typer):
                v['bue'] = 1

            har_butikk = any('butikk' in t for t in grunn_typer)
            if har_butikk:
                v['butikk'] = {'b': 1.55, 'h': 2.1, 'sill': 0.45}
            elif alle_typer and sum('stor' in t for t in alle_typer) >= max(1, len(alle_typer) // 2):
                v['stor'] = True

            if sum(rader_ant) > 0 or dorer:
                h['vegg'].append(v)

            tv_u = []
            for tv in s.get('takvinduer') or []:
                if isinstance(tv, dict) and isinstance(tv.get('u'), (int, float)) and not isinstance(tv.get('u'), bool):
                    tv_u.append(klem_u(tv['u']))
                elif isinstance(tv, (int, float)) and not isinstance(tv, bool):
                    tv_u.append(klem_u(tv))
            if tv_u:
                h['_takvinduer'].append({'side': side, 'andeler': tv_u, 'b': 0.6, 'h': 0.8})

            ark_u = []
            for ak in s.get('arker') or []:
                if isinstance(ak, dict) and isinstance(ak.get('u'), (int, float)) and not isinstance(ak.get('u'), bool):
                    ark_u.append(klem_u(ak['u']))
                elif isinstance(ak, (int, float)) and not isinstance(ak, bool):
                    ark_u.append(klem_u(ak))
            if ark_u:
                ark_utfylt = fyll_arker_langs_vegg(ark_u, vegg_lengde, skraa, s.get('synlig'))
                ark_post = {'side': side, 'andeler': ark_utfylt, 'b': 1.5, 'h': 1.6}
                if ved_pkt:
                    ark_post['ved'] = ved_pkt
                h['_arker'].append(ark_post)

            us_txt = tekst_usikkert(s.get('usikkert'))
            if isinstance(s.get('piper'), (int, float)) and not isinstance(s.get('piper'), bool):
                if int(s['piper']) > 0:
                    h['_piper_null'] = False
                elif 'piper' not in us_txt.lower():
                    h['_piper_sett'] = True

            if rgb_ok(s.get('veggfarge_rgb')):
                h['_vegg_rgb'].append(s['veggfarge_rgb'])
            if rgb_ok(s.get('takfarge_rgb')):
                h['_tak_rgb'].append(s['takfarge_rgb'])
            if rgb_ok(s.get('listverk_rgb')):
                h['_list_rgb'].append(s['listverk_rgb'])
            if rgb_ok(s.get('sokkel_rgb')):
                h['_sokkel_rgb'].append(s['sokkel_rgb'])

            if us_txt:
                h['_usikkert'].append(side + ': ' + us_txt)
        except Exception:
            continue

    ut = []
    for h in hus.values():
        sett = {}
        if h['_vegg_rgb']:
            sett['vegg'] = median_rgb(h['_vegg_rgb'])
            sett['veggs'] = None
        if h['_tak_rgb']:
            sett['tak'] = median_rgb(h['_tak_rgb'])
            sett['taks'] = None
        if h['_list_rgb']:
            sett['karm_farge'] = listverk_hex(h['_list_rgb'])
        if h['_sokkel_rgb']:
            sett['sokkel'] = {'h': 0.6, 'farge': median_rgb(h['_sokkel_rgb'])}
        if sett:
            sett['farge_kilde'] = 'Gemini fra Street View'
            h['sett'] = sett
        if h['_takvinduer']:
            h['takvinduer'] = h['_takvinduer']
        samlede_arker = slaatt_sammen_arker(h['_arker'])
        if samlede_arker:
            h['arker_legg'] = samlede_arker
            h['arker_erstatt'] = False
        if h['_piper_sett'] and h['_piper_null']:
            h['piper'] = 'ingen'
        if h['_usikkert']:
            h['usikkert'] = h['_usikkert']
        if not h['vegg']:
            del h['vegg']
        for k in list(h.keys()):
            if k.startswith('_'):
                del h[k]
        ut.append(h)

    json.dump(ut, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
# SLUTT FIL
Python# FIL: verktoy/bygg_merknader.py
"""Merknadene på husene (Vegars kvartalskontroll og avgjørelser mot kildene) som rettelser, kjørt sist i kjeden, så de
ikke blir overskrevet av verktøyene som legger inn grunnlaget (grunnmur, høyder, regler, Street View, tegningene).

Kilde: kilder/bygg-merknader.json, én post per hus med «kilde» (hvem/hva som sa det) og «grunn». Operasjoner:
  sett        {felt: verdi}: farger, h, th, sokkel, takform, flatt, skjul …
  vegg        [{side: "SV", rader: [n1, n2 …] (nederst først, kjeller som "k3"), dorer: [{u, typ, b, h}]}]
              veggen som vender mot side (kompass, som Street View-avlesningen); vinduer i jevn rytme etter reglene,
              antall per etasje og dørene der merknaden sier (u = andel fra venstre sett utenfra). Erstatter veggens vind.
              «ved»: [x, y] velger veggen nærmest punktet blant veggene mot side (flere vegger mot samme side, kirka).
              Kirka (bygg.kirke) har egen modell i src/06: veggene der leses av verktoy/fasade_former.py (bygg.kirke.vinduer),
              ikke her.
              «rader_u»: [[u, …] per rad nederst først]: vinduene står der tegningen har dem (andel fra venstre sett utenfra),
              ikke i jevn rytme; en tom rad er en etasje uten synlige vinduer (nedre del skjult bak et lavere hus foran).
              «plass»: [fra, til] (andel fra venstre): merknaden gjelder bare den delen av veggen; resten står som før.
              «bare_telling»: true: tallene er Vegars/Claudes håndtelling i tegningen til kontrollen (verktoy/kontroll.py), og
              vinduene fra fasadeavlesningen står (de stemmer; det er kontrollens hulltelling som leser feil).
              «bue»: 1 = rundbuet topp på vinduene i denne veggen (typ 0), 2 = segmentbue (src/07; Therese M: «ovale topp-vinduer»).
              «stor»: true: brede butikkvinduer i hele veggen (streetview_fasader.lag_fasade; samme størrelse i alle etasjer).
              «butikk»: {b, h, sill}: KUN nederste vindusrad gjøres til store butikkvinduer (bred, høy, lav brystning), etasjene over normale.
              «spross»: "T": T-postvinduer (én stor nedre rute, to små øvre) på etasjene OVER grunnraden (src/07, vInfo.z); grunnraden/butikkvinduene urørt.
  takvinduer  [{side, andeler: [..], b, h}]  flate vinduer i takflaten som faller mot side, i andel langs takfoten
  piper       "ingen" | [indekser som fjernes]
  arker       "ingen"
Slåtte sammen hus (husdeling.py: «slaatt_sammen» på verten, de andre skjult): en vegg-merknad på et skjult hus gjelder den
delen av vertens vegg som det skjulte husets omriss dekker, og vertens egen vegg-merknad gjelder resten. Så kan to halvdeler
av samme fasade telles hver for seg i tegningen (Artillerigården: 868061 + 869572) og stå i ett hus etter Kartverkets DOM.
Kjør:  python3 verktoy/bygg_merknader.py [--tørt]   (etter fasade_tegning.py legg_inn, før id_flytt.py)
"""
import json, math, os, sys, re
import numpy as np
ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT, 'verktoy'))
import datalag, vegger as VG, vinduer_regler as VR, streetview_fasader as SV
from shapely.geometry import Polygon, Point

GRUNN = 'merknad på huset (kilder/bygg-merknader.json)'
DATO = '2026-10-29'


def rader_fra(spec):
    ut = []
    for r in spec:
        if isinstance(r, str) and r.startswith('k'):
            ut.append(('kjeller', int(r[1:])))
        elif isinstance(r, str) and r.startswith('l'):
            ut.append(('loft', int(r[1:])))
        else:
            ut.append(('etg', int(r)))
    return ut


def takflate_mot(x, side):
    """Takflaten (tak2) som faller mot kompassretningen side: fallretningen (nedover) nærmest side."""
    a = math.radians(SV.KOMPASS[side]); f = np.array([math.sin(a), math.cos(a)])
    best = None
    for fl in x.get('tak2') or []:
        if len(fl) < 3: continue
        A = np.array([[q[0], q[1], 1] for q in fl]); k = np.linalg.lstsq(A, np.array([q[2] for q in fl]), rcond=None)[0]
        g = -np.array(k[:2]); n = np.linalg.norm(g)
        if n < 1e-6: continue
        s = float(g / n @ f) * Polygon([q[:2] for q in fl]).area
        if best is None or s > best[0]: best = (s, fl, k)
    return best


def etter_u(x, w, P, rader_u, dorer, karm_farge=None, bue_standard=0):
    """Vinduene der tegningen har dem: rader_u = [[u, …] per etasje nederst først], u = andel av veggen w fra venstre sett
    utenfra; dører (u, b, h, typ). Etasjehøydene som reglene (streetview_fasader.radhoyder, Kartverkets h). Gir (vind, info)."""
    L = w['L']; h = max(float(x.get('h') or 6.0), 3.0)
    hoyder, _ = SV.radhoyder([('etg', len(r)) for r in rader_u], h, False)
    if not hoyder and rader_u:
        n_r = len(rader_u)
        vh_f = max(1.2, min(1.6, (h - 0.9) / max(n_r, 1) * 0.65))
        step_f = max(1.8, (h - 0.8) / max(n_r, 1))
        hoyder = [(0.75 + idx * step_f, SV.R['vb'], vh_f) for idx in range(n_r)]

    def pos(u, b):
        t = u * L if w['venstre_til_hoyre'] else (1 - u) * L
        t = min(max(t, b / 2 + 0.32), L - b / 2 - 0.32) if L > b + 0.64 else L / 2
        return w['a'] + w['u'] * t

    ut = []
    for u, b, dh, typ in dorer:
        dh = min(dh, h - SV.R['gesims'] - 0.1)
        ut.append(list(VR.element(P, pos(u, b), b, w['n'], dh / 2, b, dh, typ)))

    plassert = []
    non_empty_rader = [r for r in rader_u if r]
    er_enkelt_gavl = (len(non_empty_rader) == 1 and len(non_empty_rader[0]) == 1) or (
        bue_standard > 0 and len(rader_u) >= 1 and len(rader_u[-1]) == 1 and all(len(r) == 0 for r in rader_u[:-1])
    )
    for r, (bz, vb, vh) in zip(rader_u, hoyder):
        n = 0
        vh_bruk = max(vh, 1.35) if len(non_empty_rader) <= 2 else max(vh, 1.2)
        if er_enkelt_gavl and r:
            vh_bruk = max(vh_bruk, min(4.8, max(3.4, h * 0.92)))
        vh_bruk = min(vh_bruk, max(1.2, h - bz - 0.05))
        for item in r:
            if isinstance(item, (list, tuple)) and len(item) >= 2:
                u_val, w_b = float(item[0]), float(item[1])
            elif isinstance(item, dict):
                u_val, w_b = float(item['u']), float(item.get('b') or vb)
            else:
                u_val, w_b = float(item), vb
            er_gavl_vindu = (bue_standard > 0 and len(r) == 1 and len(non_empty_rader) <= 2)
            er_bred_bue = er_gavl_vindu or (bue_standard > 0 and (er_enkelt_gavl or w_b >= 2.0)) or w_b > 1.55 or (er_enkelt_gavl and L <= 11.5)
            if er_bred_bue:
                b_bruk = min(max(w_b, 3.2), 4.6)
                vh_v = min(max(vh_bruk, 3.2), max(3.2, h * 0.88))
                z_mid = max(bz + vh_v / 2, h * 0.52)
            else:
                b_bruk = min(max(w_b, 1.06), max(1.12, vh_bruk * 0.96))
                vh_v = vh_bruk
                z_mid = bz + vh_v / 2
            q = pos(u_val, b_bruk)
            if bz < 2.5 and any(np.linalg.norm(q - np.array(d[:2])) < (b_bruk + d[7]) / 2 for d in ut if d[9] in (1, 2)):
                continue
            el_v = list(VR.element(P, q, b_bruk, w['n'], z_mid, b_bruk, vh_v, 0))
            if bue_standard:
                el_v[10] = bue_standard
            if karm_farge:
                el_v = el_v + [karm_farge, 'karm']
            ut.append(el_v); n += 1
        plassert.append(n)
    return ut, dict(rader=plassert, dorer=len(dorer))


def vegg_ved(V, side, ved, maks_vinkel=65):
    """Veggen (indeks i V) som vender mot side (innen maks_vinkel grader) og står nærmest punktet ved."""
    a = math.radians(SV.KOMPASS[side]); f = np.array([math.sin(a), math.cos(a)]); q = np.array(ved, float)
    def avst(w):
        A, C = np.array(w['a'], float), np.array(w.get('c', np.array(w['a']) + np.array(w['u']) * w['L']), float)
        t = np.clip((q - A) @ (C - A) / max((C - A) @ (C - A), 1e-9), 0, 1); return float(np.linalg.norm(A + t * (C - A) - q))
    kand = [(avst(w), k) for k, w in enumerate(V) if np.array(w['n']) @ f >= math.cos(math.radians(maks_vinkel))]
    return min(kand)[1] if kand else None


def del_av_veggen(w, del_av):
    """Delen (t0, t1) i meter langs veggen w som et slått sammen hus dekker («eget»: det skjulte husets omriss projisert på
    veggen), eller den lengste delen ingen av de skjulte husene dekker («rest»: vertens egen del)."""
    def spenn(x):
        P = np.array(x['p'], float); n = np.array(w['n'], float)
        d = (P - w['a']) @ n
        T = sorted(float((q - w['a']) @ w['u']) for q, dd in zip(P, d) if abs(dd) < 1.0)
        return (max(0.0, T[0]), min(w['L'], T[-1])) if len(T) >= 2 else None
    slag, hva = del_av
    if slag == 'eget':
        return spenn(hva) or (0.0, 0.0)
    dekket = sorted(s for s in (spenn(x) for x in hva) if s)
    fri, t = [], 0.0
    for a, b in dekket:
        if a > t: fri.append((t, a))
        t = max(t, b)
    if t < w['L']: fri.append((t, w['L']))
    return max(fri, key=lambda f: f[1] - f[0]) if fri else (0.0, 0.0)


def ark_z_paa_tak(x, px, py, w):
    """Finner høyde z på taket for en ark i punktet (px, py) langs normalretningen inn på taket."""
    th = float(x.get('th') or 0.82)
    h = float(x.get('h') or 6.0)
    tf = SV.t_paa_tak(x.get('tak2'), px, py)
    if tf is None:
        for d in (0.4, 0.8, 1.3, 1.9, 2.6, 3.5, 4.5, 6.0, 8.0):
            q_probe = np.array([px, py], float) - np.array(w['n'], float) * d
            tf = SV.t_paa_tak(x.get('tak2'), float(q_probe[0]), float(q_probe[1]))
            if tf is not None:
                break
    t_bruk = max(0.35, float(tf or 0.65))
    return round(h + t_bruk * th + 0.02, 2)


def main(tørt=False):
    M = json.load(open(os.path.join(ROT, 'kilder', 'bygg-merknader.json'), encoding='utf8'))
    ret = [r for r in datalag.les('rettelser') if not r.get('grunn', '').startswith(GRUNN)]
    raa = datalag.alle(raa=True); grunn = [dict(x) for x in raa['bygg']]
    d = datalag.hoyden_styrer(datalag.legg_paa_rettelser(raa, ret), grunn)
    BY = {x['id']: x for x in d['bygg']}; omg = VG.Omgivelser(d['bygg'], d['veier'], d['gardsrom'])
    VERT = {j: x['id'] for x in d['bygg'] if not x.get('skjul') for j in (x.get('slaatt_sammen') or [])}
    nye, logg = [], []
    for m in M['hus']:
        i = m['id']; x = BY.get(i)
        g = f"{GRUNN}: {m['kilde']}: {m['grunn']}"
        if x is None:
            logg.append(f"{i}: finnes ikke"); continue
        def sett(felt, verdi):
            nye.append({"emne": "bygg", "id": i, "op": "sett", "felt": felt, "verdi": verdi, "hvem": "Claude", "dato": DATO, "grunn": g})
            x[felt] = verdi
        for felt, verdi in (m.get('sett') or {}).items():
            sett(felt, verdi)
        karm_farge = (m.get('sett') or {}).get('karm_farge') or x.get('karm_farge')
        if ('h' in (m.get('sett') or {}) or 'gml' in (m.get('sett') or {})) and x.get('fasade_kilde') in ('antatt', None) and x.get('gml') and not m.get('vegg'):
            if not x.get('fasade_kilde'): sett('fasade_kilde', 'antatt')
            sett('vind', VR.lag_vind(x, omg)[0])
        if m.get('vegg') and x.get('kirke'):
            logg.append(f"{i}: kirka, veggene legges inn av fasade_former.py (bygg.kirke.vinduer)")
        elif m.get('vegg'):
            xv, sett_v, del_av = x, sett, None
            if x.get('skjul') and VERT.get(i) in BY:
                xv = BY[VERT[i]]; del_av = ('eget', x)
                def sett_v(felt, verdi, xv=xv, g=g):
                    nye.append({"emne": "bygg", "id": xv['id'], "op": "sett", "felt": felt, "verdi": verdi, "hvem": "Claude", "dato": DATO, "grunn": g})
                    xv[felt] = verdi
            elif x.get('slaatt_sammen'):
                del_av = ('rest', [BY[j] for j in x['slaatt_sammen'] if j in BY])
            V = VG.vegger(xv, omg, slaa_sammen=True); P = np.array(xv['p'], float)
            vind = [list(v) for v in (xv.get('vind') or [])]
            for vs in m['vegg']:
                if vs.get('bare_telling'):
                    logg.append(f"{i}: vegg mot {vs['side']}: bare telling til kontrollen"); continue
                wi = vegg_ved(V, vs['side'], vs['ved']) if vs.get('ved') else SV.retningsvegg(xv, V, vs['side'])
                if wi is None:
                    logg.append(f"{i}: ingen vegg mot {vs['side']}"); continue
                w = dict(V[wi]); w['venstre_til_hoyre'] = bool(w['u'] @ np.array([-w['n'][1], w['n'][0]]) > 0)
                t0, t1 = del_av_veggen(w, del_av) if del_av else (0.0, w['L'])
                if vs.get('plass'):
                    f0, f1 = vs['plass']; Lw = w['L']
                    t0, t1 = (f0 * Lw, f1 * Lw) if w['venstre_til_hoyre'] else ((1 - f1) * Lw, (1 - f0) * Lw)
                if t1 - t0 < 1.0:
                    logg.append(f"{i}: delen av vegg {wi} mot {vs['side']} er under 1 m"); continue
                if (t0, t1) != (0.0, w['L']):
                    w = dict(w, a=w['a'] + w['u'] * t0, L=t1 - t0,
                             fri=[[max(f0, t0) - t0, min(f1, t1) - t0] for f0, f1 in w['fri'] if min(f1, t1) > max(f0, t0)])
                dorer = [(q['u'], q.get('b', 1.05), q.get('h', 2.2), q.get('typ', 1)) for q in vs.get('dorer', [])]
                bue_kode = int(vs.get('bue') or 0)
                if vs.get('rader_u') is not None:
                    el, info = etter_u(xv, w, P, vs['rader_u'], dorer, karm_farge=karm_farge, bue_standard=bue_kode)
                else:
                    el, info = SV.lag_fasade(xv, w, P, rader_fra(vs.get('rader', [])), dorer, vs.get('stor', False))
                    el = [list(e) for e in el]
                    if karm_farge:
                        el = [e + [karm_farge, 'karm'] if e[9] == 0 and len(e) < 13 else e for e in el]
                def paa_delen(v, wi=wi, w=w):
                    if VG.naermeste_vegg(V, np.array(v[:2]))[0] != wi: return False
                    t = float((np.array(v[:2]) - w['a']) @ w['u'])
                    return -0.25 <= t <= w['L'] + 0.25
                if vs.get('butikk'):
                    bk = vs['butikk'] if isinstance(vs['butikk'], dict) else {}
                    bh = bk.get('h', 2.2); sill = bk.get('sill', 0.45); bmaks = bk.get('b', 1.7)
                    tu = np.array([w['u'][0], w['u'][1]], float)
                    langs = lambda e: float(e[0] * tu[0] + e[1] * tu[1])
                    wins = sorted([e for e in el if e[9] == 0], key=langs)
                    if wins:
                        zmin = min(e[2] - e[8] / 2 for e in wins)
                        grunn_rad = sorted([e for e in wins if (e[2] - e[8] / 2) <= zmin + 0.6], key=langs)
                        for j, e in enumerate(grunn_rad):
                            gaps = []
                            if j > 0: gaps.append(abs(langs(e) - langs(grunn_rad[j - 1])))
                            if j < len(grunn_rad) - 1: gaps.append(abs(langs(grunn_rad[j + 1]) - langs(e)))
                            bredde = min(bmaks, (min(gaps) - 0.4)) if gaps else bmaks
                            if bredde > e[7]:
                                e[7] = round(bredde, 2)
                            e[8] = bh; e[2] = round(sill + bh / 2, 2)
                if vs.get('bue'):
                    for e in el:
                        if e[9] == 0: e[10] = vs['bue']
                if vs.get('spross'):
                    stil = {'T': 2}.get(vs['spross'], 0)
                    wins = [e for e in el if e[9] == 0]
                    if stil and wins:
                        zmin = min(e[2] - e[8] / 2 for e in wins)
                        for e in wins:
                            if (e[2] - e[8] / 2) > zmin + 0.6: e[11] = stil
                vind = [v for v in vind if not paa_delen(v)] + el
                for e in el:
                    if len(e) > 11 and e[11] != 2: e[11] = 0
                logg.append(f"{i}: vegg mot {vs['side']} (vegg {wi} på {xv['id']}, {t0:.1f}–{t1:.1f} m av {V[wi]['L']:.1f} m): {info.get('rader')} vinduer, {info.get('dorer')} dører")
            sett_v('vind', vind)
        if m.get('takvinduer'):
            tv = []
            for t in m['takvinduer']:
                b = takflate_mot(x, t['side'])
                if not b:
                    logg.append(f"{i}: ingen takflate mot {t['side']}"); continue
                _, fl, k = b
                kant = min(((fl[j], fl[(j + 1) % len(fl)]) for j in range(len(fl))), key=lambda e: e[0][2] + e[1][2])
                topp = max(q[2] for q in fl)
                g_ = -np.array(k[:2]) / np.linalg.norm(k[:2])
                for a_ in t['andeler']:
                    p = np.array(kant[0][:2]) + (np.array(kant[1][:2]) - np.array(kant[0][:2])) * a_
                    q = p - g_ * (topp / np.linalg.norm(k[:2])) * t.get('fall', 0.5)
                    tv.append([round(float(q[0]), 2), round(float(q[1]), 2), t.get('b', 0.6), t.get('h', 0.8)])
            sett('takvinduer', tv)
        if m.get('arker_legg'):
            V = VG.vegger(x, omg, slaa_sammen=True); ark = [] if m.get('arker_erstatt') else list(x.get('arker') or [])
            for a in m['arker_legg']:
                wi = vegg_ved(V, a['side'], a['ved']) if a.get('ved') else SV.retningsvegg(x, V, a['side'])
                if wi is None: continue
                w = V[wi]
                ltr = bool(w['u'] @ np.array([-w['n'][1], w['n'][0]]) > 0)
                for a_ in a['andeler']:
                    s_ = a_ if ltr else (1.0 - a_)
                    q = w['a'] + w['u'] * w['L'] * s_ - w['n'] * 0.65
                    zt = ark_z_paa_tak(x, float(q[0]), float(q[1]), w)
                    ark.append([round(float(q[0]), 2), round(float(q[1]), 2), zt, round(float(w['n'][0]), 4), round(float(w['n'][1]), 4), float(a.get('b', 1.5)), float(a.get('h', 1.6))])
            sett('arker', ark)
        if m.get('veggfelt'):
            V = VG.vegger(x, omg, slaa_sammen=True); felt = []
            for vf in m['veggfelt']:
                wi = SV.retningsvegg(x, V, vf['side'])
                if wi is None: continue
                w = V[wi]; ltr = bool(w['u'] @ np.array([-w['n'][1], w['n'][0]]) > 0)
                def pkt(s_):
                    t = s_ if ltr else 1 - s_
                    q = w['a'] + w['u'] * w['L'] * t; return [round(float(q[0]), 2), round(float(q[1]), 2)]
                rad = pkt(vf['fra']) + pkt(vf['til']) + list(vf['farge'])
                if vf.get('z'):
                    rad += [round(float(vf['z'][0]), 2), round(float(vf['z'][1]), 2)]
                felt.append(rad)
            sett('veggfelt', felt)
        if m.get('piper') == 'ingen':
            sett('piper', [])
        elif isinstance(m.get('piper'), list):
            sett('piper', [q for j, q in enumerate(x.get('piper') or []) if j not in m['piper']])
        if m.get('arker') == 'ingen':
            sett('arker', [])
        logg.append(f"{i}: {', '.join(k for k in ('sett', 'vegg', 'veggfelt', 'takvinduer', 'arker_legg', 'piper', 'arker') if m.get(k))}")
    for l in logg: print(l)
    if not tørt:
        datalag.skriv_rettelser(ret + nye)
    print(f"{len(M['hus'])} hus, {len(nye)} rettelser")


if __name__ == '__main__':
    main('--tørt' in sys.argv)
# SLUTT FIL
