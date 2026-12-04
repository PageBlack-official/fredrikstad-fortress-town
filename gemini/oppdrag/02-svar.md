datalag.py, bygg_merknader.py, streetview_fasader.py, bygg_lest.py, skjema-til-merknad.py, bnr-193867952-v6.json, skudd-eksempel.json, merknader-gemini.json[VERIFISERT] I grunndataene har huset feltet veggs (per-vegg farger) som overstyrer vegg i visningen; datalag.py nuller ut x['veggs'] = None og x['taks'] = None når husark setter ny farge, men verken bygg_merknader.py eller bygg_lest.py gjør det. Dermed ligger gammel veggs igjen på bnr-193867952 i utgaven lest og skjuler den nye veggfargen 176, 82, 58.
Minste rettelse: I verktoy/bygg_merknader.py, rett etter linje 119 (der løkka for felt og verdi i m.get('sett') kaller sett(felt, verdi)), legg til to linjer som kaller sett('veggs', None) når felt er lik 'vegg' og sett('taks', None) når felt er lik 'tak'.   datalag.py.txt+ 4Python#!/usr/bin/env python3
# Gjor det rike Gemini-skjemaet (skjema/<id>-v<vegg>*.json) om til merknader for verktoy/bygg_merknader.py.
# Bruk: python3 skjema-til-merknad.py <skudd.json> > merknader-gemini.json
import glob, json, os, re, statistics, sys

HER = os.path.dirname(os.path.abspath(__file__))


def klem_u(u):
    return round(max(0.03, min(0.97, float(u))), 3)


def rgb_ok(v):
    return isinstance(v, list) and len(v) == 3 and all(isinstance(c, (int, float)) for c in v)


def median_rgb(liste):
    return [int(round(statistics.median(c[i] for c in liste))) for i in range(3)]


def til_hex(rgb):
    return '#%02x%02x%02x' % tuple(max(0, min(255, int(c))) for c in rgb)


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
            rader_u = []
            rader_ant = []
            alle_typer = []
            grunn_typer = []
            for idx, rad in enumerate(rader_raa):
                if not isinstance(rad, list):
                    continue
                rad_u = []
                for w in rad:
                    if isinstance(w, dict) and isinstance(w.get('u'), (int, float)):
                        rad_u.append(klem_u(w['u']))
                        wt = str(w.get('type') or '').lower()
                        alle_typer.append(wt)
                        if idx == 0:
                            grunn_typer.append(wt)
                rader_u.append(rad_u)
                rader_ant.append(len(rad_u))

            dorer = []
            for d in s.get('dorer') or []:
                if isinstance(d, dict) and isinstance(d.get('u'), (int, float)):
                    typ, b, dh = dor_maal(d.get('type'))
                    dorer.append({'u': klem_u(d['u']), 'typ': typ, 'b': b, 'h': dh})

            v = {'side': side}
            if isinstance(sk.get('a'), list) and isinstance(sk.get('b'), list) and len(sk['a']) >= 2 and len(sk['b']) >= 2:
                v['ved'] = [round((sk['a'][0] + sk['b'][0]) / 2, 2), round((sk['a'][1] + sk['b'][1]) / 2, 2)]

            if er_kuttet(s.get('synlig')):
                v['rader'] = rader_ant
            else:
                v['rader_u'] = rader_u

            if dorer:
                v['dorer'] = dorer

            if any('segment' in t for t in alle_typer):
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
                if isinstance(tv, dict) and isinstance(tv.get('u'), (int, float)):
                    tv_u.append(klem_u(tv['u']))
                elif isinstance(tv, (int, float)):
                    tv_u.append(klem_u(tv))
            if tv_u:
                h['_takvinduer'].append({'side': side, 'andeler': tv_u, 'b': 0.6, 'h': 0.8})

            ark_u = []
            for ak in s.get('arker') or []:
                if isinstance(ak, dict) and isinstance(ak.get('u'), (int, float)):
                    ark_u.append(klem_u(ak['u']))
                elif isinstance(ak, (int, float)):
                    ark_u.append(klem_u(ak))
            if ark_u:
                h['_arker'].append({'side': side, 'andeler': ark_u, 'b': 1.25, 'h': 1.35})

            us_txt = tekst_usikkert(s.get('usikkert'))
            if isinstance(s.get('piper'), (int, float)):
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
        if h['_arker']:
            h['arker_legg'] = h['_arker']
            h['arker_erstatt'] = True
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
# SLUTT
