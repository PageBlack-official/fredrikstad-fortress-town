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
