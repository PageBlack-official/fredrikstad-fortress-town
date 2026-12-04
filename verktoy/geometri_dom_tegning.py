"""omriss_dom inn i arkets tegning (PAG-1970 GEOMETRI 1, CEO 27.11 15:09, vei A).

verktoy/omriss_dom.py måler omrisset fra DOM 2015 − DTM 2015 (ortofoto 2024 som kontroll) og skriver geometri_dom, deler[]
(felt_kilder.deler «omriss_dom …») og omriss_dom_flytt i husarket. Et hus som ikke er godkjent, tegnes nøyaktig som arkets
`tegning` (datalag.bygg_fra_arkene, regel 52). Derfor skrives geometrien INN i tegningen her, ved `husregister_ark.py --tegning`:
  - tegning.bygg  = hovedkroppen: flyttet etter omriss_dom_flytt (bare der ortofoto 2024 bekrefter), omrisset minus delene
                    (type hus og bort), taket lagt om til de nye veggene (samme mønehøyde), åpningene på en flyttet vegg følger veggen.
  - tegning.deler = delene av type hus som egne bygg «<id>~<n>» (datalag.husark_deler). Vinduer som havner over delens takfot i
                    DOM, tas av veggen og logges med grunn; de flyttes ikke (ingen lest fasade viser hvor de står).
  - Nye vegger på hovedkroppen (ikke på det gamle omrisset) og veggene på delene er ikke sett i noen kilde: «ikke sett» etter
    TEGN USETT (bygg.vegger_ikke_sett og deler[].felt_kilder.vegger). Det finnes ingen vinduer på dem.
  - tegning.geometri_dom = loggen med kilde per felt (dom2015 / dtm2015 / ortofoto2024).
Ingen koordinater tegnes for hånd. Fasader, farger og takarker følger fortsatt godkjenningen.
"""
import os, sys, math, json

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROT not in sys.path:
    sys.path.insert(0, ROT)
import datalag  # noqa: E402

FOLG_TOL = 0.25     # en åpning følger veggen når forskyvningen står vinkelrett på den (± 25 % av avstanden)


def dom_ark(a):
    """(deler fra omriss_dom, flytt) for et ark, eller (None, None) når arket ikke har geometri fra omriss_dom."""
    if not a.get('geometri_dom'):
        return None, None
    deler = list(a.get('deler') or []) if str((a.get('felt_kilder') or {}).get('deler', '')).startswith('omriss_dom') else []
    F = a.get('omriss_dom_flytt')
    if not deler and not F:
        return None, None
    return deler, F


def _flytt(x, dx, dy):
    sh = lambda q: [round(q[0] + dx, 2), round(q[1] + dy, 2)]
    x['p'] = [sh(q) for q in x['p']]
    for k in ('vind', 'piper', 'arker', 'tk', 'ph'):
        if x.get(k) and isinstance(x[k][0], (list, tuple)):
            x[k] = [sh(w) + list(w[2:]) for w in x[k]]
    if x.get('r'):
        x['r'] = sh(x['r']) + list(x['r'][2:])
    for k in ('tak2', 'gavl2'):
        x[k] = [[[round(q[0] + dx, 2), round(q[1] + dy, 2)] + list(q[2:]) for q in f] for f in x.get(k) or []]


def _az(nx, ny):
    return round(math.degrees(math.atan2(nx, ny))) % 360


def nye_vegger(P0, P1, min_l=1.0):
    """Veggene i P1 som ikke står på det gamle omrisset P0 (midtpunktet over 0,3 m fra P0): [(retning ut, lengde)]."""
    from shapely.geometry import Point
    from shapely.geometry.polygon import orient
    cs = list(orient(P1, 1.0).exterior.coords)
    ut = []
    for k in range(len(cs) - 1):
        (xa, ya), (xb, yb) = cs[k], cs[k + 1]
        L = math.hypot(xb - xa, yb - ya)
        if L < min_l:
            continue
        if P0.exterior.distance(Point((xa + xb) / 2, (ya + yb) / 2)) <= 0.3:
            continue
        ux, uy = (xb - xa) / L, (yb - ya) / L
        ut.append((_az(uy, -ux), round(L, 1)))     # moturs ring: normalen ut er (uy, -ux)
    return ut


def legg_i_tegning(id_, x, a, A=None):
    """x = tegningens bygg (kjeden uten arkene). Gir (bygg, deler, logg) med omriss_dom lagt inn, eller (x, [], None)."""
    from shapely.geometry import Polygon, Point
    deler_ark, F = dom_ark(a)
    if deler_ark is None:
        return x, [], None
    # en hjørnebit under hovedtaket (PAG-1977, deler[].under_hovedtaket) tegnes bare når arket er godkjent: hovedtaket i tegningen er
    # kjedens tak klippet til hovedkroppen, så biten ville gitt et hull i taket
    deler_ark = [d for d in deler_ark if not d.get('under_hovedtaket')]
    x = json.loads(json.dumps(x))
    G = a['geometri_dom']
    verkt = G.get('verktoy') or 'verktoy/omriss_dom.py'
    logg = dict(fil=f'kilder/husark/{id_}.json', verktoy=verkt, av='verktoy/geometri_dom_tegning.py (husregister_ark.py --tegning)',
                kilder=dict(omriss='dom2015−dtm2015 (høyde over terreng > 1,8 m, takkropper fra planfit, kanten kalibrert mot de godkjente arkene)',
                            flytt='dom2015 (veggkantene) + ortofoto2024 (kantstyrken langs veggene må ikke falle)',
                            deler='dom2015−dtm2015 (egen takkropp: takfot p25 av kantrutene + 0,4, møne p90, takform planfit)',
                            terreng='dtm2015 (kartets bakke er allerede DTM, bakke.json 2 m; per vegg i arkets geometri_dom.terreng)'),
                areal_for=round(Polygon(x['p']).buffer(0).area, 1))
    bygg_merke = dict(fil=logg['fil'])
    if F:
        dx, dy = float(F['dx']), float(F['dy'])
        _flytt(x, dx, dy)
        logg['flytt'] = dict(dx=dx, dy=dy, kilde=F.get('kilde'), orto_kant_for=F.get('orto_kant_for'), orto_kant_etter=F.get('orto_kant_etter'))
        bygg_merke['flytt'] = [dx, dy]
    P0 = Polygon(x['p']).buffer(0)
    x0 = json.loads(json.dumps(x))     # etter flytting, før delene (til omnøklingen av kantnummer)
    deler_bygg, vinduer_ut, ikke_sett = [], [], {}
    if deler_ark:
        aa = dict(a, deler=deler_ark, id=id_)
        p1 = datalag.husark_hovedkropp(x, aa)
        P1 = Polygon(p1).buffer(0)
        if x.get('tak2'):
            x['tak2'], x['gavl2'], x['th'] = _tak_til_omriss(x, P0, P1)
            x['sk'] = None
        x['p'] = p1
        E1 = P1.exterior
        flyttet, ut_ = 0, 0
        hold = []
        delene = [Polygon(d['omriss']).buffer(0) for d in deler_ark if d.get('type', 'hus') == 'hus']
        for w in x.get('vind') or []:
            pt = Point(w[0], w[1]); d0 = E1.distance(pt)
            if d0 <= 0.3 or any(D.exterior.distance(pt) <= 0.6 for D in delene):
                hold.append(w); continue
            q = E1.interpolate(E1.project(pt)); ox, oy = q.x - w[0], q.y - w[1]
            if len(w) > 4 and abs(ox * w[3] + oy * w[4]) <= FOLG_TOL * d0:
                hold.append([round(q.x, 2), round(q.y, 2)] + list(w[2:])); flyttet += 1
            else:
                ut_ += 1
        x['vind'] = hold
        for k in ('arker', 'piper'):
            if x.get(k):
                inne = [w for w in x[k] if P1.buffer(0.05).contains(Point(w[0], w[1]))]
                if len(inne) < len(x[k]):
                    logg[f'{k}_ut'] = len(x[k]) - len(inne)
                x[k] = inne
        logg.update(areal_etter=round(P1.area, 1), apninger_fulgte_veggen=flyttet, apninger_uten_vegg=ut_)
        kilde = f"geometri_dom kilder/husark/{id_}.json ({verkt}, dom2015−dtm2015, arket ikke godkjent)"
        # delenes vegger: ingen kilde viser dem (delen er en takkropp i DOM, ingen lest fasade)
        dk = []
        for d in deler_ark:
            d = json.loads(json.dumps(d))
            if d.get('type', 'hus') == 'hus':
                fk = d.setdefault('felt_kilder', {})
                fk.setdefault('vegger', 'ikke sett (TEGN USETT): delen er en egen takkropp i dom2015−dtm2015; ingen lest fasade viser veggene')
            dk.append(d)
        for y in datalag.husark_deler(x, dict(aa, deler=dk), id_, kilde):
            for k in ('fasade_kilde', 'vegg_kilde', 'tak_kilde', 'farge_kilde', 'vegg_aar', 'tak_aar'):
                if x.get(k) is not None:
                    y[k] = x[k]
            # vinduer over delens takfot i DOM: tas av veggen og logges (de flyttes ikke uten en lest fasade)
            hold_d = []
            for v in y.get('vind') or []:
                topp = v[2] + v[8] / 2
                if v[9] != 3 and topp > y['h'] - 0.1:
                    vinduer_ut.append(dict(del_=y['id'], vindu=v[:3] + [v[9]], type={0: 'vindu', 1: 'dør', 2: 'port'}.get(v[9], v[9]),
                                           grunn=f"dom2015 takfot {y['h']:.1f} m < vinduets topp {topp:.2f} m"))
                else:
                    hold_d.append(v)
            y['vind'] = hold_d
            y['husdel']['geometri_dom'] = True
            y['geometri_dom'] = True
            deler_bygg.append(y)
        logg['deler'] = [dict(type=d.get('type', 'hus'), navn=d.get('navn'), areal=round(Polygon(d['omriss']).buffer(0).area, 1),
                              takfot=d.get('takfot'), mone=d.get('mone'), form=(d.get('takform') or {}).get('form')) for d in deler_ark]
        for y in deler_bygg:
            ikke_sett[y['id']] = 'alle vegger uten vinduer (deler[].felt_kilder.vegger)'
        nv = nye_vegger(P0, P1)
        if nv:
            x['vegger_ikke_sett'] = ('ikke sett (TEGN USETT): nye vegger fra omriss_dom (dom2015−dtm2015), ingen kilde viser dem: '
                                     + ', '.join(f'{a_}° ({L:.1f} m)'.replace('.', ',') for a_, L in nv))
            ikke_sett[id_] = x['vegger_ikke_sett']
        bygg_merke['deler'] = True
    if A is not None and (x.get('fasade_tegning') or x.get('fasade_rett')) and deler_ark:
        logg['kantnummer'] = _nokle_om(x, x0, deler_bygg, A)
    logg['vinduer_ut'] = vinduer_ut
    logg['vegger_ikke_sett'] = ikke_sett
    if a.get('geometri_kutt') and deler_ark:
        # PAG-1976: delene er kuttet langs linjer fra data (geometri_kutt); utfylling-v39 på veggene som ble deler, følger delen
        # (datalag.utfylling_deler), så en lest, ikke godkjent vegg ikke blir blank av kuttet
        bygg_merke['utfylling_deler'] = True
    x['geometri_dom'] = bygg_merke
    return x, deler_bygg, logg


def _tak_til_omriss(x, P0, P1):
    """Tegningens tak (tak2 = flater med t over takfoten, th skalerer til meter) lagt over et nytt omriss P1: planene leses fra
    flatene, hver plan forskyves så den står på samme vegg (minste t langs omrisset er den samme som i P0), og taket klippes
    til P1 med laveste plan (som tak_enkel.tak_hus). Mønehøyden i meter beholdes. Gir (tak2, gavl2, th)."""
    import sys
    if os.path.join(ROT, 'verktoy') not in sys.path:
        sys.path.insert(0, os.path.join(ROT, 'verktoy'))
    import numpy as np
    import takakse, tak_enkel as TE
    from shapely.geometry import LineString
    from shapely.geometry.polygon import orient
    tak2 = x.get('tak2') or []
    pl = takakse._planer(tak2)
    if not pl:
        raise SystemExit(f"geometri_dom {x['id']}: taket i tegningen kan ikke leses som plan (sammensatt), hovedkroppen kan ikke tegnes om")
    c0 = np.array(P0.exterior.coords); c1 = np.array(P1.exterior.coords)
    if any(abs(takakse._t(pl, q[0], q[1]) - q[2]) > takakse.TOL_GJENSKAP for f in tak2 for q in f):
        # sammensatt tak (planene gjenskaper ikke taket som laveste plan, f.eks. knekk/innhakk): hver flate klippes til P1 med sin
        # egen plan, uten forskyvning. Der omrisset er kuttet, står taket med en gavlkant
        return _tak_klipp(x, P1)
    nye = []
    for a, b, c in pl:
        if math.hypot(a, b) < 1e-3:
            nye.append((a, b, c)); continue
        m0 = (c0[:, 0] * a + c0[:, 1] * b + c).min(); m1 = (c1[:, 0] * a + c1[:, 1] * b + c).min()
        nye.append((a, b, c - (m1 - m0)))
    B_ = P1.envelope.buffer(30)
    tk = lambda p, X, Y: max(0.0, p[0] * X + p[1] * Y + p[2])
    biter = []
    for j, (a, b, c) in enumerate(nye):
        C_ = B_
        for k, (a2, b2, c2) in enumerate(nye):
            if k == j:
                continue
            C_ = C_.intersection(TE._halvplan(a2 - a, b2 - b, c2 - c, B_, streng=(k < j)))
            if C_.is_empty:
                break
        C_ = C_.intersection(P1)
        for g_ in getattr(C_, 'geoms', [C_]):
            if g_.geom_type == 'Polygon' and g_.area > 0.02:
                biter.append((g_, (a, b, c)))
    if not biter:
        raise SystemExit(f"geometri_dom {x['id']}: taket over hovedkroppen ble tomt")
    t2 = []
    for g_, p in biter:
        for e in TE._enkle(orient(g_, 1.0)):
            t2.append([[round(float(X), 2), round(float(Y), 2), round(tk(p, X, Y), 3)] for X, Y in list(e.exterior.coords)[:-1]])
    g2 = []
    for R in [P1.exterior] + list(P1.interiors):
        cs = list(R.coords)
        for k in range(len(cs) - 1):
            seg = LineString([cs[k], cs[k + 1]])
            if seg.length < 0.05:
                continue
            for g_, p in biter:
                S = seg.intersection(g_.buffer(1e-4))
                for s_ in getattr(S, 'geoms', [S]):
                    if s_.geom_type != 'LineString' or s_.length < 0.05:
                        continue
                    (xa, ya), (xb, yb) = s_.coords[0], s_.coords[-1]
                    ta, tb = tk(p, xa, ya), tk(p, xb, yb)
                    if ta < 0.02 and tb < 0.02:
                        continue
                    g2.append([[round(xa, 2), round(ya, 2), round(ta, 3)], [round(xb, 2), round(yb, 2), round(tb, 3)]])
    gammel = max(q[2] for f in tak2 for q in f); ny = max(q[2] for f in t2 for q in f) or 1.0
    return t2, g2, round((x.get('th') or 1.0) * gammel / ny, 3)


def _tak_klipp(x, P1):
    import numpy as np
    from shapely.geometry import Polygon, LineString
    from shapely.geometry.polygon import orient
    import tak_enkel as TE
    biter = []
    for f in x.get('tak2') or []:
        q = np.array(f, float)
        if len(q) < 3:
            continue
        s, *_ = np.linalg.lstsq(np.c_[q[:, 0], q[:, 1], np.ones(len(q))], q[:, 2], rcond=None)
        C_ = Polygon(q[:, :2]).buffer(0).intersection(P1)
        for g_ in getattr(C_, 'geoms', [C_]):
            if g_.geom_type == 'Polygon' and g_.area > 0.02:
                biter.append((g_, s))
    if not biter:
        raise SystemExit(f"geometri_dom {x['id']}: taket over hovedkroppen ble tomt")
    tk = lambda p, X, Y: max(0.0, p[0] * X + p[1] * Y + p[2])
    t2 = [[[round(float(X), 2), round(float(Y), 2), round(tk(p, X, Y), 3)] for X, Y in list(e.exterior.coords)[:-1]]
          for g_, p in biter for e in TE._enkle(orient(g_, 1.0))]
    g2 = []
    cs = list(P1.exterior.coords)
    for k in range(len(cs) - 1):
        seg = LineString([cs[k], cs[k + 1]])
        for g_, p in biter:
            S = seg.intersection(g_.buffer(1e-4))
            for s_ in getattr(S, 'geoms', [S]):
                if s_.geom_type != 'LineString' or s_.length < 0.05:
                    continue
                (xa, ya), (xb, yb) = s_.coords[0], s_.coords[-1]
                ta, tb = tk(p, xa, ya), tk(p, xb, yb)
                if ta < 0.02 and tb < 0.02:
                    continue
                g2.append([[round(xa, 2), round(ya, 2), round(ta, 3)], [round(xb, 2), round(yb, 2), round(tb, 3)]])
    return t2, g2, x.get('th')




def _nokle_om(x, x0, deler_bygg, A):
    """fasade_tegning (nøklet på kant k i x['p']) og fasade_rett (indeks i vegger.vegger(slaa_sammen=True)) følger geometrien: den nye
    kanten/veggen som ligger på samme linje (parallell, ≤ 0,3 m fra den gamle) og overlapper mest. Uten treff tas nøkkelen ut og logges."""
    import numpy as np
    import vegger as VG
    logg = {}

    def kanter(p):
        P = np.array(p, float)
        return [(P[k], P[(k + 1) % len(P)]) for k in range(len(P))]

    def match(a0, c0, kand):
        L0 = float(np.linalg.norm(c0 - a0))
        if L0 < 1e-6:
            return None
        u0 = (c0 - a0) / L0; n0 = np.array([u0[1], -u0[0]])
        best, bo = None, 0.0
        for j, (a1, c1) in enumerate(kand):
            L1 = float(np.linalg.norm(c1 - a1))
            if L1 < 1e-6 or abs(float(((c1 - a1) / L1) @ u0)) < 0.98:
                continue
            m = (a1 + c1) / 2
            if abs(float((m - a0) @ n0)) > 0.3:
                continue
            t = sorted([float((a1 - a0) @ u0), float((c1 - a0) @ u0)])
            o = min(L0, t[1]) - max(0.0, t[0])
            if o > bo + 1e-6:
                best, bo = j, o
        return best

    if x.get('fasade_tegning'):
        K0, K1 = kanter(x0['p']), kanter(x['p'])
        ny, borte = {}, []
        for k, info in x['fasade_tegning'].items():
            k = int(k)
            j = match(*K0[k], K1) if k < len(K0) else None
            if j is None:
                borte.append(k)
            else:
                ny[str(j)] = info
        x['fasade_tegning'] = ny
        til_del = {}
        for k in list(borte):
            for y in deler_bygg:
                j = match(*K0[k], kanter(y['p']))
                if j is not None:
                    y.setdefault('fasade_tegning', {})[str(j)] = x0['fasade_tegning'][str(k)]
                    til_del[str(k)] = [y['id'], j]; borte.remove(k); break
        logg['fasade_tegning'] = dict(fra_til={str(k): j for k, j in ((int(k), match(*K0[int(k)], K1)) for k in x0['fasade_tegning']) if j is not None},
                                      til_del=til_del, borte=borte)
    if x.get('fasade_rett'):
        omg0 = VG.Omgivelser(A['bygg'], A['veier'], A['gardsrom'])
        b1 = [b for b in A['bygg'] if b['id'] != x['id']] + [x] + list(deler_bygg)
        omg1 = VG.Omgivelser(b1, A['veier'], A['gardsrom'])
        W0 = VG.vegger(x0, omg0, slaa_sammen=True); W1 = VG.vegger(x, omg1, slaa_sammen=True)
        K1 = [(np.array(w['a'], float), np.array(w['a'], float) + np.array(w['u'], float) * w['L']) for w in W1]
        ny, borte, ft = [], [], {}
        for wi in x['fasade_rett']:
            if wi >= len(W0):
                borte.append(wi); continue
            w = W0[wi]; a0 = np.array(w['a'], float)
            j = match(a0, a0 + np.array(w['u'], float) * w['L'], K1)
            if j is None:
                borte.append(wi)
            else:
                ny.append(j); ft[str(wi)] = j
        x['fasade_rett'] = sorted(set(ny))
        til_del = {}
        for wi in list(borte):
            if wi >= len(W0):
                continue
            w = W0[wi]; a0 = np.array(w['a'], float)
            for y in deler_bygg:
                Wy = VG.vegger(y, omg1, slaa_sammen=True)
                j = match(a0, a0 + np.array(w['u'], float) * w['L'],
                          [(np.array(v['a'], float), np.array(v['a'], float) + np.array(v['u'], float) * v['L']) for v in Wy])
                if j is not None:
                    y['fasade_rett'] = sorted(set((y.get('fasade_rett') or []) + [j]))
                    til_del[str(wi)] = [y['id'], j]; borte.remove(wi); break
        logg['fasade_rett'] = dict(fra_til=ft, til_del=til_del, borte=borte)
    return logg
