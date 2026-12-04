#!/usr/bin/env python3
"""Måling fra bokser, versjon 2 (30.11 kveld): Gemini peker ut hvert vindu i bildet (bokser/<id>-<del>.json), og hver boks
legges på den veggen i husets omriss (slik kartet har det, datalag.alle) som strålen fra kameraet faktisk treffer.
Treffer strålen ingen vegg på huset som vender mot kameraet, hører boksen til et nabohus og kastes.
  maal.py utvalg N   -> bildestier for de N første godkjente husene med bilde (Bullgården først)
  maal.py maal       -> maalt/<id>.json for alt som ligger i bokser/
  maal.py test [n]   -> sammenligner maalt/ med godkjente husark (fasit), per fasade og samlet
Kjøres med ~/sot-maskin/py/bin/python (trenger datalag). u = meter fra veggens venstre hjørne sett utenfra, z = underkant over bakken."""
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
    # jevn rad (Vegar 01.12): vinduer av samme slag i samme etasje på samme vegg får samme bredde, høyde og høyde over bakken
    grupper = {}
    for e in ut:
        if e['form'] == 'vindu' and e.get('type') in (None, 'vanlig', 'lite', 'bue'):
            grupper.setdefault((e['etasje'] or 0, e.get('type') or 'vanlig'), []).append(e)
    for v in grupper.values():
        if len(v) >= 2:
            b, h, z = (round(statistics.median(e[k] for e in v), 2) for k in ('b', 'h', 'z'))
            for e in v:
                e['b'], e['h'], e['z'] = b, h, z
    # dører har faste mål: enkel 1,0 x 2,1, dobbel 1,5 x 2,3, og står på bakken (trappa løfter dem i bygget)
    for e in ut:
        if e['form'] == 'dor':
            e['b'], e['h'], e['z'] = (1.5, 2.3, 0.0) if e['b'] >= 1.35 else (1.0, 2.1, 0.0)
    return ut


def kanter(p, cam):
    """Veggene i omrisset som vender mot kameraet: (j, a, b, L, v0, hoyre)."""
    n = len(p)
    areal = sum(p[i][0] * p[(i + 1) % n][1] - p[(i + 1) % n][0] * p[i][1] for i in range(n))
    ut = []
    for j in range(n):
        a, b = p[j], p[(j + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        if L < 0.8:
            continue
        nx, ny = (dy / L, -dx / L) if areal > 0 else (-dy / L, dx / L)      # utover
        if (cam[0] - a[0]) * nx + (cam[1] - a[1]) * ny < 0.2:
            continue                                                        # vender bort fra kameraet
        hx, hy = -ny, nx
        v0 = a if a[0] * hx + a[1] * hy < b[0] * hx + b[1] * hy else b
        ut.append((j, a, b, L, v0, (hx, hy)))
    return ut


VINKEL = float(os.environ.get('VINKEL', '65'))     # grader fra veggens normal; skråere enn dette gir for store og feilplasserte mål


def trapper_i_bildet(M, k, K, cam, navn):
    """Trapper Gemini har pekt ut (trapper/<navn>.json): overkanten av boksen er øverste trinn ved veggen -> (vegg, element)."""
    f = os.path.join(HER, 'trapper', navn + '.json')
    if not os.path.exists(f):
        return []
    d = json.load(open(f)).get('skjema')
    ut = []
    for t in (d.get('trapper') if isinstance(d, dict) else None) or []:
        try:
            y0, x0, y1, x1 = [float(v) for v in t['boks']]
        except Exception:
            continue
        best = None
        for (j, a, bb, L, v0, hoyre) in K:
            try:
                p = M.til_fasade(k, {'a': a, 'b': bb}, x0 / 1000.0 * W, y0 / 1000.0 * H)
                q = M.til_fasade(k, {'a': a, 'b': bb}, x1 / 1000.0 * W, y0 / 1000.0 * H)
            except Exception:
                continue
            if p[2] <= 0 or q[2] <= 0:
                continue
            ua, ub = sorted((p[0], q[0]))
            u = (ua + ub) / 2
            if u < -0.15 or u > L + 0.15:
                continue
            wx, wy = v0[0] + hoyre[0] * u, v0[1] + hoyre[1] * u
            vinkel = math.degrees(math.acos(min(1.0, abs((wx - cam[0]) * hoyre[1] - (wy - cam[1]) * hoyre[0]) / max(math.hypot(wx - cam[0], wy - cam[1]), 0.01))))
            tt = (p[2] + q[2]) / 2
            if vinkel <= VINKEL and (best is None or tt < best[0]):
                trinn = t.get('trinn') if isinstance(t.get('trinn'), int) and 0 < t.get('trinn') < 15 else None
                zt = round(min(trinn, 6) * 0.17, 2) if trinn else 0.34      # målt overkant spriker (0 eller over 1 m); trinnene er talt i fotoet
                best = (tt, j, {'form': 'trapp', 'type': t.get('materiale') or 'ukjent', 'etasje': 0, 'u': round(u, 2), 'z': zt,
                                'b': round(ub - ua, 2), 'h': zt, 'trinn': trinn, 'materiale': t.get('materiale') or 'ukjent',
                                'til': t.get('til'), 'x': round(wx, 2), 'y': round(wy, 2), 'vinkel': round(vinkel)})
        if best and 0.4 <= best[2]['b'] <= 6 and best[2]['z'] <= 2.5:
            ut.append((best[1], best[2]))
    return ut


BAKKE_STD = float(os.environ.get('BAKKE', '0.8'))   # målt median: til_fasade gir z så mye for høyt når bakken ved veggen ikke er lest


def bakke_z(M, k, K, d):
    """Bakken ved veggens fot i dette bildet, fra hjørnepunktene Gemini satte nede ved bakken (y-en er god, x-en brukes ikke til u)."""
    kand = []
    for pkt in (d.get('hjorne_venstre'), d.get('hjorne_hoyre')):
        if not (isinstance(pkt, list) and len(pkt) == 2):
            continue
        best = None
        for (j, a, bb, L, v0, hoyre) in K:
            try:
                r = M.til_fasade(k, {'a': a, 'b': bb}, float(pkt[0]) / 1000.0 * W, float(pkt[1]) / 1000.0 * H)
            except Exception:
                continue
            if r[2] > 0 and -1.5 <= r[0] <= L + 1.5 and (best is None or r[2] < best[0]):
                best = (r[2], r[1])
        if best and -1.5 <= best[1] <= 2.5:
            kand.append(best[1])
    return statistics.median(kand) if kand else None


def kolliderer(kand, eksisterende):
    u1 = float(kand['u'])
    b1 = float(kand.get('b') or 0.0)
    z1 = float(kand.get('z') or 0.0)
    h1 = float(kand.get('h') or 0.0)
    for e in eksisterende:
        u2 = float(e['u'])
        b2 = float(e.get('b') or 0.0)
        if abs(u1 - u2) >= (b1 + b2) / 2.0 + 0.3:
            continue
        if kand.get('form') == 'trapp' or e.get('form') == 'trapp':
            if kand.get('form') == 'trapp' and e.get('form') == 'trapp':
                return True
            continue
        z2 = float(e.get('z') or 0.0)
        h2 = float(e.get('h') or 0.0)
        if min(z1 + h1, z2 + h2) > max(z1, z2):
            return True
    return False


def maal():
    sys.path.insert(0, G)
    sys.path.insert(0, os.path.join(G, 'verktoy'))
    import datalag
    import husark_maal as M
    bygg = {x['id']: x for x in datalag.alle()['bygg'] if isinstance(x, dict) and x.get('id')}
    kam = {}
    for f in glob.glob(os.path.join(HER, 'sv-alle', 'hent-*.json')):
        kam.update(json.load(open(f)))
    hus = {}
    for f in sorted(glob.glob(os.path.join(HER, 'bokser', '*.json'))):
        navn = os.path.basename(f)[:-5]
        id_, del_ = navn.rsplit('-', 1)
        try:
            d, k, x = json.load(open(f)).get('skjema'), kam.get(navn), bygg.get(id_)
            if not (isinstance(d, dict) and k and x and len(x.get('p') or []) >= 3):
                continue
            cam = datalag.til_modell(k['lon'], k['lat'])
            K = kanter(x['p'], cam)
            bokser = d.get('bokser') or []
            treff = {}
            skraa = 0
            for b in bokser:
                try:
                    y0, x0, y1, x1 = [float(v) for v in b['boks']]
                except Exception:
                    continue
                best = None
                for (j, a, bb, L, v0, hoyre) in K:
                    try:
                        p = M.til_fasade(k, {'a': a, 'b': bb}, x0 / 1000.0 * W, y0 / 1000.0 * H)
                        q = M.til_fasade(k, {'a': a, 'b': bb}, x1 / 1000.0 * W, y1 / 1000.0 * H)
                    except Exception:
                        continue
                    if p[2] <= 0 or q[2] <= 0:
                        continue
                    ua, ub = sorted((p[0], q[0]))
                    u = (ua + ub) / 2
                    if u < -0.15 or u > L + 0.15:
                        continue
                    t = (p[2] + q[2]) / 2
                    wx, wy = v0[0] + hoyre[0] * u, v0[1] + hoyre[1] * u
                    vinkel = math.degrees(math.acos(min(1.0, abs((wx - cam[0]) * hoyre[1] - (wy - cam[1]) * hoyre[0]) / max(math.hypot(wx - cam[0], wy - cam[1]), 0.01))))
                    if best is None or t < best[0]:
                        best = (t, j, {'vinkel': round(vinkel), 'form': b.get('form') or 'vindu', 'type': b.get('type'), 'etasje': b.get('etasje'), 'u': round(u, 2),
                                       'z': round(max(min(p[1], q[1]), 0), 2), 'b': round(ub - ua, 2), 'h': round(abs(p[1] - q[1]), 2),
                                       'x': round(v0[0] + hoyre[0] * u, 2), 'y': round(v0[1] + hoyre[1] * u, 2)})
                if best and best[2]['vinkel'] > VINKEL:
                    skraa += 1
                elif best:
                    treff.setdefault(best[1], []).append(best[2])
            n_treff = sum(len(v) for v in treff.values()) + skraa
            trapper = trapper_i_bildet(M, k, K, cam, navn)
            zg = None if os.environ.get('BAKKE_KILDE', 'std') == 'std' else bakke_z(M, k, K, d)
            if zg is None and os.environ.get('BAKKE_KILDE', 'std') != 'std':
                dz_ = [e['z'] for el in treff.values() for e in el if e['form'] in ('dor', 'port')]
                zg = min(dz_) if dz_ and min(dz_) <= 1.8 else None
            zg = BAKKE_STD if zg is None else zg
            for e in [e for el in treff.values() for e in el]:
                e['z'] = round(max(e['z'] - zg, 0), 2)
            trygg = n_treff >= 1 and n_treff >= 0.5 * len(bokser)        # under halvparten på huset = feil standpunkt
            h = hus.setdefault(id_, {'id': id_, 'kandidater': {}, 'trapper': {}, 'bilder': {}})
            h['bilder'][del_] = {'bokser': len(bokser), 'traff': n_treff, 'skraa': skraa, 'bakke': round(zg, 2), 'trygg': trygg}
            if trygg:
                for j, el in treff.items():
                    h['kandidater'].setdefault(j, []).append((del_, el))
                for j, t in trapper:
                    h['trapper'].setdefault(j, []).append((del_, t))
        except Exception as e:
            print('FEIL', navn, str(e)[:120])
    os.makedirs(os.path.join(HER, 'maalt'), exist_ok=True)
    for f in glob.glob(os.path.join(HER, 'maalt', '*.json')):
        os.remove(f)
    nf = ne = n_fyll_vegger = n_fyll_el = 0
    for id_, h in hus.items():
        p = bygg[id_]['p']
        fas = []
        for j in sorted(set(h['kandidater']) | set(h['trapper'])):
            kand = h['kandidater'].get(j) or [('', [])]
            vinner_bilde, vinner_el = max(kand, key=lambda c: len(c[1]))
            trapp_per_bilde = {}
            for b_del, t_el in h['trapper'].get(j, []):
                trapp_per_bilde.setdefault(b_del, []).append(t_el)
            bilde_elementer = {}
            for b_del, b_el in kand:
                bilde_elementer.setdefault(b_del, []).extend(b_el)
            for b_del, t_list in trapp_per_bilde.items():
                bilde_elementer.setdefault(b_del, []).extend(t_list)
            alle_bilder = sorted(
                bilde_elementer.keys(),
                key=lambda bd: (-len(bilde_elementer[bd]), 0 if bd == vinner_bilde else 1, bd),
            )
            samlet = list(vinner_el) + list(trapp_per_bilde.get(vinner_bilde, []))
            fyll = []
            for b_del in alle_bilder:
                if b_del == vinner_bilde:
                    continue
                tatt = 0
                for ek in bilde_elementer[b_del]:
                    if ek.get('form') != 'trapp' and FYLL_IDER is not None and id_ not in FYLL_IDER:
                        continue
                    if not kolliderer(ek, samlet):
                        samlet.append(ek)
                        tatt += 1
                if tatt > 0:
                    fyll.append([b_del, tatt])
            if fyll:
                n_fyll_vegger += 1
                n_fyll_el += sum(ant for _, ant in fyll)
            el = rydd(samlet)
            a, b = p[j], p[(j + 1) % len(p)]
            fas.append({'vegg': j, 'a': a, 'b': b, 'L': round(math.hypot(b[0] - a[0], b[1] - a[1]), 2), 'bilde': vinner_bilde, 'fyll': fyll, 'trygg': True,
                        'elementer': sorted(el, key=lambda e: (e['etasje'] or 0, e['u']))})
            nf += 1
            ne += len(el)
        json.dump({'id': id_, 'fasader': fas, 'bilder': h['bilder']}, open(os.path.join(HER, 'maalt', id_ + '.json'), 'w'), ensure_ascii=False, indent=1)
    bil = [b for h in hus.values() for b in h['bilder'].values()]
    print('målt', len(hus), 'hus |', nf, 'vegger |', ne, 'elementer | bilder', len(bil), 'trygge', sum(b['trygg'] for b in bil))
    print('FYLL: %d vegger fikk elementer fra flere bilder, %d elementer fylt inn.' % (n_fyll_vegger, n_fyll_el))


DZ, DH, DB = [], [], []


_FI = os.environ.get('FYLL_IDER') or (open(os.path.join(HER, 'fyll-ider.txt')).read() if os.path.exists(os.path.join(HER, 'fyll-ider.txt')) else '')
FYLL_IDER = set(x for x in _FI.replace(',', ' ').split() if x) or None   # fyll fra flere bilder bare i gata det jobbes med (sees i kontrollarket før publisering); FYLL_IDER=alle i miljøet gir None-oppførsel ikke, bruk tom tving-ider.txt for alle
SG = []


def test(vis=14):
    g = godkjente()
    rader = []
    for f in sorted(glob.glob(os.path.join(HER, 'maalt', '*.json'))):
        m = json.load(open(f))
        h = g.get(m['id'])
        if not h:
            continue
        pkt = [e for fa in m['fasader'] for e in fa['elementer'] if e['form'] == 'vindu']
        for fa in h['fasader']:
            fas = [e for e in fa.get('elementer', []) if e.get('form') == 'vindu' and isinstance(e.get('u'), (int, float))]
            v, hh = fa.get('venstre'), fa.get('hoyre')
            if not fas or not v or not hh or bilde_del(fa) not in m.get('bilder', {}):
                continue
            Lh = math.hypot(hh[0] - v[0], hh[1] - v[1])
            ex, ey = (hh[0] - v[0]) / Lh, (hh[1] - v[1]) / Lh
            lest = []
            for e in pkt:
                u = (e['x'] - v[0]) * ex + (e['y'] - v[1]) * ey
                avst = abs((e['x'] - v[0]) * -ey + (e['y'] - v[1]) * ex)
                if avst <= 0.8 and -0.5 <= u <= Lh + 0.5:
                    lest.append((u, e['z'] + e['h'] / 2, e['h'], e['b']))
            for e in fas if lest else []:
                t = min(lest, key=lambda t: abs(e['u'] - t[0]) + 0.5 * abs((e.get('z') or 0) - t[1]))
                if abs(e['u'] - t[0]) <= 0.8 and all(isinstance(e.get(k), (int, float)) for k in ('z', 'h', 'b')):
                    DZ.append(abs(e['z'] - t[1])); DH.append(abs(e['h'] - t[2])); DB.append(abs(e['b'] - t[3])); SG.append((t[3], e['b'], t[2], e['h']))
            lest = [t[0] for t in lest]
            d = [min(abs(e['u'] - u) for u in lest) for e in fas] if lest else []
            med = round(statistics.median(d), 2) if d else None
            ok = bool(lest) and abs(len(lest) - len(fas)) <= 1 and med <= 0.6
            rader.append((m['id'], bilde_del(fa), len(fas), len(lest), med, ok))
    rader.sort(key=lambda r: (r[0] != FORST, r[0]))
    for r in rader[:int(vis)]:
        print('%s %s | fasit %d lest %d | avvik %s m | %s' % (r[0], r[1], r[2], r[3], r[4], 'OK' if r[5] else 'FEIL'))
    av = [r[4] for r in rader if r[4] is not None]
    print('FASADER', len(rader), '| BESTÅTT', sum(r[5] for r in rader), '| likt antall', sum(r[2] == r[3] for r in rader),
          '| innenfor 1', sum(abs(r[2] - r[3]) <= 1 for r in rader), '| median avvik', round(statistics.median(av), 2) if av else None)
    if SG:
        md = statistics.median
        print('SIGNERT par %d | bredde lest %.2f fasit %.2f diff %.2f forhold %.2f | hoyde lest %.2f fasit %.2f diff %.2f forhold %.2f' % (
            len(SG), md([x[0] for x in SG]), md([x[1] for x in SG]), md([x[0] - x[1] for x in SG]), md([x[0] / x[1] for x in SG if x[1]]),
            md([x[2] for x in SG]), md([x[3] for x in SG]), md([x[2] - x[3] for x in SG]), md([x[2] / x[3] for x in SG if x[3]])))
    if DZ:
        print('HØYDE over bakken: median avvik', round(statistics.median(DZ), 2), 'm | vindushøyde', round(statistics.median(DH), 2), 'm | bredde', round(statistics.median(DB), 2), 'm | par', len(DZ))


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
