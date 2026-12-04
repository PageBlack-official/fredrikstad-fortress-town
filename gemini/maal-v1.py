#!/usr/bin/env python3
"""Måling fra bokser: Gemini peker ut hvert vindu i bildet (bokser/<id>-<del>.json), husark_maal.til_fasade legger det på veggen i meter.
  maal.py utvalg N   -> bildestier for de N første godkjente husene med bilde (Bullgården først)
  maal.py maal       -> maalt/<id>.json for alt som ligger i bokser/
  maal.py test [n]   -> sammenligner maalt/ med godkjente husark (fasit), per fasade og samlet
Kjøres med ~/sot-maskin/py/bin/python (husark_maal trenger datalag)."""
import glob, json, math, os, statistics, sys

HER = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(os.path.dirname(HER), 'gemini-ligner')
W, H = 1280, 720
FORST = 'bnr-193918239'


def godkjente():
    ut = {}
    for f in sorted(glob.glob(os.path.join(G, 'kilder', 'husark', '*.json'))):
        try:
            h = json.load(open(f))
        except Exception:
            continue
        g = h.get('godkjent')
        if isinstance(h.get('fasader'), list) and (g is True or (isinstance(g, dict) and g.get('ja'))):
            ut[h['id']] = h
    return ut


def bilde_del(fa):
    return (str(fa.get('bilde') or '').replace(',', ' ').split() or [''])[0]


def utvalg(n):
    g = godkjente()
    ut, hus = [], 0
    for i in ([FORST] if FORST in g else []) + [i for i in g if i != FORST]:
        b = [os.path.join(HER, 'sv-alle', '%s-%s.jpg' % (i, bilde_del(fa))) for fa in g[i]['fasader']
             if any(e.get('form') == 'vindu' for e in fa.get('elementer', []))]
        b = [x for x in dict.fromkeys(b) if os.path.exists(x)]
        if b:
            ut += b
            hus += 1
        if hus >= n:
            break
    print(' '.join(ut))


def maal():
    sys.path.insert(0, G)
    sys.path.insert(0, os.path.join(G, 'verktoy'))
    import husark_maal as M
    kam = {}
    for f in glob.glob(os.path.join(HER, 'sv-alle', 'hent-*.json')):
        kam.update(json.load(open(f)))
    skudd = {(s['id'], s['del_']): s for s in json.load(open(os.path.join(HER, 'skudd-alle.json')))}
    hus = {}
    for f in sorted(glob.glob(os.path.join(HER, 'bokser', '*.json'))):
        navn = os.path.basename(f)[:-5]
        id_, del_ = navn.rsplit('-', 1)
        d, k, F = json.load(open(f)).get('skjema'), kam.get(navn), skudd.get((id_, del_))
        if not (isinstance(d, dict) and k and F and F.get('a') and F.get('b')):   # skudd uten veggpunkter hoppes over, stopper ikke resten
            continue
        L = math.hypot(F['b'][0] - F['a'][0], F['b'][1] - F['a'][1])

        def uz(x, y):
            try:
                u, z, t = M.til_fasade(k, F, x / 1000.0 * W, y / 1000.0 * H)
                return (u, z) if t > 0 else None
            except Exception:
                return None

        def hj(p):
            r = uz(p[0], p[1]) if isinstance(p, list) and len(p) == 2 else None
            return r[0] if r else None

        u0, u1 = hj(d.get('hjorne_venstre')), hj(d.get('hjorne_hoyre'))
        s, o, kal = 1.0, 0.0, 'ingen'
        KAL = os.environ.get('KAL', 'ingen')
        if KAL == 'ingen':
            pass
        elif u0 is not None and u1 is not None and 0.6 < L / max(u1 - u0, 0.01) < 1.6:
            s, o, kal = L / (u1 - u0), u0, 'begge'
        elif KAL == 'alle' and u0 is not None and abs(u0) < 4:
            o, kal = u0, 'venstre'
        elif KAL == 'alle' and u1 is not None and abs(u1 - L) < 4:
            o, kal = u1 - L, 'hoyre'
        el = []
        for b in d.get('bokser') or []:
            try:
                y0, x0, y1, x1 = [float(v) for v in b['boks']]
            except Exception:
                continue
            p, q = uz(x0, y0), uz(x1, y1)
            if not p or not q:
                continue
            ua, ub = sorted(((p[0] - o) * s, (q[0] - o) * s))
            u = (ua + ub) / 2
            if u < -0.3 or u > L + 0.3:
                continue                                   # utenfor veggen = nabohus
            el.append({'form': b.get('form') or 'vindu', 'type': b.get('type'), 'etasje': b.get('etasje'), 'u': round(u, 2),
                       'z': round(max(min(p[1], q[1]), 0), 2), 'b': round(ub - ua, 2), 'h': round(abs(p[1] - q[1]), 2)})
        lest_n = len(d.get('bokser') or [])
        trygg = bool(el) and len(el) >= 0.7 * lest_n      # under 70 % av boksene på veggen = feil vegg eller feil standpunkt
        if not trygg:
            el = []
        hus.setdefault(id_, {'id': id_, 'fasader': []})['fasader'].append({
            'vegg': F['vegg'], 'bilde': del_, 'vender': F.get('vender'), 'L': round(L, 2), 'kalibrert': kal, 'skala': round(s, 3),
            'lest': len(d.get('bokser') or []), 'trygg': trygg, 'elementer': sorted(rydd(el), key=lambda e: (e['etasje'] or 0, e['u']))})
    os.makedirs(os.path.join(HER, 'maalt'), exist_ok=True)
    for id_, h in hus.items():
        json.dump(h, open(os.path.join(HER, 'maalt', id_ + '.json'), 'w'), ensure_ascii=False, indent=1)
    print('målt', len(hus), 'hus')


def rydd(el):
    """Slår sammen dobbeltlesinger, og retter bredder som stikker ut (bokser kuttet av bildekanten eller sett på skrå)."""
    ut = []
    for e in sorted(el, key=lambda e: (e['form'], e['etasje'] or 0, e['u'])):
        f = ut[-1] if ut else None
        if f and f['form'] == e['form'] and (f['etasje'] or 0) == (e['etasje'] or 0) and abs(f['u'] - e['u']) < 0.5 * max(min(f['b'], e['b']), 0.6):
            if e['h'] * e['b'] > f['h'] * f['b']:
                ut[-1] = e
            continue
        ut.append(e)
    for etg in set(e['etasje'] or 0 for e in ut):
        v = [e for e in ut if e['form'] == 'vindu' and (e['etasje'] or 0) == etg and e.get('type') not in ('butikk', 'stort')]
        if len(v) >= 3:
            m = statistics.median(e['b'] for e in v)
            for e in v:
                if e['b'] > 1.6 * m:
                    e['b'] = round(m, 2)
    return ut


def test(vis=14):
    g = godkjente()
    rader = []
    for f in sorted(glob.glob(os.path.join(HER, 'maalt', '*.json'))):
        m = json.load(open(f))
        h = g.get(m['id'])
        if not h:
            continue
        for fa in h['fasader']:
            fas = [e for e in fa.get('elementer', []) if e.get('form') == 'vindu' and isinstance(e.get('u'), (int, float))]
            mf = next((x for x in m['fasader'] if x['bilde'] == bilde_del(fa)), None)
            if not fas or not mf:
                continue
            lest = [e for e in mf['elementer'] if e['form'] == 'vindu']
            d = [min(abs(e['u'] - v['u']) for v in lest) for e in fas] if lest else []
            med = round(statistics.median(d), 2) if d else None
            ok = bool(lest) and abs(len(lest) - len(fas)) <= 1 and med <= 0.6
            bf = round(statistics.median([e.get('b', 0) for e in fas]), 2)
            bl = round(statistics.median([e['b'] for e in lest]), 2) if lest else None
            rader.append((m['id'], mf['bilde'], len(fas), len(lest), med, bf, bl, mf['kalibrert'], mf['skala'], ok))
    rader.sort(key=lambda r: (r[0] != FORST, r[0]))
    for r in rader[:int(vis)]:
        print('%s %s | fasit %d lest %d | avvik %s m | bredde %s/%s | %s %s | %s' % (r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], 'OK' if r[9] else 'FEIL'))
    av = [r[4] for r in rader if r[4] is not None]
    print('FASADER', len(rader), '| BESTÅTT', sum(r[9] for r in rader), '| likt antall', sum(r[2] == r[3] for r in rader),
          '| median avvik', round(statistics.median(av), 2) if av else None)


if __name__ == '__main__':
    k = sys.argv[1] if len(sys.argv) > 1 else ''
    if k == 'utvalg':
        utvalg(int(sys.argv[2]) if len(sys.argv) > 2 else 12)
    elif k == 'maal':
        maal()
    elif k == 'test':
        test(sys.argv[2] if len(sys.argv) > 2 else 14)
    else:
        print(__doc__)
