"""Takaksen (Vegar 26.11 00:49: «Hustak er delvis skråstilte … ikke symmetriske med lister og vinduer»).

Mønet og takfoten skal følge husets hovedfasade (den lengste veggen, tak_enkel.hovedretning), ikke gjennomsnittet av alle kantene.
Takene i arkenes tegning og i rettelsene er bygd med den gamle retningen og ligger lagret som flater (tak2). Her leses flatene
tilbake til planene de er laget av (t = avstand inn fra takfoten, én plan per takflate), og hver plan legges om til den nye
rammen med samme form: samme side, samme innrykk (halvvalm, ender inne) og samme helning. Så klippes taket til omrisset igjen,
som tak_enkel.tak_hus gjør.

Huset tas bare når planene gjenskaper det gamle taket (største avvik under 5 cm). Sammensatte tak med flere kropper over hverandre
(vinkel, knekk, atrium) står som før og telles i rapporten. Ingen rettelser per hus: én regel for alle."""
import math
import numpy as np
from shapely.geometry import Polygon, LineString
from shapely.geometry.polygon import orient
import tak_enkel as TE

TOL_RETNING = math.radians(0.3)   # mindre dreining enn dette: taket står
TOL_GJENSKAP = 0.05               # m: planene må gjenskape det gamle taket så nøyaktig


def _gammel_retning(P):
    c = np.array(P.exterior.coords); e = np.diff(c, axis=0); L = np.hypot(e[:, 0], e[:, 1])
    a = np.arctan2(e[:, 1], e[:, 0]) % (math.pi / 2)
    return (np.angle((L * np.exp(4j * a)).sum()) / 4) % (math.pi / 2)


def _planer(tak2):
    """Planene t = a*x + b*y + c fra flatene (verden), slått sammen der de er like."""
    pl = []
    for f in tak2:
        q = np.array(f, float)
        if len(q) < 3:
            continue
        A = np.c_[q[:, 0], q[:, 1], np.ones(len(q))]
        s, *_ = np.linalg.lstsq(A, q[:, 2], rcond=None)
        if np.abs(A @ s - q[:, 2]).max() > 0.03:
            return None
        if not any(abs(s[0] - p[0]) < 0.02 and abs(s[1] - p[1]) < 0.02 and abs(s[2] - p[2]) < 0.15 for p in pl):
            pl.append(s)
    return pl


def _t(pl, x, y):
    return max(0.0, min(a * x + b * y + c for a, b, c in pl))


def rett(x):
    """Gir (tak2, gavl2, grader dreid) eller (None, None, grunn)."""
    tak2 = x.get('tak2') or []
    if not tak2 or (x.get('takform') or '').startswith(('vinkel', 'knekk', 'atrium', 'flatt')) or x.get('_knekk'):
        return None, None, 'form'
    P = Polygon(x['p']).buffer(0)
    if P.geom_type != 'Polygon' or P.area < 4:
        return None, None, 'omriss'
    pl = _planer(tak2)
    if not pl or len(pl) > 5:
        return None, None, 'planer'
    # gjenskaper planene det gamle taket?
    for f in tak2:
        for q in f:
            if abs(_t(pl, q[0], q[1]) - q[2]) > TOL_GJENSKAP:
                return None, None, 'sammensatt'
    hel = [p for p in pl if math.hypot(p[0], p[1]) > 1e-3]
    if not hel:
        return None, None, 'flatt'
    # gammel ramme fra planenes fallretning (taket ble bygd i den), ny fra hovedfasaden
    z = sum(np.exp(4j * (math.atan2(p[1], p[0]) % (math.pi / 2))) * math.hypot(p[0], p[1]) for p in hel)
    th0 = (np.angle(z) / 4) % (math.pi / 2)
    th1 = TE.hovedretning(P)
    d = (th1 - th0 + math.pi / 4) % (math.pi / 2) - math.pi / 4
    if abs(d) < TOL_RETNING:
        return None, None, 'rett'
    c0 = np.array(P.exterior.coords)
    L0 = TE.til_lokal(c0, th0); L1 = TE.til_lokal(c0, th1)
    b0 = (L0[:, 0].min(), L0[:, 0].max(), L0[:, 1].min(), L0[:, 1].max())
    b1 = (L1[:, 0].min(), L1[:, 0].max(), L1[:, 1].min(), L1[:, 1].max())
    nye = []
    for a, b, c in pl:
        g = math.hypot(a, b)
        if g < 1e-3:
            nye.append((0.0, 0.0, c)); continue
        # planen i gammel lokal ramme: t = A*u + B*v + C, fallretningen langs ±u eller ±v
        ux, uy = math.cos(th0), math.sin(th0)
        A = a * ux + b * uy; B = -a * uy + b * ux
        o = np.array(TE.fra_lokal(np.array([[0.0, 0.0]]), th0))[0]
        C = a * o[0] + b * o[1] + c
        if abs(A) >= abs(B):
            s = 1.0 if A > 0 else -1.0; null = -C / A
            kant0 = b0[0] if s > 0 else b0[1]; kant1 = b1[0] if s > 0 else b1[1]
            u_null = kant1 + (null - kant0)
            An, Bn, Cn = s * g, 0.0, -s * g * u_null
        else:
            s = 1.0 if B > 0 else -1.0; null = -C / B
            kant0 = b0[2] if s > 0 else b0[3]; kant1 = b1[2] if s > 0 else b1[3]
            v_null = kant1 + (null - kant0)
            An, Bn, Cn = 0.0, s * g, -s * g * v_null
        nye.append((An, Bn, Cn))
    # klipp til omrisset i ny lokal ramme (som tak_enkel.tak_hus)
    Lp = Polygon(L1).buffer(0)
    B_ = Lp.envelope.buffer(30)
    tk = lambda p, uv: max(0.0, p[0] * uv[0] + p[1] * uv[1] + p[2])
    biter = []
    for j, (a, b, c) in enumerate(nye):
        C_ = B_
        for k, (a2, b2, c2) in enumerate(nye):
            if k == j: continue
            # gammel=True: takaksen regnes som før PAG-1987 (rettingen i _halvplan gjorde Cicignongt. 7 flat her; ikke prøvd videre)
            C_ = C_.intersection(TE._halvplan(a2 - a, b2 - b, c2 - c, B_, streng=(k < j), gammel=True))
            if C_.is_empty: break
        C_ = C_.intersection(Lp)
        for g_ in getattr(C_, 'geoms', [C_]):
            if g_.geom_type == 'Polygon' and g_.area > 0.02:
                biter.append((g_, (a, b, c)))
    if not biter:
        return None, None, 'tomt'
    t2 = []
    for g_, p in biter:
        for e in TE._enkle(orient(g_, 1.0)):
            cs = np.array(e.exterior.coords)[:-1]
            xy = TE.fra_lokal(cs, th1)
            t2.append([[round(float(X), 2), round(float(Y), 2), round(tk(p, uv), 3)] for (X, Y), uv in zip(xy, cs)])
    g2 = []
    for R in [Lp.exterior] + list(Lp.interiors):
        c_ = np.array(R.coords)
        for k in range(len(c_) - 1):
            seg = LineString([c_[k], c_[k + 1]])
            if seg.length < 0.05: continue
            for g_, p in biter:
                S = seg.intersection(g_.buffer(1e-4))
                for s_ in getattr(S, 'geoms', [S]):
                    if s_.geom_type != 'LineString' or s_.length < 0.05: continue
                    pa, pb = np.array(s_.coords[0]), np.array(s_.coords[-1])
                    ta, tb = tk(p, pa), tk(p, pb)
                    if ta < 0.02 and tb < 0.02: continue
                    (xa, ya), (xb, yb) = TE.fra_lokal(np.array([pa, pb]), th1)
                    g2.append([[round(float(xa), 2), round(float(ya), 2), round(ta, 3)], [round(float(xb), 2), round(float(yb), 2), round(tb, 3)]])
    # samme mønehøyde som før (th skalerer t til meter)
    gammel = max(q[2] for f in tak2 for q in f); ny = max(q[2] for f in t2 for q in f) or 1.0
    x['th'] = round((x.get('th') or 1.0) * gammel / ny, 3)
    return t2, g2, round(math.degrees(d), 2)


def rett_alle(data, hopp_over=()):
    rapport = dict(dreid=[], sto=0, grunner={})
    for x in data.get('bygg') or []:
        if x.get('id') in hopp_over or x.get('type') == 'husdel' or x.get('skjul'):
            continue
        try:
            t2, g2, r = rett(x)
        except Exception as e:  # noqa
            t2, g2, r = None, None, 'feil ' + str(e)[:40]
        if t2:
            x['tak2'], x['gavl2'] = t2, g2
            x['takakse'] = r
            rapport['dreid'].append((x['id'], r))
        else:
            rapport['grunner'][r] = rapport['grunner'].get(r, 0) + 1
    data['_takakse'] = rapport
    return data
