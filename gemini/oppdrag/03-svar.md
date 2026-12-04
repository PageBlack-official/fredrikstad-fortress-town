Del 1: Kontroll (høyre kolonne mot foto)Rad 1 (Voldgaten / bnr-193867952, rødt hus): Færre og mindre vinduer enn på fotoet og i det gamle kartet, takarkene mangler, listverket rundt vinduene er ikke tegnet, og nær-kamerautsnittet til venstre viser et kutt med åpen/grå innside inn mot huset.   lest-oversikt.jpg+ 2Rad 2 (Laboratoriegaten, lyst bygg med tårn): De rundbuede åpningene i 1. etasje mangler bue og tegnes som vanlige/rektangulære, vinduene er færre/mindre enn på fotoet, veggen er gul/beige i stedet for lys/hvitpusset, og listverk/detaljer mangler.   lest-oversikt.jpgRad 3 (mur/lavt hus til venstre, lys gavl med bue og tårn til høyre): Lavt hus/mur i forgrunnen mangler vinduer/åpninger på høyre utgave, bueformen i den lyse gavlen til høyre mangler, og farge-/listverkdetaljer er sterkt forenklet.   lest-oversikt.jpgDel 2: Årsak i fileneHvilket felt styrer vindusstørrelsen, og hvorfor blir den liten?
I bygg_merknader.py kaller etter_u(...) SV.radhoyder([('etg', len(r)) for r in rader_u], h, False) (med stor=False) og sender vb og vh inn i VR.element(...). SV.radhoyder bruker standardbredden R['vb'] (fra vinduer_regler), ikke veggens lengde eller lest vindusbredde. På en lang vegg (her 28,4 m i 03-skudd.json) blir fast vb liten, og etter_u tar heller ikke hensyn til vs.get('stor').   bygg_merknader.py.txt+ 2Hvorfor forsvinner arkene når et hus har flere bilder?
skjema-til-merknad.py setter "arker_erstatt": true når arker finnes og samler h['_arker'] på tvers av husets JSON-filer. I bygg_merknader.py nullstiller arker_erstatt = True eksisterende ark = [] før arker_legg kjøres per side via SV.retningsvegg(...). Hvis et bilde/side ikke gir treff i retningsvegg eller et annet bilde på huset mangler arker/overstyrer, kan arkene falle ut eller ikke bli med på riktig vegg.   skjema-til-merknad.py.txt+ 1Brukes b (bredden du leste) til noe?
Nei. I skjema-til-merknad.py leses w['b'] (f.eks. 0.08 i 03-skjema.json), men verdien brukes ikke til å regne ut bredde i meter (b * lengde) og sendes ikke videre til 03-merknad.json.   03-skjema.json.txt+ 1Er u lest som andel av bildet eller av veggen, og hva gjør omformeren ved lang vegg på skrå eller flere hus i samme bilde?
OPPGAVE i gemini-les.py definerer u som andel fra venstre kant av veggen (0 til 1), men ved skrå vinkel eller delvis synlig vegg blir anslaget i praksis påvirket av hva som ses i bildet.   gemini-les.py.txtLang vegg på skrå: skjema-til-merknad.py gjør ingen perspektiv- eller vinkelkorreksjon; den bruker sk['vender'], setter ved til midtpunktet mellom a og b, og klemmer u til [0.03, 0.97].Flere hus i samme bilde: Omformeren kobler <id>-v<vegg>*.json direkte til (id, vegg) fra skudd.json uten kontroll på om bildet viser flere hus eller nabobygg, og tilordner hele skjemaet til det ene huset.skjema-til-merknad.py.txtDel 3: RettelserRETTELSE i bygg_merknader.py (minst mulig endring for at vindusbredde i rader_u skal slå gjennom)Plaintextfinn-linje:
        for u in r:
            q = pos(u, vb)
            if bz < 2.5 and any(np.linalg.norm(q - np.array(d[:2])) < (vb + d[7]) / 2 for d in ut if d[9] in (1, 2)):
                continue                       # døra står der
            ut.append(VR.element(P, q, vb, w['n'], bz + vh / 2, vb, vh, 0)); n += 1

erstatt-linje:
        for item in r:
            u_val, w_b = (float(item[0]), float(item[1])) if isinstance(item, (list, tuple)) and len(item) >= 2 else (float(item['u']), float(item.get('b') or vb)) if isinstance(item, dict) else (float(item), vb)
            q = pos(u_val, w_b)
            if bz < 2.5 and any(np.linalg.norm(q - np.array(d[:2])) < (w_b + d[7]) / 2 for d in ut if d[9] in (1, 2)):
                continue                       # døra står der
            ut.append(VR.element(P, q, w_b, w['n'], bz + vh / 2, w_b, vh, 0)); n += 1
Nytt skjema-til-merknad.pyPython#!/usr/bin/env python3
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
    return round(max(0.03, min(0.97, float(u))), 3)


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


def vindu_bredde_m(b_verdi, vegg_lengde):
    """Regner vindusbredde i meter fra andel av vegglengde (med fornuftige grenser)."""
    standard = 1.1
    if not isinstance(b_verdi, (int, float)) or isinstance(b_verdi, bool):
        return standard
    b = float(b_verdi)
    if b <= 0:
        return standard
    lengde = float(vegg_lengde) if isinstance(vegg_lengde, (int, float)) and float(vegg_lengde) > 1.0 else 15.0
    bredde_m = b * lengde if b <= 1.0 else b
    return round(max(0.55, min(2.6, bredde_m)), 2)


def dor_maal(typ_tekst):
    t = str(typ_tekst or '').lower()
    if any(k in t for k in ('port', 'garasje', 'kjoreport', 'kjøreport')):
        return 2, 2.4, 2.5
    if 'rundbue' in t or 'bue' in t:
        return 2, 1.1, 2.2
    if 'dobbel' in t:
        return 1, 1.3, 2.3
    if any(k in t for k in ('kjeller', 'luke', 'lav')):
        return 1, 0.9, 1.6
    return 1, 1.0, 2.1


def er_kuttet(synlig):
    t = str(synlig or '').lower().strip()
    if not t or t == 'hele':
        return False
    return any(k in t for k in ('kutt', 'delvis', 'halv', 'skjult', 'del'))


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
                'b': post.get('b', 1.25),
                'h': post.get('h', 1.35),
            }
            rekkefolge.append(side)
        for u_val in post.get('andeler') or []:
            if all(abs(u_val - eks) > 0.035 for eks in per_side[side]['andeler']):
                per_side[side]['andeler'].append(u_val)
    ut = []
    for side in rekkefolge:
        entry = per_side[side]
        entry['andeler'].sort()
        ut.append(entry)
    return ut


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
            s = r.get('skjema')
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
                        b_m = vindu_bredde_m(w.get('b'), vegg_lengde)
                        rad_el.append([u_k, b_m])
                        wt = str(w.get('type') or '').lower()
                        alle_typer.append(wt)
                        if idx == 0:
                            grunn_typer.append(wt)
                rader_u_med_b.append(rad_el)
                rader_ant.append(len(rad_el))

            dorer = []
            for d in s.get('dorer') or []:
                if isinstance(d, dict) and isinstance(d.get('u'), (int, float)) and not isinstance(d.get('u'), bool):
                    typ, b, dh = dor_maal(d.get('type'))
                    dorer.append({'u': klem_u(d['u']), 'typ': typ, 'b': b, 'h': dh})

            v = {'side': side}
            if isinstance(sk.get('a'), list) and isinstance(sk.get('b'), list) and len(sk['a']) >= 2 and len(sk['b']) >= 2:
                v['ved'] = [
                    round((sk['a'][0] + sk['b'][0]) / 2, 2),
                    round((sk['a'][1] + sk['b'][1]) / 2, 2),
                ]

            if er_kuttet(s.get('synlig')) and any(n > 0 for n in rader_ant):
                v['rader'] = rader_ant
            else:
                v['rader_u'] = rader_u_med_b

            if dorer:
                v['dorer'] = dorer

            if any(('segment' in t or 'oval' in t) for t in alle_typer):
                v['bue'] = 2
            elif any('bue' in t for t in alle_typer):
                v['bue'] = 1

            har_butikk = any('butikk' in t for t in grunn_typer)
            if har_butikk:
                v['butikk'] = {'b': 1.7, 'h': 2.2, 'sill': 0.45}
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
                h['_arker'].append({'side': side, 'andeler': sorted(set(ark_u)), 'b': 1.25, 'h': 1.35})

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
            sett['karm_farge'] = til_hex(median_rgb(h['_list_rgb']))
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
Del 4: Endringer i OPPGAVE (gemini-les.py)Bare disse presiseringene trengs i OPPGAVE:   gemini-les.py.txtVed b: presiser at b er vinduets bredde som andel av hele vegglengden (0 til 1), ikke pikselbredde eller andel av et utsnitt/skråbilde.Ved type for vinduer: legg til segmentbue ved siden av bue («type = vanlig, stort, lite, butikk, bue, segmentbue eller rundt»).Ved Maal u langs den veggen som staar mest rett mot kamera og usikkert: legg til at hvis bare en del av veggen er synlig, vinkelen er skrå eller flere hus ses i bildet, skal u fortsatt vurderes langs veggen og avvik/nabobygg kort nevnes i usikkert.