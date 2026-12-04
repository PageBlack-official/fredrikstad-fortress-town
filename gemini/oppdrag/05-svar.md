Skrev om skjema-til-merknad.py fra bunnen av uten rytmefylling, utfylling eller sammenslåing mellom bilder, og velger bildet med størst synlig vegg (hel_bredde og minst skraa) per vegg.
Oppdaterte etter_u og sett i verktoy/bygg_merknader.py så lest plass, bredde, høyde, bue (bue per vindu), karm_farge og arker tegnes direkte uten å klemme høye vinduer til lave eller tvinge 11 på alt.datalag.py er ikke rørt, og scriptene bruker bare standardbiblioteket i Python samt eksisterende prosjektmoduler.Python# FIL: skjema-til-merknad.py
#!/usr/bin/env python3
"""Leser Gemini-skjemaer og lager merknader direkte fra det som ble lest.

Bruk: python3 skjema-til-merknad.py skudd-alle.json > merknader-gemini.json
"""
import glob
import json
import os
import re
import statistics
import sys

HER = os.path.dirname(os.path.abspath(__file__))

BUE_KODE = {
    'bue': 1,
    'buet': 1,
    'rund': 1,
    'rundt': 1,
    'halv': 1,
    'segment': 2,
    'oval': 2,
}


def er_tall(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def klem_u(u):
    return round(max(0.02, min(0.98, float(u))), 4)


def vindu_bredde_m(b_verdi, vegg_lengde):
    """Bredde i meter fra lest andel b * lengde, innenfor rimelige grenser for et vindu."""
    standard = 1.05
    if not er_tall(b_verdi):
        return standard
    b = float(b_verdi)
    if b <= 0:
        return standard
    if b <= 1.0:
        lengde = float(vegg_lengde) if er_tall(vegg_lengde) and float(vegg_lengde) > 0 else 15.0
        bredde_m = b * lengde
    else:
        bredde_m = b
    return round(max(0.45, min(2.4, bredde_m)), 2)


def bue_fra_type(vindu_type):
    t = str(vindu_type or '').lower()
    for ord_nokkel, kode in BUE_KODE.items():
        if ord_nokkel in t:
            return kode
    return 0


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


def rgb_ok(v):
    return (
        isinstance(v, list)
        and len(v) == 3
        and all(er_tall(c) for c in v)
    )


def median_rgb(liste):
    return [int(round(statistics.median(c[i] for c in liste))) for i in range(3)]


def til_hex(rgb):
    return '#%02x%02x%02x' % tuple(max(0, min(255, int(round(c)))) for c in rgb)


def tekst_usikkert(u):
    if isinstance(u, list):
        return ', '.join(str(x) for x in u if x)
    return str(u) if u else ''


def bilde_score(skjema_post, skudd_post):
    """Velger bildet der mest av veggen er synlig."""
    synlig = str((skjema_post.get('skjema') or {}).get('synlig') or '').lower()
    if 'hele' in synlig:
        synlig_poeng = 2
    elif 'kutt' in synlig or 'delvis' in synlig or 'skjult' in synlig:
        synlig_poeng = 0
    else:
        synlig_poeng = 1
    hel_bredde = 1 if skudd_post.get('hel_bredde') is True else 0
    skraa = float(skudd_post['skraa']) if er_tall(skudd_post.get('skraa')) else 90.0
    avstand = float(skudd_post['avstand']) if er_tall(skudd_post.get('avstand')) else 999.0
    return (hel_bredde, synlig_poeng, -skraa, -avstand)


def main():
    if len(sys.argv) < 2:
        sys.exit('Bruk: python3 skjema-til-merknad.py <skudd.json>')

    with open(sys.argv[1], encoding='utf8') as f:
        skudd_liste = json.load(f)

    skudd = {}
    for s in skudd_liste:
        try:
            skudd[(str(s['id']), int(s['vegg']))] = s
        except Exception:
            continue

    beste_per_vegg = {}
    for sti in sorted(glob.glob(os.path.join(HER, 'skjema', '*.json'))):
        try:
            with open(sti, encoding='utf8') as f:
                r = json.load(f)
            s = r.get('skjema')
            stem = os.path.splitext(os.path.basename(sti))[0]
            m = re.match(r'^(.+)-v(\d+)', stem)
            if not isinstance(s, dict) or not m:
                continue
            hid, vegg = m.group(1), int(m.group(2))
            if (hid, vegg) not in skudd:
                continue
            poeng = bilde_score(r, skudd[(hid, vegg)])
            if (hid, vegg) not in beste_per_vegg or poeng > beste_per_vegg[(hid, vegg)][0]:
                beste_per_vegg[(hid, vegg)] = (poeng, s, skudd[(hid, vegg)])
        except Exception:
            continue

    hus = {}
    for (hid, vegg), (_, s, sk) in sorted(beste_per_vegg.items()):
        side = sk['vender']
        vegg_lengde = sk.get('lengde')

        h = hus.setdefault(hid, {
            'id': hid,
            'kilde': 'Gemini-lesing (' + str(sk.get('dato') or '') + ')',
            'grunn': 'lest fra bilde, tegnes uten utfylling eller rytmeregler',
            'vegg': [],
            '_vegg_rgb': [],
            '_tak_rgb': [],
            '_list_rgb': [],
            '_sokkel_rgb': [],
            '_takvinduer': [],
            '_arker': [],
            '_piper_antall': 0,
            '_har_piper_lest': False,
            '_usikkert': [],
        })

        rader_u_med_b = []
        antall_vinduer = 0
        for rad in s.get('rader') or []:
            if not isinstance(rad, list):
                rader_u_med_b.append([])
                continue
            rad_el = []
            for w in rad:
                if isinstance(w, dict) and er_tall(w.get('u')):
                    u_k = klem_u(w['u'])
                    b_m = vindu_bredde_m(w.get('b'), vegg_lengde)
                    wt = str(w.get('type') or '').lower()
                    bue = bue_fra_type(wt)
                    rad_el.append({'u': u_k, 'b': b_m, 'type': wt, 'bue': bue})
                    antall_vinduer += 1
            rader_u_med_b.append(rad_el)

        dorer = []
        for d in s.get('dorer') or []:
            if isinstance(d, dict) and er_tall(d.get('u')):
                typ, b, dh = dor_maal(d.get('type'))
                dorer.append({'u': klem_u(d['u']), 'typ': typ, 'b': b, 'h': dh})

        v = {'side': side}
        if isinstance(sk.get('a'), list) and isinstance(sk.get('b'), list) and len(sk['a']) >= 2 and len(sk['b']) >= 2:
            v['ved'] = [
                round((float(sk['a'][0]) + float(sk['b'][0])) / 2, 2),
                round((float(sk['a'][1]) + float(sk['b'][1])) / 2, 2),
            ]
        v['rader_u'] = rader_u_med_b
        if dorer:
            v['dorer'] = dorer

        if antall_vinduer > 0 or dorer:
            h['vegg'].append(v)

        tv_u = []
        for tv in s.get('takvinduer') or []:
            if isinstance(tv, dict) and er_tall(tv.get('u')):
                tv_u.append(klem_u(tv['u']))
            elif er_tall(tv):
                tv_u.append(klem_u(tv))
        if tv_u:
            h['_takvinduer'].append({'side': side, 'andeler': tv_u, 'b': 0.6, 'h': 0.8})

        ark_andeler = []
        for ak in s.get('arker') or []:
            if isinstance(ak, dict) and er_tall(ak.get('u')):
                ark_andeler.append(klem_u(ak['u']))
            elif er_tall(ak):
                ark_andeler.append(klem_u(ak))
        if ark_andeler:
            h['_arker'].append({'side': side, 'andeler': ark_andeler, 'b': 1.15, 'h': 1.3})

        if er_tall(s.get('piper')):
            h['_har_piper_lest'] = True
            h['_piper_antall'] += int(s['piper'])

        if rgb_ok(s.get('veggfarge_rgb')):
            h['_vegg_rgb'].append(s['veggfarge_rgb'])
        if rgb_ok(s.get('takfarge_rgb')):
            h['_tak_rgb'].append(s['takfarge_rgb'])
        if rgb_ok(s.get('listverk_rgb')):
            h['_list_rgb'].append(s['listverk_rgb'])
        if rgb_ok(s.get('sokkel_rgb')):
            h['_sokkel_rgb'].append(s['sokkel_rgb'])

        us_txt = tekst_usikkert(s.get('usikkert'))
        if us_txt:
            h['_usikkert'].append(side + ': ' + us_txt)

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
            sett['karm_farge'] = til_hex(median_rgb(h['_list_rgb']))
        if h['_sokkel_rgb']:
            sett['sokkel'] = {'h': 0.6, 'farge': median_rgb(h['_sokkel_rgb'])}
        if sett:
            sett['farge_kilde'] = 'Gemini fra bilde'
            h['sett'] = sett
        if h['_takvinduer']:
            h['takvinduer'] = h['_takvinduer']
        if h['_arker']:
            h['arker_legg'] = h['_arker']
            h['arker_erstatt'] = False
        if h['_har_piper_lest'] and h['_piper_antall'] == 0:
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


def _vindu_hoyde(wt, vh_base, b_bruk):
    t = str(wt or '').lower()
    if 'lite' in t or 'liten' in t or 'rund' in t:
        return round(min(vh_base, max(0.65, b_bruk * 0.95)), 2)
    if 'butikk' in t or 'stort' in t or 'stor' in t:
        return round(max(vh_base, 1.55), 2)
    return round(max(vh_base, b_bruk * 1.15), 2)


def etter_u(x, w, P, rader_u, dorer, karm_farge=None):
    """Vinduene der de ble lest: rader_u = [[…] per etasje nederst først], u = andel av veggen w fra venstre sett
    utenfra; dører (u, b, h, typ) plassert på bakken (z = dh/2). Gir (vind, info)."""
    L = w['L']; h = x['h']
    hoyder, _ = SV.radhoyder([('etg', len(r)) for r in rader_u], h, False)
    if not hoyder and rader_u:
        n_r = len(rader_u)
        vh_f = max(1.15, min(1.55, (h - 0.9) / max(n_r, 1) * 0.65))
        step_f = max(1.8, (h - 0.8) / max(n_r, 1))
        hoyder = [(0.75 + idx * step_f, SV.R['vb'], vh_f) for idx in range(n_r)]

    def pos(u, b):
        t = u * L if w['venstre_til_hoyre'] else (1 - u) * L
        t = min(max(t, b / 2 + 0.32), L - b / 2 - 0.32) if L > b + 0.64 else L / 2
        return w['a'] + w['u'] * t

    ut = []
    for u, b, dh, typ in dorer:
        dh = min(dh, h - SV.R['gesims'] - 0.1)
        ut.append(VR.element(P, pos(u, b), b, w['n'], dh / 2, b, dh, typ))

    plassert = []
    for r, (bz, vb, vh) in zip(rader_u, hoyder):
        n = 0
        vh_rad = max(vh, 1.35) if len(rader_u) <= 2 else max(vh, 1.2)
        vh_rad = min(vh_rad, max(1.1, h - bz - 0.25))
        for item in r:
            if isinstance(item, dict):
                u_val = float(item['u'])
                w_b = float(item.get('b') or vb)
                wt = str(item.get('type') or '')
                w_bue = int(item.get('bue') or 0)
            elif isinstance(item, (list, tuple)) and len(item) >= 2:
                u_val, w_b, wt, w_bue = float(item[0]), float(item[1]), '', 0
            else:
                u_val, w_b, wt, w_bue = float(item), vb, '', 0

            b_bruk = round(max(0.45, min(2.4, w_b)), 2)
            vh_bruk = min(_vindu_hoyde(wt, vh_rad, b_bruk), max(0.65, h - bz - 0.2))
            q = pos(u_val, b_bruk)
            if bz < 2.5 and any(np.linalg.norm(q - np.array(d[:2])) < (b_bruk + d[7]) / 2 for d in ut if d[9] in (1, 2)):
                continue
            el_v = VR.element(P, q, b_bruk, w['n'], bz + vh_bruk / 2, b_bruk, vh_bruk, 0)
            el_v[10] = w_bue
            if karm_farge:
                el_v = list(el_v) + [karm_farge, 'karm']
            ut.append(el_v)
            n += 1
        plassert.append(n)
    return ut, dict(rader=plassert, dorer=len(dorer))


def vegg_ved(V, side, ved, maks_vinkel=35):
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
            vind = list(xv.get('vind') or [])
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
                if vs.get('rader_u') is not None:
                    el, info = etter_u(xv, w, P, vs['rader_u'], dorer, karm_farge=karm_farge)
                else:
                    el, info = SV.lag_fasade(xv, w, P, rader_fra(vs.get('rader', [])), dorer, vs.get('stor', False))
                    if karm_farge:
                        el = [list(e) + [karm_farge, 'karm'] if e[9] == 0 and len(e) < 13 else e for e in el]
                def paa_delen(v, wi=wi, w=w):
                    if VG.naermeste_vegg(V, np.array(v[:2]))[0] != wi: return False
                    t = float((np.array(v[:2]) - w['a']) @ w['u'])
                    return -0.05 <= t <= w['L'] + 0.05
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
                        if e[9] == 0 and e[10] == 0:
                            e[10] = vs['bue']
                if vs.get('spross'):
                    stil = {'T': 2}.get(vs['spross'], 0)
                    wins = [e for e in el if e[9] == 0]
                    if stil and wins:
                        zmin = min(e[2] - e[8] / 2 for e in wins)
                        for e in wins:
                            if (e[2] - e[8] / 2) > zmin + 0.6: e[11] = stil
                vind = [v for v in vind if not paa_delen(v)] + el
                for e in el:
                    if e[11] != 2: e[11] = 0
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
            th = x.get('th') or 0.82
            for a in m['arker_legg']:
                wi = SV.retningsvegg(x, V, a['side'])
                if wi is None: continue
                w = V[wi]; ltr = bool(w['u'] @ np.array([-w['n'][1], w['n'][0]]) > 0)
                for a_ in a['andeler']:
                    t_pos = a_ if ltr else (1.0 - a_)
                    q = w['a'] + w['u'] * w['L'] * t_pos - w['n'] * 0.65
                    tf = SV.t_paa_tak(x.get('tak2'), float(q[0]), float(q[1]))
                    zt = round(float(x['h']) + max(0.25, tf or 0.35) * th + 0.08, 2)
                    ark.append([round(float(q[0]), 2), round(float(q[1]), 2), zt, round(float(w['n'][0]), 4), round(float(w['n'][1]), 4), a.get('b', 1.15), a.get('h', 1.3)])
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
