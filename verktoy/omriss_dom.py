#!/usr/bin/env python3
"""Omriss og terreng målt i høydemodellen (PAG-1970 GEOMETRI 1, Vegars dom 26.11 00:55: «geometri er deterministisk: skript som
måler, ikke agent som gjetter»).

Kilder (kilde per felt i resultatet):
  dom2015       Kartverket NHM DOM 1 m (rapport/hoyder/kilder/dom1_25832.tif, CC BY 4.0)
  dtm2015       Kartverket NHM DTM 1 m (rapport/hoyder/kilder/dtm1_25832.tif, CC BY 4.0), forskyvningen fra rapport/hoyder/tall.json
  ortofoto2024  kilder/ortofoto-2024 (bare kontroll: kantstyrke langs veggene, før/etter-bilde)

Metode per hus (omrisset etter rettelsene, datalag.alle()):
  1. Maske: DOM − DTM > TERSKEL (1,8 m) i 1 m-rutene innenfor omrisset + 3 m. Ruter inne i et annet omriss (naboen) tas ut, med
     mindre de også ligger i husets eget. Ruter med ruhet (|Laplace| > RUH m) utenfor omrisset regnes som trekroner og tas ut.
  2. Takkropper: ruter i masken bindes sammen når høydeforskjellen til naboruta er under SPRANG (1,2 m). En vegg mellom to
     kropper (lav takfot mot høy vegg) gir et sprang over det; et takfall i én kropp (≤ 45° = 1 m per rute) gjør ikke det.
     Kropper under MIN_KROPP ruter slås inn i naboen med nærmest høyde. Per kropp: areal, takfot (p25 av kantrutene + 0,4,
     DOM leser kanten lavt, GAMLEBYEN PAG-1747/1755), møne (p90), form fra planfit (flatt / pult med høy side / sal).
  3. Deling: to eller flere kropper inne i omrisset (≥ MIN_DEL m² hver) med takfot som skiller seg ≥ 1,0 m eller med bakke
     mellom seg → deler[] (type hus). Kuttlinja er en rett linje (minste kvadrater) gjennom grensa mellom kroppene i omrisset.
     Største kropp beholder id-en.
  4. Kant per vegg: profil DOM − DTM langs normalen (−3…+3 m, 0,25 m) hvert 0,5 m langs veggen; kanten er der profilen faller
     under halve takfoten. d = kant − vegg (positiv = DOM-kanten står utenfor omrisset). Kalibrert på godkjente husark
     (--kalibrer): medianen D0 (takutstikk + 1 m-uskarphet) trekkes fra. |d − D0| > TOL → veggen står feil. Vegger der taket
     fortsetter forbi +3 m (nabotak) kan ikke måles.
     Krymping: en del av omrisset uten DOM over TERSKEL (≥ 3 m², ≥ 1 m bred, ved kanten) → deler[] type bort.
     Forskyving/vekst (DOM-kroppen går ≥ TOL utenfor en fri vegg) kan ikke uttrykkes i husarket uten nytt omriss: står i
     kan_ikke med tallene.
  5. Terreng per vegg: DTM 0,5–2,0 m ut fra veggen, median/min/maks i kartets høyde (moh − 7,0, som data/bakke.json), og
     spennet langs huset. Sokkel/terrasse: DOM − DTM 0,3–1,8 m i et bånd 0,5–3 m ut fra veggen (flate over bakken i DOM).

Det som ikke kan avgjøres fra DOM/DTM, står i kan_ikke med grunn (for lite, under terskelen, trekroner, nabotak).

    python3 verktoy/omriss_dom.py --kalibrer            -> D0 fra godkjente husark (skrives i kilder/husregister/omriss_dom.json)
    python3 verktoy/omriss_dom.py <id …> [--skriv]      -> måling (+ geometri_dom, deler[] og terreng skrevet inn i husarket)
    python3 verktoy/omriss_dom.py <id …> --bilde <mappe> -> ortofoto 2024 med gammelt omriss, DOM-kropper og nytt omriss
"""
import importlib.util, json, math, os, sys
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box, MultiPolygon
from shapely.ops import unary_union, split
from shapely.strtree import STRtree

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT, 'verktoy'))
import datalag  # noqa: E402

HD = os.path.join(ROT, 'rapport', 'hoyder')
UT = os.path.join(ROT, 'kilder', 'husregister', 'omriss_dom.json')
TERSKEL, SPRANG, RUH, MIN_KROPP, MIN_DEL, TOL, REF = 1.8, 1.2, 2.5, 4, 6.0, 0.7, 7.0
VERSJON = 'omriss_dom 1 (PAG-1970)'


def _hent():
    spec = importlib.util.spec_from_file_location('hent', os.path.join(HD, 'hent.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


class Hoyde:
    """DOM og DTM i 1 m-ruter. Modellmeter <-> ruter via UTM + forskyvningen i tall.json (samme som tak_dom.py)."""
    def __init__(self):
        self.h = _hent()
        self.dom, self.gt = self.h.les(os.path.join(HD, 'kilder', 'dom1_25832.tif'))
        self.dtm, gt2 = self.h.les(os.path.join(HD, 'kilder', 'dtm1_25832.tif'))
        assert self.dom.shape == self.dtm.shape and tuple(self.gt) == tuple(gt2)
        self.ndh = self.dom - self.dtm
        self.SH = np.array(json.load(open(os.path.join(HD, 'tall.json')))['forskyvning'], float)

    def utm(self, p):
        return self.h.til_utm(np.asarray(p, float)) + self.SH

    def modell(self, E, N):
        return self.h.til_modell(np.asarray(E) - self.SH[0], np.asarray(N) - self.SH[1])

    def _bil(self, a, E, N):
        x0, y1, dx, dy = self.gt; H, W = a.shape
        fc = (np.asarray(E) - x0) / dx - 0.5; fr = (y1 - np.asarray(N)) / dy - 0.5
        c = np.floor(fc).astype(int); r = np.floor(fr).astype(int)
        ok = (c >= 0) & (c < W - 1) & (r >= 0) & (r < H - 1)
        out = np.full(np.shape(fc), np.nan)
        c, r, tx, ty = c[ok], r[ok], (fc - np.floor(fc))[ok], (fr - np.floor(fr))[ok]
        out[ok] = (a[r, c] * (1 - tx) + a[r, c + 1] * tx) * (1 - ty) + (a[r + 1, c] * (1 - tx) + a[r + 1, c + 1] * tx) * ty
        return out

    def ndh_m(self, P):   # P: (n, 2) modellmeter
        U = self.utm(P); return self._bil(self.ndh, U[..., 0], U[..., 1])

    def dtm_m(self, P):
        U = self.utm(P); return self._bil(self.dtm, U[..., 0], U[..., 1])

    def ruter(self, poly_m, buf):
        """1 m-rutene (rad, kol) med senter innenfor poly_m.buffer(buf), og sentrene i modellmeter."""
        G = poly_m.buffer(buf)
        U = self.utm(np.array(G.exterior.coords))
        x0, y1, dx, dy = self.gt
        c0, c1 = int((U[:, 0].min() - x0) / dx) - 1, int((U[:, 0].max() - x0) / dx) + 2
        r0, r1 = int((y1 - U[:, 1].max()) / dy) - 1, int((y1 - U[:, 1].min()) / dy) + 2
        R, C = np.mgrid[r0:r1, c0:c1]
        E = x0 + (C + 0.5) * dx; N = y1 - (R + 0.5) * dy
        mx, my = self.modell(E.ravel(), N.ravel())
        return R, C, np.c_[mx, my].reshape(R.shape + (2,))


def _kanter(p):
    """Veggene i omrisset (rette strekninger, samlet når de går i samme retning innen 8°)."""
    P = [tuple(q) for q in p]
    n = len(P); seg = []
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        if math.hypot(b[0] - a[0], b[1] - a[1]) > 0.05:
            seg.append([a, b])
    ut = []
    for s in seg:
        if ut:
            a, b = ut[-1]; c, d = s
            v1 = math.atan2(b[1] - a[1], b[0] - a[0]); v2 = math.atan2(d[1] - c[1], d[0] - c[0])
            if abs((v1 - v2 + math.pi) % (2 * math.pi) - math.pi) < math.radians(8):
                ut[-1] = [a, d]; continue
        ut.append(s)
    if len(ut) > 2:
        a, b = ut[-1]; c, d = ut[0]
        v1 = math.atan2(b[1] - a[1], b[0] - a[0]); v2 = math.atan2(d[1] - c[1], d[0] - c[0])
        if abs((v1 - v2 + math.pi) % (2 * math.pi) - math.pi) < math.radians(8):
            ut[0] = [a, d]; ut.pop()
    return ut


def _normal_ut(a, b, Pm):
    ex, ey = b[0] - a[0], b[1] - a[1]; L = math.hypot(ex, ey); ex, ey = ex / L, ey / L
    nx, ny = ey, -ex
    m = ((a[0] + b[0]) / 2 + nx * 0.2, (a[1] + b[1]) / 2 + ny * 0.2)
    if Pm.contains(Point(m)):
        nx, ny = -nx, -ny
    return (ex, ey), (nx, ny), L


def _retn(nx, ny):
    g = (math.degrees(math.atan2(nx, ny)) + 360) % 360    # kompass: 0 = N (modellens y er nord)
    return round(g), ['N', 'NØ', 'Ø', 'SØ', 'S', 'SV', 'V', 'NV'][int((g + 22.5) // 45) % 8]


def _poly_av_ruter(XY, sel):
    """Union av 1 m-ruter (i modellmeter, rutene er nesten akseparallelle i UTM; modellen er dreid lite) -> polygon."""
    pts = XY[sel]
    if not len(pts):
        return None
    U = unary_union([Point(q).buffer(0.71, cap_style=3) for q in pts])
    return U.buffer(0.15).buffer(-0.15)


def _planfit(xy, z):
    A = np.c_[xy, np.ones(len(xy))]
    k, *_ = np.linalg.lstsq(A, z, rcond=None)
    r = z - A @ k
    return k, float(np.sqrt(np.mean(r ** 2)))


def _form(xy, z, Pm):
    """flatt / pult / sal fra planfit over kroppens ruter. Valm/halvvalm skilles ikke her (tak_dom.py, skråfoto)."""
    if len(z) < 6:
        return dict(form=None, rms=9.0, grunn='for få ruter til planfit')
    span = float(np.percentile(z, 95) - np.percentile(z, 5))
    k, r1 = _planfit(xy, z)
    hell = math.hypot(k[0], k[1])
    if span < 0.6:
        return dict(form='flatt', rms=round(r1, 2), span=round(span, 2))
    # to plan delt langs lengdeaksen (mønet midt i kroppen)
    R = list(Pm.minimum_rotated_rectangle.exterior.coords)[:4]
    l1 = math.hypot(R[1][0] - R[0][0], R[1][1] - R[0][1]); l2 = math.hypot(R[2][0] - R[1][0], R[2][1] - R[1][1])
    a, b = (R[0], R[1]) if l1 >= l2 else (R[1], R[2])
    ex, ey = (b[0] - a[0]) / max(l1, l2), (b[1] - a[1]) / max(l1, l2)
    c = np.array(Pm.centroid.coords[0])
    t = (xy - c) @ np.array([-ey, ex])
    r2 = None
    if (t > 0.5).sum() >= 3 and (t < -0.5).sum() >= 3:
        k1, q1 = _planfit(xy[t > 0], z[t > 0]); k2, q2 = _planfit(xy[t <= 0], z[t <= 0])
        r2 = math.sqrt((q1 ** 2 * (t > 0).sum() + q2 ** 2 * (t <= 0).sum()) / len(t))
    if r2 is not None and r2 < r1 * 0.7 and r1 > 0.25:
        return dict(form='sal', rms=round(r2, 2), rms_ett_plan=round(r1, 2), rms_to_plan=round(r2, 2), mone_langs_xy=[[round(float(c[0] - ex * 3), 2), round(float(c[1] - ey * 3), 2)], [round(float(c[0] + ex * 3), 2), round(float(c[1] + ey * 3), 2)]])
    if hell > 0.12:
        return dict(form='pult', rms=round(r1, 2), fall=round(float(hell), 2), hoy_mot=[round(float(k[0] / hell), 3), round(float(k[1] / hell), 3)])
    return dict(form=None, rms=round(min(r1, r2 or 9), 2), grunn=f'uavgjort (ett plan rms {r1:.2f}, to plan {r2})')


def _kropper(M2, nd, XY, TOLP=0.35):
    """(punkter (rad, kol), kroppnummer per punkt). Takflater: regionvekst med planfit (avvik < TOLP), så sammenslåing."""
    pts = np.argwhere(M2); n = len(pts)
    if not n:
        return pts, np.array([], int)
    idx = -np.ones(M2.shape, int)
    for i, (r, c) in enumerate(pts):
        idx[r, c] = i
    xy = np.array([XY[r, c] for r, c in pts]); z = np.array([nd[r, c] for r, c in pts])
    nb = []
    for r, c in pts:
        q = []
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                rr, cc = r + dr, c + dc
                if (dr or dc) and 0 <= rr < M2.shape[0] and 0 <= cc < M2.shape[1] and idx[rr, cc] >= 0:
                    q.append(idx[rr, cc])
        nb.append(q)
    res = np.full(n, 9.0)
    for i in range(n):
        J = [i] + nb[i]
        if len(J) >= 6:
            res[i] = _planfit(xy[J], z[J])[1]
    flate = -np.ones(n, int); plan = []
    for s0 in np.argsort(res):
        if flate[s0] >= 0 or res[s0] > 0.5:
            continue
        J = [s0] + [j for j in nb[s0] if flate[j] < 0]
        k, _ = _planfit(xy[J], z[J]); fl = len(plan); medl = [s0]; flate[s0] = fl; kø = list(nb[s0]); neste = 6
        while kø:
            j = kø.pop()
            if flate[j] >= 0:
                continue
            if abs(z[j] - (k[0] * xy[j, 0] + k[1] * xy[j, 1] + k[2])) < TOLP:
                flate[j] = fl; medl.append(j); kø += [q for q in nb[j] if flate[q] < 0]
                if len(medl) >= neste:
                    k, _ = _planfit(xy[medl], z[medl]); neste = int(len(medl) * 1.4) + 1
        if len(medl) < 3:
            flate[medl] = -1
            continue
        plan.append(_planfit(xy[medl], z[medl])[0])
    # rester: til nabotflaten som passer best (innen 0,8 m), ellers egne små
    for _ in range(4):
        for i in np.where(flate < 0)[0]:
            best = None
            for j in nb[i]:
                if flate[j] >= 0:
                    k = plan[flate[j]]; e = abs(z[i] - (k[0] * xy[i, 0] + k[1] * xy[i, 1] + k[2]))
                    if best is None or e < best[0]:
                        best = (e, flate[j])
            if best and best[0] < 0.8:
                flate[i] = best[1]
    for i in np.where(flate < 0)[0]:     # ruter som ikke passer i noen flate (kanter, trær): nærmeste høyde blant naboene
        best = None
        for j in nb[i]:
            if flate[j] >= 0 and (best is None or abs(z[i] - z[j]) < best[0]):
                best = (abs(z[i] - z[j]), flate[j])
        if best and best[0] < SPRANG:
            flate[i] = best[1]
    # flater -> kropper: grensa mellom to flater; sprang = median |plan_a − plan_b| i grensepunktene
    par = list(range(len(plan)))

    def f(i):
        while par[i] != i:
            par[i] = par[par[i]]; i = par[i]
        return i
    grense = {}
    for i in range(n):
        for j in nb[i]:
            a, b = flate[i], flate[j]
            if a >= 0 and b >= 0 and a < b:
                grense.setdefault((a, b), []).append((xy[i] + xy[j]) / 2)
    for (a, b), G in grense.items():
        if len(G) < 2:
            continue
        G = np.array(G); ka, kb = plan[a], plan[b]
        dz = np.abs((ka[0] - kb[0]) * G[:, 0] + (ka[1] - kb[1]) * G[:, 1] + ka[2] - kb[2])
        if np.median(dz) < SPRANG * 0.6:
            par[f(a)] = f(b)
    rot = np.array([f(q) if q >= 0 else -1 for q in flate])
    keep = rot >= 0
    return pts[keep], rot[keep]


def _hoy_side(Pm, mot):
    """Veggen i delens omriss som den høye siden står mot (pult): kanten med normal nærmest fallretningen oppover."""
    best = None
    for a, b in _kanter([list(q) for q in list(Pm.exterior.coords)[:-1]]):
        (ex, ey), (nx, ny), L = _normal_ut(a, b, Pm)
        s = nx * mot[0] + ny * mot[1]
        if L > 1.0 and (best is None or s > best[0]):
            best = (s, a, b)
    return dict(a=[round(best[1][0], 2), round(best[1][1], 2)], b=[round(best[2][0], 2), round(best[2][1], 2)]) if best else None


def _kutt(Pm, A, B):
    """Rett kuttlinje mellom to kropper (punktmengder A og B): grensepunktene (rute i A med nabo i B) gir linja (PCA)."""
    from scipy.spatial import cKDTree
    tb = cKDTree(B); d, j = tb.query(A)
    gr = np.r_[(A[d < 1.6] + B[j[d < 1.6]]) / 2]
    if len(gr) < 2:
        # bakke mellom: midtnormalen mellom de nærmeste punktene
        i = int(np.argmin(d)); m = (A[i] + B[j[i]]) / 2; v = B[j[i]] - A[i]; v = np.array([-v[1], v[0]])
    else:
        m = gr.mean(0); U, S, Vt = np.linalg.svd(gr - m); v = Vt[0]
        if S[0] < 1e-6:
            v = np.array([-(B.mean(0) - A.mean(0))[1], (B.mean(0) - A.mean(0))[0]])
    v = v / np.linalg.norm(v); L = 200
    return LineString([tuple(m - v * L), tuple(m + v * L)])


def maal(x, HO, nabo, KAL=None, traer=(), lest=()):
    KAL = KAL or {}
    p = x.get('p') or []
    Pm = Polygon(p).buffer(0)
    traer = [t for t in traer if Point(t[0], t[1]).distance(Pm) < 6]
    ut = dict(id=x['id'], areal_for=round(Pm.area, 1), omriss_for=[[round(q[0], 2), round(q[1], 2)] for q in p], kan_ikke=[])
    R, C, XY = HO.ruter(Pm, 3.0)
    H, W = HO.ndh.shape
    ok = (R >= 0) & (R < H) & (C >= 0) & (C < W)
    nd = np.full(R.shape, np.nan); nd[ok] = HO.ndh[R[ok], C[ok]]
    inne = np.array([[Pm.contains(Point(q)) for q in rad] for rad in XY])
    hos_nabo = np.zeros(R.shape, bool)
    for N_ in nabo:
        NP = Polygon(N_['p']).buffer(0)
        if NP.distance(Pm) > 3.5:
            continue
        hos_nabo |= np.array([[NP.buffer(0.3).contains(Point(q)) for q in rad] for rad in XY])
    hos_nabo &= ~inne
    # ruhet (trekroner) i 1 m-rutene
    from scipy import ndimage
    lap = np.abs(ndimage.laplace(np.nan_to_num(nd)))
    M = (nd > TERSKEL) & ~hos_nabo & ~((lap > RUH) & ~inne)
    ut['inne_over_terskel'] = round(float((M & inne).sum()) / max(1, inne.sum()), 2)
    ut['p90_inne'] = round(float(np.nanpercentile(nd[inne], 90)), 2) if inne.any() else None
    if inne.sum() < 4:
        ut['kan_ikke'].append(dict(hva='alt', hvorfor=f'omrisset dekker {int(inne.sum())} 1 m-ruter: for lite for DOM 1 m'))
    if (M & inne).sum() < 3:
        ut['kan_ikke'].append(dict(hva='omriss og kropper', hvorfor=f'DOM − DTM over {TERSKEL} m i {int((M & inne).sum())} av {int(inne.sum())} ruter inne i omrisset (p90 {ut["p90_inne"]}): bygget er for lavt eller for lite for 1 m-rutene'))
        ut['kropper'] = []
    else:
        # sammenhengende takflater som berører omrisset
        lab, n = ndimage.label(M, structure=np.ones((3, 3)))
        beholdt = [k for k in range(1, n + 1) if ((lab == k) & inne).sum() >= 2]
        M2 = np.isin(lab, beholdt)
        # takkropper: takflater (plan) vokst fra de mest plane rutene, så slått sammen til kropper der to flater møtes uten
        # sprang (møne, grat, kilrenne, mansardknekk: flatene gir samme høyde langs grensa). Sprang ≥ SPRANG langs grensa = vegg
        pts, rot = _kropper(M2, nd, XY)
        kropper = []
        for k in sorted(set(rot), key=lambda k: -(rot == k).sum()):
            sel = np.zeros(R.shape, bool); sel[tuple(pts[rot == k].T)] = True
            z = nd[sel]; xy = XY[sel]
            inn_k = sel & inne
            if inn_k.sum() < 2:
                continue
            Pk = _poly_av_ruter(XY, sel)
            # kantruter: ruter i kroppen med minst én 4-nabo utenfor masken
            kant = sel & ~(ndimage.binary_erosion(sel, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]), border_value=0))
            tf = float(np.percentile(nd[kant], 25)) + 0.4 if kant.any() else None
            fo = _form(xy, z, Pk if Pk is not None else Pm)
            if fo.get('form') == 'pult':
                # pult: takfot = lav side, møne = høy side, fra planet langs kroppens kant (0,5 m inn); kantrutene blander høyder
                kk, _ = _planfit(xy, z); Q = Pk.buffer(-0.5)
                Q = Q if (not Q.is_empty and Q.geom_type == 'Polygon') else Pk
                zv = [kk[0] * q[0] + kk[1] * q[1] + kk[2] for q in Q.exterior.coords]
                tf = float(min(zv)); fo['takfot_plan'] = round(tf, 2); fo['mone_plan'] = round(float(max(zv)), 2)
            krone = float(np.mean([any(Point(q).distance(Point(t[0], t[1])) < max(1.0, t[2]) for t in traer) for q in xy])) if traer else 0.0
            ujevn = fo.get('rms', 9) > 0.7 or krone > 0.5
            kropper.append(dict(krone=round(krone, 2), ujevn=bool(ujevn), ruter=int(sel.sum()), ruter_inne=int(inn_k.sum()), andel_inne=round(float(inn_k.sum()) / sel.sum(), 2),
                                areal=round(Pk.area, 1) if Pk is not None else None, takfot=round(tf, 1) if tf else None,
                                mone=round(fo['mone_plan'] if fo.get('form') == 'pult' else float(np.percentile(z, 90)), 1), maks=round(float(z.max()), 1), form=fo,
                                omriss=[[round(q[0], 2), round(q[1], 2)] for q in list((Pk if Pk.geom_type == 'Polygon' else max(Pk.geoms, key=lambda g: g.area)).exterior.coords)[:-1]],
                                _pts=xy))
        ut['kropper'] = kropper
    # ---- veggene: kant i DOM og terreng i DTM
    vegger = []
    tf_hus = max([k['takfot'] for k in ut['kropper'] if k['takfot']] or [x.get('h') or 3.0])
    for a, b in _kanter(p):
        (ex, ey), (nx, ny), L = _normal_ut(a, b, Pm)
        g, kn = _retn(nx, ny)
        v = dict(a=[round(a[0], 2), round(a[1], 2)], b=[round(b[0], 2), round(b[1], 2)], L=round(L, 2), retn=g, mot=kn)
        us = np.arange(0.75, L - 0.74, 0.5) if L > 1.6 else np.array([L / 2])
        ts = np.arange(-3.0, 3.01, 0.25)
        P0 = np.array([[a[0] + ex * u, a[1] + ey * u] for u in us])
        prof = np.array([HO.ndh_m(P0 + np.array([nx, ny]) * t) for t in ts]).T   # (u, t)
        kanter, fortsetter = [], 0
        for i in range(len(us)):
            pr = prof[i]
            inn_ = pr[ts <= 0]
            if np.all(np.isnan(pr)):
                continue
            nivaa = max(TERSKEL, 0.5 * min(tf_hus, np.nanmax(inn_) if len(inn_) else tf_hus))
            if np.nanmax(pr[(ts >= -1.0) & (ts <= 0.5)]) < nivaa:
                continue                       # ingen tak ved veggen her
            if np.all(pr[ts >= 2.5] > nivaa):
                fortsetter += 1; continue      # taket fortsetter ut (nabo/tilbygg)
            # første fall under nivået utover fra innerste punkt over nivået
            j0 = int(np.nanargmax(np.where(ts <= 0.5, pr, -9) > nivaa))
            for j in range(j0, len(ts) - 1):
                if pr[j] >= nivaa > pr[j + 1]:
                    t = ts[j] + (pr[j] - nivaa) / (pr[j] - pr[j + 1]) * (ts[j + 1] - ts[j])
                    kanter.append(t); break
        v['punkter'] = len(us); v['maalt'] = len(kanter); v['tak_fortsetter'] = fortsetter
        if len(kanter) >= max(2, 0.4 * len(us)):
            D0 = KAL.get('D0', 0.0) + KAL.get('sx', 0.0) * math.sin(math.radians(g)) + KAL.get('sy', 0.0) * math.cos(math.radians(g))
            d = float(np.median(kanter)); v['d_dom'] = round(d, 2); v['D0'] = round(D0, 2); v['d'] = round(d - D0, 2); v['n'] = [round(nx, 4), round(ny, 4)]
            v['spredning'] = round(float(np.percentile(kanter, 75) - np.percentile(kanter, 25)), 2)
            v['status'] = 'stemmer' if abs(d - D0) <= TOL else ('omrisset for stort (vegg står innenfor)' if d - D0 < 0 else 'omrisset for lite (DOM går utenfor)')
        elif fortsetter >= 0.5 * len(us):
            v['status'] = 'kan ikke måles: taket fortsetter forbi veggen (nabotak/tilbygg)'
        else:
            v['status'] = f'kan ikke måles: kant funnet i {len(kanter)} av {len(us)} punkter'
        # terreng: DTM 0,5–2,0 m ut, kartets høyde
        Q = np.concatenate([P0 + np.array([nx, ny]) * t for t in (0.5, 1.0, 1.5, 2.0)])
        dt = HO.dtm_m(Q) - REF
        Q2 = np.concatenate([P0 + np.array([nx, ny]) * t for t in (0.5, 1.0, 1.5, 2.0, 2.5, 3.0)])
        sk = HO.ndh_m(Q2)
        if np.isfinite(dt).any():
            v['bakke'] = dict(median=round(float(np.nanmedian(dt)), 2), min=round(float(np.nanmin(dt)), 2), maks=round(float(np.nanmax(dt)), 2), kilde='dtm2015')
            # terrengfall ut fra veggen (terrasse/skråning): DTM langs normalen 0,5–14 m fra midten av veggen
            mid = np.array([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]); tt = np.arange(0.5, 14.01, 0.5)
            pr = HO.dtm_m(mid + np.outer(tt, [nx, ny])) - REF; kp = np.array([_bakke(*(mid + np.array([nx, ny]) * t)) for t in tt])
            if np.isfinite(pr).all():
                fall = pr[0] - pr.min(); j = int(np.argmin(pr))
                if fall >= 1.0 and tt[j] <= 10:
                    i0 = int(np.argmax(pr[0] - pr > 0.15 * fall)); i1 = int(np.argmax(pr[0] - pr > 0.85 * fall))
                    v['terrengfall'] = dict(fall=round(float(fall), 2), fra_m=float(tt[i0]), til_m=float(tt[i1]), kart_fall=round(float(kp[0] - kp.min()), 2),
                                            kilde='dtm2015 (1 m); kart = data/bakke.json (DTM 2 m)',
                                            merknad='bakken foran veggen faller %.1f m mellom %.1f og %.1f m ut; DTM 1 m og kartet (2 m) tegner en skråning, ikke en mur. En terrassemur kan ikke føres i husarket' % (fall, tt[i0], tt[i1]))
            fl = (sk > 0.3) & (sk < TERSKEL)
            v['flate_over_bakke'] = dict(andel=round(float(fl.mean()), 2), median=round(float(np.nanmedian(sk[fl])), 2) if fl.any() else None, kilde='dom2015−dtm2015, 0,5–3 m ut')
        vegger.append(v)
    ut['vegger'] = vegger
    b_ = [v['bakke']['median'] for v in vegger if v.get('bakke')]
    if b_:
        ut['terreng'] = dict(min=min(b_), maks=max(b_), spenn=round(max(b_) - min(b_), 2), kilde='dtm2015',
                             merknad='kartets bakke er DTM (data/bakke.json, 2 m), og src/07 regner bakken foran hver lest fasade fra den; tallene per vegg er DTM 1 m 0,5–2 m ut')
        for v in vegger:
            if v.get('terrengfall'):
                ut['kan_ikke'].append(dict(hva=f'terrasse/skråning mot {v["mot"]}', hvorfor=v['terrengfall']['merknad']))
    # ---- forslag: deler, bort, vekst
    forslag = dict(deler=[], kan_ikke=[])
    K = [k for k in ut['kropper'] if k['areal'] and k['ruter_inne'] >= 2]
    inne_K = [k for k in K if Polygon(k['omriss']).buffer(0).intersection(Pm).area >= MIN_DEL]
    if len(inne_K) >= 2:
        hoved = inne_K[0]
        egne = [hoved]
        for k in inne_K[1:]:
            Kp = Polygon(k['omriss']).buffer(0)
            ytter = Kp.buffer(0.8).intersection(Pm.exterior).length
            if k['ujevn']:
                ut['kan_ikke'].append(dict(hva=f'kropp {k["areal"]} m² ({k["takfot"]}/{k["mone"]})', hvorfor=f'ujevn flate (planfit rms {k["form"].get("rms")} m, andel under trekrone {k["krone"]}): trekrone eller pipe, ikke en takkropp'))
            elif ytter < 2.0:
                ut['kan_ikke'].append(dict(hva=f'kropp {k["areal"]} m² ({k["takfot"]}/{k["mone"]})', hvorfor=f'ligger inne i omrisset ({ytter:.1f} m mot ytterveggen): innergård, takark eller lavere takparti, ikke et eget bygg'))
            elif abs(k['mone'] - hoved['mone']) >= 1.0:     # en lavere/høyere kropp; takark og piper har mønet nær hovedkroppens
                egne.append(k)
            else:
                ut['kan_ikke'].append(dict(hva=f'kropp {k["areal"]} m²', hvorfor=f'eget sprang i DOM, men mønet skiller seg under 1,0 m fra hovedkroppens (takark, pipe eller samme høyde) ({k["takfot"]}/{k["mone"]} mot {hoved["takfot"]}/{hoved["mone"]}): ikke delt'))
        if len(egne) >= 2:
            # hver 0,25 m-prøve i omrisset går til kroppen med nærmeste rute (kroppene som ikke deles, regnes som hovedkroppen)
            from scipy.spatial import cKDTree
            lab = np.concatenate([np.full(len(k['_pts']), egne.index(k) if k in egne else 0) for k in K])
            T = cKDTree(np.concatenate([k['_pts'] for k in K]))
            x0, y0, x1, y1 = Pm.bounds
            G = np.array([(gx, gy) for gx in np.arange(x0 + 0.125, x1, 0.25) for gy in np.arange(y0 + 0.125, y1, 0.25) if Pm.contains(Point(gx, gy))])
            _, j = T.query(G); L_ = lab[j]
            for ki, k in enumerate(egne[1:], 1):
                sel = G[L_ == ki]
                if len(sel) < 16:
                    continue
                U = unary_union([box(q[0] - 0.13, q[1] - 0.13, q[0] + 0.13, q[1] + 0.13) for q in sel]).simplify(0.45).intersection(Pm)
                if U.geom_type != 'Polygon':
                    U = max(getattr(U, 'geoms', [U]), key=lambda g: g.area)
                if U.area < MIN_DEL or U.area > Pm.area - 2.0:
                    ut['kan_ikke'].append(dict(hva=f'kropp {k["areal"]} m²', hvorfor=f'delen blir {U.area:.1f} m² av {Pm.area:.1f}')); continue
                fo = k['form']
                d = dict(navn=f'kropp {ki + 1} i DOM', type='hus', omriss=[[round(q[0], 2), round(q[1], 2)] for q in list(U.exterior.coords)[:-1]],
                         takfot=k['takfot'], mone=max(k['mone'], (k['takfot'] or 0) + 0.3), areal=round(U.area, 1))
                if fo.get('form') == 'flatt':
                    d['takform'] = dict(form='flatt'); d['mone'] = k['takfot']
                elif fo.get('form') == 'pult':
                    d['takform'] = dict(form='pult', hoy_side=_hoy_side(U, fo['hoy_mot']))
                elif fo.get('form') == 'sal':
                    d['takform'] = dict(form='sal', mone_langs_xy=fo['mone_langs_xy'])
                else:
                    d['takform'] = None; d['takform_grunn'] = fo.get('grunn')
                d['felt_kilder'] = dict(omriss='dom2015−dtm2015: egen takkropp (takflatene møtes med sprang ≥ %.1f m), grensa der nærmeste DOM-rute skifter kropp' % (SPRANG * 0.6),
                                        takfot='dom2015−dtm2015: p25 av kantrutene + 0,4', mone='dom2015−dtm2015: p90 av kroppen',
                                        takform='dom2015: planfit (%s)' % json.dumps({q: w for q, w in fo.items() if q != 'mone_langs_xy'}, ensure_ascii=False))
                forslag['deler'].append(d)
    # krymping per vegg: DOM-kanten står ≥ TOL innenfor en vegg uten lest fasade -> stripe langs veggen, type bort
    for v in vegger:
        if not v.get('status', '').startswith('omrisset for stort') or v['L'] < 2.0:
            continue
        A_, B_ = np.array(v['a']), np.array(v['b']); n_ = np.array(v['n']); dd = -v['d']
        las = [f for f in lest if LineString([v['a'], v['b']]).distance(Point((f[0][0] + f[1][0]) / 2, (f[0][1] + f[1][1]) / 2)) < 1.0]
        if las:
            ut['kan_ikke'].append(dict(hva=f'vegg mot {v["mot"]} ({v["retn"]}°, {v["L"]} m)', hvorfor=f'DOM-kanten står {v["d"]:+.2f} m innenfor veggen, men veggen har en lest fasade (målt mot dette omrisset i fotoet): ikke flyttet'))
            continue
        S_ = Polygon([tuple(A_ + n_ * 0.3), tuple(B_ + n_ * 0.3), tuple(B_ - n_ * dd), tuple(A_ - n_ * dd)]).intersection(Pm)
        if S_.is_empty or S_.area < 1.0:
            continue
        S_ = S_ if S_.geom_type == 'Polygon' else max(S_.geoms, key=lambda q: q.area)
        forslag['deler'].append(dict(navn=f'utenfor DOM-kanten mot {v["mot"]}', type='bort', omriss=[[round(q[0], 2), round(q[1], 2)] for q in list(S_.exterior.coords)[:-1]],
                                     areal=round(S_.area, 1), felt_kilder=dict(omriss=f'dom2015−dtm2015: kanten står {dd:.2f} m innenfor veggen mot {v["mot"]} (median av {v["maalt"]} profiler, kalibrert {v["D0"]:+.2f}); stripa tas bort')))
    # krymping: omrisset uten DOM over terskel (ved kanten)
    if ut['kropper']:
        D = unary_union([Polygon(k['omriss']).buffer(0) for k in ut['kropper']]).buffer(0.5)
        rest = Pm.difference(D)
        for g in (rest.geoms if hasattr(rest, 'geoms') else [rest]):
            if g.is_empty or g.area < 3.0:
                continue
            bredde = 2 * g.area / max(g.length, 1e-6)
            if bredde < 1.0:
                continue
            forslag['deler'].append(dict(navn='uten tak i DOM', type='bort', omriss=[[round(q[0], 2), round(q[1], 2)] for q in list(g.exterior.coords)[:-1]],
                                         areal=round(g.area, 1), felt_kilder=dict(omriss=f'dom2015−dtm2015 under {TERSKEL} m i hele biten (bredde {bredde:.1f} m), 0,5 m fra nærmeste takkropp')))
        # vekst: DOM-kroppen utenfor en fri vegg
        for v in vegger:
            if v.get('status', '').startswith('omrisset for lite'):
                forslag['kan_ikke'].append(dict(hva=f'vegg mot {v["mot"]} ({v["retn"]}°, {v["L"]} m)', hvorfor=f'DOM-kanten står {v["d"]:+.2f} m utenfor veggen (etter kalibreringen {v["D0"]:+.2f}), og hele huset er ikke forskjøvet: én vegg kan ikke flyttes ut i husarket (deler[] kan bare ta bort eller dele)'))
    ut['forslag'] = forslag
    if forslag['deler']:
        sum_ = sum(d['areal'] for d in forslag['deler'])
        ut['areal_hovedkropp_etter'] = round(Pm.area - sum_, 1)
    for k in ut['kropper']:
        k.pop('_pts', None)
    ut['fot'] = fot(x['p'], HO)
    return ut


_BK = None


def _bakke(x, y):
    """Kartets bakke (data/bakke.json, DTM 2 m − 7,0), bilineært som src/08."""
    global _BK
    if _BK is None:
        import base64
        b = json.load(open(os.path.join(ROT, 'data', 'bakke.json')))
        h = np.frombuffer(base64.b64decode(b['h']), np.uint8).astype(float).reshape(b['ny'], b['nx']) * b['s'] - b['off']
        _BK = (b, h)
    b, h = _BK
    fx = min(max((x - b['x0']) / b['g'], 0), b['nx'] - 1.001); fy = min(max((y - b['y0']) / b['g'], 0), b['ny'] - 1.001)
    i, j = int(fx), int(fy); tx, ty = fx - i, fy - j
    return (h[j, i] * (1 - tx) + h[j, i + 1] * tx) * (1 - ty) + (h[j + 1, i] * (1 - tx) + h[j + 1, i + 1] * tx) * ty


def fot(p, HO):
    """Husfoten kartet tegner (gateFot i src/07: høyeste bakke langs veggene med vei innenfor 8 m, ellers laveste langs veggen
    nærmest en vei innenfor 20 m, ellers medianen), mot DTM 1 m langs de samme veggene (dtm2015)."""
    A = datalag.les('landskap'); V = []
    for v in A.get('veier', []):
        P = v['p']
        for k in range(1, len(P)):
            a, c = P[k - 1], P[k]; n = max(1, math.ceil(math.hypot(c[0] - a[0], c[1] - a[1]) / 2))
            V += [(a[0] + (c[0] - a[0]) * j / n, a[1] + (c[1] - a[1]) * j / n) for j in range(n + 1)]
    V = np.array(V)
    gate, best, alle_ = -1e9, None, []
    for k in range(len(p)):
        a, c = p[k], p[(k + 1) % len(p)]; L = math.hypot(c[0] - a[0], c[1] - a[1])
        if L < 2.5:
            continue
        m = ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2); d = float(np.min(np.hypot(V[:, 0] - m[0], V[:, 1] - m[1])))
        n = max(1, math.ceil(L / 0.5)); Q = [(a[0] + (c[0] - a[0]) * j / n, a[1] + (c[1] - a[1]) * j / n) for j in range(1, n)]
        if d <= 8:
            gate = max(gate, max(_bakke(*q) for q in Q))
        if d < 20 and (best is None or d < best[0]):
            best = (d, Q)
        alle_ += Q
    if gate > -1e9:
        kf, hvordan = gate, 'høyeste kartbakke langs veggene med vei innenfor 8 m'
    elif best:
        kf, hvordan = min(_bakke(*q) for q in best[1]), 'laveste kartbakke langs veggen nærmest en vei (innenfor 20 m)'
    else:
        kf, hvordan = float(np.median([_bakke(*q) for q in alle_])), 'median kartbakke langs veggene'
    dt = HO.dtm_m(np.array(alle_)) - REF
    return dict(kart=round(float(kf), 2), hvordan=hvordan, dtm_vegg=dict(median=round(float(np.nanmedian(dt)), 2), min=round(float(np.nanmin(dt)), 2), maks=round(float(np.nanmax(dt)), 2)), kilde='dtm2015 (veggene), data/bakke.json (kartet)')


def orto_kant(p, mpp=0.25):
    """Kontroll mot ortofoto 2024: middel gradient tvers på hver vegglinje (høy = linja treffer en kant i fotoet)."""
    import flater, cv2
    Pm = Polygon(p).buffer(0); x0, y0, x1, y1 = Pm.buffer(4).bounds
    im, px = flater.ortofoto(x0, y0, x1, y1, mpp)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(float)
    gx = cv2.Sobel(g, cv2.CV_64F, 1, 0, ksize=3); gy = cv2.Sobel(g, cv2.CV_64F, 0, 1, ksize=3)
    ut = []
    for a, b in _kanter(p):
        (ex, ey), (nx, ny), L = _normal_ut(a, b, Pm)
        s = []
        for u in np.arange(0.5, L - 0.49, 0.25):
            c, r = px(a[0] + ex * u, a[1] + ey * u)
            c, r = int(round(c)), int(round(r))
            if 0 <= r < g.shape[0] and 0 <= c < g.shape[1]:
                s.append(abs(gx[r, c] * nx - gy[r, c] * ny))   # rad går mot sør
        ut.append(round(float(np.mean(s)), 1) if s else None)
    return ut


def bilde(x, r, fil, nabo):
    import flater, cv2
    Pm = Polygon(x['p']).buffer(0); x0, y0, x1, y1 = Pm.buffer(6).bounds; mpp = 0.1
    im, px = flater.ortofoto(x0, y0, x1, y1, mpp)
    im = cv2.resize(im, None, fx=1, fy=1)

    def tegn(pts, farge, t=2):
        q = np.array([px(a, b) for a, b in pts], np.int32)
        cv2.polylines(im, [q], True, farge, t, cv2.LINE_AA)
    for N_ in nabo:
        if Polygon(N_['p']).buffer(0).distance(Pm) < 6:
            tegn(N_['p'], (160, 160, 160), 1)
    for k in r['kropper']:
        tegn(k['omriss'], (0, 220, 255), 1)
        c = Polygon(k['omriss']).centroid; cc, rr = px(c.x, c.y)
        cv2.putText(im, f"{k['takfot']}/{k['mone']}", (int(cc) - 30, int(rr)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 220, 255), 1, cv2.LINE_AA)
    tegn(x['p'], (40, 40, 230), 2)
    if r.get('flytt'):
        tegn([[q[0] + r['flytt']['dx'], q[1] + r['flytt']['dy']] for q in x['p']], (60, 230, 60), 2)
    for d in r['forslag']['deler']:
        tegn(d['omriss'], (255, 200, 0) if d['type'] == 'hus' else (255, 0, 255), 2)
    for v in r['vegger']:
        if 'd' in v:
            m = ((v['a'][0] + v['b'][0]) / 2, (v['a'][1] + v['b'][1]) / 2); cc, rr = px(*m)
            cv2.putText(im, f"{v['d']:+.1f}", (int(cc) - 15, int(rr)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255) if abs(v['d']) <= TOL else (0, 0, 255), 1, cv2.LINE_AA)
    cv2.putText(im, f"{x['id']}  rodt: omriss for {r['areal_for']} m2  gult: DOM-kropper takfot/mone  cyan: deler  magenta: bort  gronn: flyttet", (8, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
    s = 900 / max(im.shape[:2])
    if s > 1:
        im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
    cv2.imwrite(fil, im)


def skriv_ark(id_, r):
    """geometri_dom (data) inn i arket, og deler[] og terreng der målingen avgjør. Ingenting håndtegnet."""
    fil = os.path.join(ROT, 'kilder', 'husark', f'{id_}.json')
    a = json.load(open(fil, encoding='utf8'))
    g = {k: v for k, v in r.items() if k not in ('omriss_for',)}
    g['verktoy'] = VERSJON; g['kilder'] = dict(dom2015='rapport/hoyder/kilder/dom1_25832.tif (Kartverket NHM, CC BY 4.0)',
                                                dtm2015='rapport/hoyder/kilder/dtm1_25832.tif (Kartverket NHM, CC BY 4.0)',
                                                ortofoto2024='kilder/ortofoto-2024 (kontroll: orto_kant)')
    a['geometri_dom'] = g
    if r.get('flytt'):
        a['omriss_dom_flytt'] = r['flytt']
    else:
        a.pop('omriss_dom_flytt', None)
    deler = [d for d in r['forslag']['deler'] if d['type'] in ('bort', 'mur') or d.get('takform') or d.get('under_hovedtaket')]   # PAG-1978: hjørnebiten har ikke takform
    if deler:
        a['deler'] = [{k: v for k, v in d.items() if k not in ('areal', 'dom_dekning')} for d in deler]
        a.setdefault('felt_kilder', {})['deler'] = (f'{KUTT_VERSJON}: {len(deler)} del(er), kuttlinja fra arkets geometri_kutt, høydene og formen fra DOM 2015 − DTM 2015 (geometri_dom)' if r.get('geometri_kutt') else f'{VERSJON}: {len(deler)} del(er) fra DOM 2015 − DTM 2015 (geometri_dom)')
    elif 'deler' in a and str(a.get('felt_kilder', {}).get('deler', '')).startswith('omriss_dom'):
        a.pop('deler')
    open(fil, 'w', encoding='utf8').write(json.dumps(a, ensure_ascii=False, indent=1))


def kalibrer(HO, A):
    ark = datalag.husark_ark(); ind = datalag.indeks(A['bygg']); ds = []
    nabo = [y for y in A['bygg'] if not y.get('skjul') and len(y.get('p') or []) > 2]
    for id_ in ark:
        if id_ not in ind:
            continue
        x = A['bygg'][ind[id_]]
        try:
            r = maal(x, HO, [y for y in nabo if y['id'] != id_], {})
        except Exception as e:
            print('hopper over', id_, e); continue
        ds += [(v['retn'], v['d_dom']) for v in r['vegger'] if 'd_dom' in v and v['L'] >= 4 and v['spredning'] < 0.6]
    ds = np.array(ds); g = np.radians(ds[:, 0]); M = np.c_[np.ones(len(g)), np.sin(g), np.cos(g)]
    k, *_ = np.linalg.lstsq(M, ds[:, 1], rcond=None); r = ds[:, 1] - M @ k
    return dict(D0=round(float(k[0]), 2), sx=round(float(k[1]), 2), sy=round(float(k[2]), 2), rest_p25=round(float(np.percentile(r, 25)), 2),
                rest_p75=round(float(np.percentile(r, 75)), 2), n=int(len(ds)), hus=len(ark),
                grunn='kanten i DOM mot veggen på godkjente husark (frie vegger ≥ 4 m, spredning < 0,6 m): d = D0 + sx·sin(retn) + sy·cos(retn) '
                      '(minste kvadrater). D0 = takutstikk + 1 m-uskarphet; (sx, sy) = DOM 2015 forskjøvet mot modellen (m mot Ø, N)')


KUTT_VERSJON = 'omriss_dom 2 geometri_kutt (PAG-1976)'


def _fasade_ramme(ark, navn):
    f = next((f for f in ark.get('fasader') or [] if f.get('navn') == navn), None)
    if f is None or not f.get('venstre') or not f.get('hoyre'):
        raise SystemExit(f"geometri_kutt: fasaden «{navn}» finnes ikke i arket eller mangler venstre/hoyre")
    v, h = np.array(f['venstre'], float), np.array(f['hoyre'], float)
    L = float(np.linalg.norm(h - v)); e = (h - v) / L
    return v, e, L


def _kutt_geom(post, ark, Pm):
    """(kuttlinje, punkt i delen, kildetekst) for en geometri_kutt-post. Linja kommer fra data, aldri fra øyet:
         {fasade, u, side: etter|foer}   på tvers av en lest fasade ved u (m fra fasadens venstre), delen på siden etter/før u
         {fasade, inn, side: fjern|naer} parallelt med en lest fasade, inn m fra veggen, delen bortenfor/nærmest
         {linje: [[x, y], [x, y]], punkt: [x, y]}  linje og punkt i modellmeter (kilden må si hvor de kommer fra)"""
    c = np.array(Pm.centroid.coords[0])
    if post.get('fasade') is not None and post.get('u') is not None:
        v, e, L = _fasade_ramme(ark, post['fasade'])
        n = np.array([e[1], -e[0]])
        if Pm.contains(Point(*(v + e * (L / 2) + n * 0.5))):
            n = -n                                   # n peker ut av huset
        p0 = v + e * float(post['u'])
        lin = LineString([tuple(p0 + n * 3), tuple(p0 - n * 200)])
        s = 1.0 if post.get('side', 'etter') == 'etter' else -1.0
        pkt = p0 + e * s * 0.8 - n * 1.0
        kilde = f"på tvers av fasaden «{post['fasade']}» ved u {post['u']} (lest i arket)"
    elif post.get('fasade') is not None and post.get('inn') is not None:
        v, e, L = _fasade_ramme(ark, post['fasade'])
        n = np.array([e[1], -e[0]])
        if Pm.contains(Point(*(v + e * (L / 2) + n * 0.5))):
            n = -n
        p0 = v - n * float(post['inn'])
        lin = LineString([tuple(p0 - e * 200), tuple(p0 + e * 200)])
        s = 1.0 if post.get('side', 'fjern') == 'fjern' else -1.0
        pkt = v + e * (L / 2) - n * (float(post['inn']) + s * 0.8)
        kilde = f"parallelt med fasaden «{post['fasade']}», {post['inn']} m inn"
    elif post.get('linje') and post.get('punkt'):
        (ax, ay), (bx, by) = post['linje']
        d = np.array([bx - ax, by - ay]); d = d / np.linalg.norm(d)
        lin = LineString([(ax - d[0] * 200, ay - d[1] * 200), (bx + d[0] * 200, by + d[1] * 200)])
        pkt = np.array(post['punkt'], float); kilde = 'linje i modellmeter'
    else:
        raise SystemExit(f"geometri_kutt: posten {post} mangler fasade+u, fasade+inn eller linje+punkt")
    return lin, pkt, kilde + (f"; {post['kilde']}" if post.get('kilde') else '')


def maal_kutt(x, HO, nb, ark, KAL):
    """deler[] fra arkets geometri_kutt: omrisset kuttes langs en linje fra data, og hver bit måles i DOM − DTM
    (takfot p25 av kantrutene + 0,4 eller planet ved kanten på pult, møne p90, form fra planfit). Skråfoto/foto kan gi formen
    (post.takform med kilde); DOMs form står da ved siden av i felt_kilder."""
    Pm = Polygon(x['p']).buffer(0); ut = []; logg = []
    rest = Pm
    for post in ark.get('geometri_kutt') or []:
        if post.get('utenfor'):
            # mur/port UTENFOR omrisset (PAG-1977, porten «85» i Færgeportgata): en tynn mur i forlengelsen av en lest fasade, fra u0 til
            # u1 (m fra fasadens venstre hjørne), tykk m inn mot huset, høyde fra data. Åpninger på fasaden med u mellom u0 og u1
            # står da på murens yttervegg og følger delen (husark_deler). Kutter ingenting
            v_, e_, L_ = _fasade_ramme(ark, post['fasade'])
            nx_, ny_ = e_[1], -e_[0]
            c_ = Pm.centroid; m_ = v_ + e_ * L_ / 2
            if (c_.x - m_[0]) * nx_ + (c_.y - m_[1]) * ny_ < 0:
                nx_, ny_ = -nx_, -ny_                     # normalen inn mot huset
            t_ = float(post.get('tykk', 0.2)); u0_, u1_ = float(post['u0']), float(post['u1'])
            pk = [v_ + e_ * u0_, v_ + e_ * u1_, v_ + e_ * u1_ + np.array([nx_, ny_]) * t_, v_ + e_ * u0_ + np.array([nx_, ny_]) * t_]
            Pu = Polygon([(float(q[0]), float(q[1])) for q in pk])
            if Pu.intersection(Pm).area > 0.05:
                raise SystemExit(f"geometri_kutt {x['id']} «{post.get('navn')}»: utenfor-muren ligger i omrisset ({Pu.intersection(Pm).area:.2f} m²)")
            d = dict(navn=post.get('navn') or 'mur utenfor omrisset', type='mur', utenfor=True,
                     omriss=[[round(float(q[0]), 2), round(float(q[1]), 2)] for q in pk], takfot=float(post['hoyde']))
            fk = dict(omriss=f"{KUTT_VERSJON}: mur i forlengelsen av fasaden «{post['fasade']}» u {u0_}–{u1_}, tykk {t_}" + (f"; {post['kilde']}" if post.get('kilde') else ''),
                      takfot=post.get('hoyde_kilde') or 'arket')
            for k in ('vegg', 'tak'):
                if post.get(k) is not None:
                    d[k] = post[k]; fk[k] = post.get(f'{k}_kilde') or 'arket'
            d['felt_kilder'] = fk; d['areal'] = round(Pu.area, 2)
            logg.append(dict(navn=d['navn'], type='mur', areal=d['areal'], dom={}, kilde=fk['omriss'])); ut.append(d)
            continue
        if post.get('linjer'):
            # hjørnebit (PAG-1977, Raadhusgt. 18): biten mellom flere kuttlinjer fra data, {linjer: [[[x,y],[x,y]], …], punkt, kilde}
            from shapely.geometry import MultiLineString
            pkt = np.array(post['punkt'], float); lin = MultiLineString([LineString(l) for l in post['linjer']])
            kilde = f"{len(post['linjer'])} linjer i modellmeter" + (f"; {post['kilde']}" if post.get('kilde') else '')
            bit, n_ = rest, 0
            for l in post['linjer']:
                bi = split(bit, LineString(l)); n_ += len(bi.geoms) >= 2
                bit = next((g for g in bi.geoms if g.buffer(0.01).contains(Point(*pkt))), None)
                if bit is None:
                    break
            biter = type('B', (), dict(geoms=[None, None] if n_ == len(post['linjer']) else []))
        else:
            lin, pkt, kilde = _kutt_geom(post, ark, Pm)
            biter = split(rest, lin)
            bit = next((g for g in biter.geoms if g.buffer(0.01).contains(Point(*pkt))), None)
        if bit is None or len(biter.geoms) < 2:
            raise SystemExit(f"geometri_kutt {x['id']} «{post.get('navn')}»: linja deler ikke omrisset der punktet ligger ({kilde})")
        # PAG-1978: en ring som berører seg selv i et hjørne etter avrunding til cm (flik langs naboveggen): biten er polygonet med
        # punktet, fliken blir i resten
        b0 = Polygon([[round(q[0], 2), round(q[1], 2)] for q in bit.exterior.coords]).buffer(0)
        if b0.geom_type == 'MultiPolygon':
            bit = max(b0.geoms, key=lambda g: (g.buffer(0.01).contains(Point(*pkt)), g.area))
        rest = rest.difference(bit.buffer(0.001)).buffer(0)   # PAG-1976 løp B: «is not» virker ikke på shapely 2 (nye objekter per .geoms)
        typ = post.get('type', 'hus')
        d = dict(navn=post.get('navn') or 'del fra geometri_kutt', type=typ,
                 omriss=[[round(q[0], 2), round(q[1], 2)] for q in list(bit.exterior.coords)[:-1]])
        fk = dict(omriss=f'{KUTT_VERSJON}: {kilde}')
        # DOM i biten: ruter innenfor biten (0,25 m inn), ikke nærmere kuttlinja enn 0,75 m
        R, C, XY = HO.ruter(bit, 0.0)
        H, W = HO.ndh.shape
        ok = (R >= 0) & (R < H) & (C >= 0) & (C < W)
        nd = np.full(R.shape, np.nan); nd[ok] = HO.ndh[R[ok], C[ok]]
        B_ = bit.buffer(-0.25); LB = lin.buffer(0.75)
        ytre = bit.exterior.difference(lin.buffer(0.3))
        inne = np.array([[B_.contains(Point(q)) and not LB.contains(Point(q)) for q in rad] for rad in XY])
        sel = inne & (nd > TERSKEL)
        m = dict(ruter=int(inne.sum()), over_terskel=int(sel.sum()))
        if sel.sum() >= 4:
            z = nd[sel]; xy = XY[sel]
            kant = np.array([[ytre.distance(Point(q)) <= 1.2 for q in rad] for rad in XY]) & sel
            tf = float(np.percentile(nd[kant], 25)) + 0.4 if kant.sum() >= 2 else float(np.percentile(z, 10)) + 0.4
            fo = _form(xy, z, bit)
            mo = float(np.percentile(z, 90))
            if fo.get('form') == 'pult':
                kk, _ = _planfit(xy, z); Q = bit.buffer(-0.5)
                Q = Q if (not Q.is_empty and Q.geom_type == 'Polygon') else bit
                zv = [kk[0] * q[0] + kk[1] * q[1] + kk[2] for q in Q.exterior.coords]
                tf, mo = float(min(zv)), float(max(zv))
            m.update(takfot=round(tf, 2), mone=round(mo, 2), form=fo)
            fk['takfot'] = 'dom2015−dtm2015: ' + ('planet ved den lave kanten (pult)' if fo.get('form') == 'pult' else 'p25 av kantrutene + 0,4')
            fk['mone'] = 'dom2015−dtm2015: ' + ('planet ved den høye kanten (pult)' if fo.get('form') == 'pult' else 'p90 i biten')
        else:
            m['grunn'] = f'DOM − DTM over {TERSKEL} m i {int(sel.sum())} av {int(inne.sum())} ruter: for lavt eller for smalt for 1 m-rutene'
        if typ == 'hus':
            if post.get('takfot') is not None:
                d['takfot'] = float(post['takfot']); fk['takfot'] = post.get('takfot_kilde') or 'arket'
            elif m.get('takfot') is not None:
                d['takfot'] = round(m['takfot'], 1)
            if post.get('mone') is not None:
                d['mone'] = float(post['mone']); fk['mone'] = post.get('mone_kilde') or 'arket'
            elif m.get('mone') is not None:
                d['mone'] = round(max(m['mone'], (d.get('takfot') or 0) + 0.3), 1)
            fo = m.get('form') or {}
            if post.get('takform'):
                d['takform'] = dict(post['takform'])
                if d['takform'].get('mone_langs'):        # møneretning fra en lest fasade i arket (delen har ingen fasader)
                    v_, e_, L_ = _fasade_ramme(ark, d['takform'].pop('mone_langs'))
                    d['takform']['mone_langs_xy'] = [[round(float(v_[0]), 2), round(float(v_[1]), 2)], [round(float(v_[0] + e_[0] * L_), 2), round(float(v_[1] + e_[1] * L_), 2)]]; fk['takform'] = (post.get('takform_kilde') or 'arket') + f"; DOM-planfit: {fo.get('form')}"
            elif fo.get('form') == 'flatt':
                d['takform'] = dict(form='flatt'); d['mone'] = d.get('takfot')
            elif fo.get('form') == 'pult':
                d['takform'] = dict(form='pult', hoy_side=_hoy_side(bit, fo['hoy_mot']))
            elif fo.get('form') == 'sal':
                d['takform'] = dict(form='sal', mone_langs_xy=fo['mone_langs_xy'])
            if 'takform' in d and 'takform' not in fk:
                fk['takform'] = 'dom2015: planfit (%s)' % json.dumps({q: w for q, w in fo.items() if q != 'mone_langs_xy'}, ensure_ascii=False)
            for k in ('vegg', 'tak', 'bunn', 'listverk', 'knekk', 'glass', 'vegg_topp'):   # glass: glassveranda (PAG-1978); vegg_topp: skrå veggtopp (PAG-1981)
                if post.get(k) is not None:
                    d[k] = post[k]; fk[k] = post.get(f'{k}_kilde') or 'arket'
            # takvinduer og takarker på delen (PAG-1977, Kasernegt. 55): {fasade (lest fasade i arket langs delens takfot) eller
            # kant, u, inn, b, h[, farge]}; fasaden gjøres om til delens kant (husark_deler regner stedet fra kanten)
            for k in ('takvinduer', 'takarker'):
                if post.get(k):
                    ut_ = []
                    for t in post[k]:
                        t = dict(t)
                        if 'kant' not in t:
                            v_, e_, L_ = _fasade_ramme(ark, t.pop('fasade'))
                            t['kant'] = [[round(float(v_[0]), 2), round(float(v_[1]), 2)], [round(float(v_[0] + e_[0] * L_), 2), round(float(v_[1] + e_[1] * L_), 2)]]
                        ut_.append({q: w for q, w in t.items() if q in ('kant', 'u', 'inn', 'b', 'h', 'farge', 'takfarge')})
                    d[k] = ut_; fk[k] = post.get(f'{k}_kilde') or 'arket'
            if post.get('vegger'):
                fk['vegger'] = post['vegger']
            if post.get('under_hovedtaket'):
                # hjørnebit under hovedtaket (PAG-1977): veggene fra bunn til takfoten, taket er hovedkroppens
                d['under_hovedtaket'] = True; fk['under_hovedtaket'] = post.get('under_hovedtaket_kilde') or 'arket'
                for k in ('takform', 'mone'):
                    d.pop(k, None); fk.pop(k, None)
            mangler = [k for k in (('takfot',) if d.get('under_hovedtaket') else ('takfot', 'mone', 'takform')) if d.get(k) is None]
            if mangler:
                logg.append(dict(navn=d['navn'], kan_ikke=f"{', '.join(mangler)} kan ikke avgjøres: {m.get('grunn') or 'DOM-planfit uavgjort (' + str((m.get('form') or {}).get('grunn')) + ')'}; delen er ikke laget"))
                continue
        d['felt_kilder'] = fk
        d['areal'] = round(bit.area, 1)
        logg.append(dict(navn=d['navn'], type=typ, areal=d['areal'], dom=m, kilde=kilde))
        ut.append(d)
    return ut, logg


def kjor(x, HO, nb, KAL, traer, lest):
    """Måling, så flytting av hele huset når veggene sier det samme (minste kvadrater over d = n·t), og ny måling i det flyttede."""
    r = maal(x, HO, nb, KAL, traer, lest)
    V = [v for v in r['vegger'] if 'd' in v and v['L'] >= 2.0]
    N = np.array([v['n'] for v in V]) if V else np.zeros((0, 2)); dv = np.array([v['d'] for v in V])
    W = np.array([min(v['L'], 10.0) for v in V])
    flytt = None
    if len(V) >= 3:
        Mx = (N * W[:, None]).T @ N
        ev = np.linalg.eigvalsh(Mx)
        if ev[0] > 0.15 * ev[1]:                      # vegger i to retninger
            t = np.linalg.solve(Mx, (N * W[:, None]).T @ dv)
            rest = dv - N @ t
            r['flytt_tilpasning'] = dict(dx=round(float(t[0]), 2), dy=round(float(t[1]), 2), lengde=round(float(np.hypot(*t)), 2),
                                         rest_rms=round(float(np.sqrt(np.average(rest ** 2, weights=W))), 2), vegger=len(V))
            if np.hypot(*t) >= TOL and r['flytt_tilpasning']['rest_rms'] < 0.45 and np.sqrt(np.average(dv ** 2, weights=W)) > 1.6 * r['flytt_tilpasning']['rest_rms']:
                flytt = dict(dx=round(float(t[0]), 2), dy=round(float(t[1]), 2))
        else:
            r['flytt_tilpasning'] = dict(grunn='de målbare veggene står i én retning: forskyvningen kan ikke avgjøres')
    try:
        for v, o in zip(r['vegger'], orto_kant(x['p'])):
            v['orto_kant'] = o
    except Exception as e:
        r['kan_ikke'].append(dict(hva='ortofoto-kontroll', hvorfor=str(e)))
    if flytt:
        x2 = dict(x, p=[[q[0] + flytt['dx'], q[1] + flytt['dy']] for q in x['p']])
        lest2 = [([a[0] + flytt['dx'], a[1] + flytt['dy']], [b[0] + flytt['dx'], b[1] + flytt['dy']]) for a, b in lest]
        r2 = maal(x2, HO, nb, KAL, traer, lest2)
        r2['for_flytt'] = {k: r[k] for k in ('vegger', 'flytt_tilpasning')}
        ok2 = orto_kant(x2['p'])
        for v, o in zip(r2['vegger'], ok2):
            v['orto_kant'] = o
        r2['for_flytt']['orto_kant_snitt'] = round(float(np.mean([v['orto_kant'] for v in r['vegger'] if v.get('orto_kant') is not None])), 1)
        r2['orto_kant_snitt'] = round(float(np.mean([o for o in ok2 if o is not None])), 1)
        if r2['orto_kant_snitt'] < 0.95 * r2['for_flytt']['orto_kant_snitt']:
            r['kan_ikke'].append(dict(hva=f"flytting {flytt['dx']:+.2f}/{flytt['dy']:+.2f} m", hvorfor=f"DOM-kantene sier flytt (rest {r['flytt_tilpasning']['rest_rms']} m), men ortofoto 2024 motsier: kantstyrken langs veggene faller fra {r2['for_flytt']['orto_kant_snitt']} til {r2['orto_kant_snitt']}. Trolig et tilstøtende bygg eller takutstikk i DOM; ikke flyttet"))
            r['flytt_avvist'] = dict(flytt, orto_for=r2['for_flytt']['orto_kant_snitt'], orto_etter=r2['orto_kant_snitt'])
            for d in r['forslag']['deler']:
                try:
                    d['orto_kant'] = orto_kant(d['omriss'])
                except Exception:
                    pass
            return r
        r2['flytt'] = dict(flytt, orto_kant_for=r2['for_flytt']['orto_kant_snitt'], orto_kant_etter=r2['orto_kant_snitt'], kilde=f"dom2015−dtm2015: veggkantene (minste kvadrater over {r['flytt_tilpasning']['vegger']} vegger, rest {r['flytt_tilpasning']['rest_rms']} m), kalibrert mot godkjente husark")
        r = r2
    for d in r['forslag']['deler']:
        try:
            d['orto_kant'] = orto_kant(d['omriss'])
        except Exception:
            pass
    return r


def main(arg):
    skriv = '--skriv' in arg; bmappe = None
    if '--bilde' in arg:
        bmappe = arg[arg.index('--bilde') + 1]; os.makedirs(bmappe, exist_ok=True)
    ider = [q for q in arg if not q.startswith('--') and q != bmappe]
    HO = Hoyde(); A = datalag.alle()
    lagret = json.load(open(UT, encoding='utf8')) if os.path.exists(UT) else {}
    if '--kalibrer' in arg:
        lagret['kalibrering'] = kalibrer(HO, A); print(lagret['kalibrering'])
        open(UT, 'w', encoding='utf8').write(json.dumps(lagret, ensure_ascii=False, indent=1)); return
    KAL = lagret.get('kalibrering') or {}
    ind = datalag.indeks(A['bygg']); nabo = [y for y in A['bygg'] if not y.get('skjul') and len(y.get('p') or []) > 2]
    lagret.setdefault('hus', {}); A0 = None
    for id_ in ider:
        x = A['bygg'][ind[id_]]
        fa = os.path.join(ROT, 'kilder', 'husark', f'{id_}.json')
        ark = json.load(open(fa, encoding='utf8')) if os.path.exists(fa) else {}
        # målingen gjøres mot omrisset slik det står før verktøyet (et tidligere omriss_dom_flytt tas ut)
        # et ugodkjent hus med geometrien alt skrevet inn i tegningen (geometri_dom_tegning) måles mot kjedens omriss før
        # verktøyet (FRA_ARK = False), ellers kuttes hovedkroppen på nytt og kjøringen er ikke idempotent (PAG-1976)
        if not (ark.get('godkjent') or {}).get('ja') and ((ark.get('tegning') or {}).get('bygg') or {}).get('geometri_dom'):
            if A0 is None:
                datalag.FRA_ARK = False; A0 = datalag.alle(); datalag.FRA_ARK = True
            x = A0['bygg'][datalag.indeks(A0['bygg'])[id_]]
        elif (ark.get('godkjent') or {}).get('ja') and ark.get('deler'):
            # godkjent ark med deler: kartet har hovedkroppen og delene som egne bygg; omrisset før verktøyet er unionen av
            # hovedkroppen, delene (hus/mur) og bort-bitene fra arket
            U = unary_union([Polygon(x['p']).buffer(0)] + [Polygon(y['p']).buffer(0) for y in A['bygg'] if y.get('del_av') == id_ and not y.get('utenfor')]
                            + [Polygon(d['omriss']).buffer(0) for d in ark['deler'] if d.get('type') == 'bort' and d.get('omriss')]).buffer(0.02).buffer(-0.02)
            if U.geom_type == 'Polygon':
                x = dict(x, p=[[round(q[0], 2), round(q[1], 2)] for q in list(U.simplify(0.02).exterior.coords)[:-1]])
        F0 = ark.get('omriss_dom_flytt') or {}
        if F0 and x.get('p') and (ark.get('godkjent') or {}).get('ja'):
            x = dict(x, p=[[q[0] - F0['dx'], q[1] - F0['dy']] for q in x['p']])
        lest = [(f['venstre'], f['hoyre']) for f in ark.get('fasader') or [] if f.get('venstre') and f.get('hoyre')]
        nb = [y for y in nabo if y['id'] != id_ and y.get('del_av') != id_]
        r = kjor(x, HO, nb, KAL, A.get('traer', []), lest)
        r['kalibrering'] = KAL
        if ark.get('geometri_kutt'):
            # kuttene fra data går foran DOMs egne kropper (type hus); bort-stripene langs veggene står (PAG-1976)
            kd, kl = maal_kutt(x, HO, nb, ark, KAL)
            r['geometri_kutt'] = kl
            r['forslag']['deler'] = kd + [d for d in r['forslag']['deler'] if d['type'] == 'bort' and not any(
                Polygon(d['omriss']).buffer(0).intersection(Polygon(k['omriss']).buffer(0)).area > 0.5 for k in kd)]
            for q in kl:
                print(f"  KUTT {q['navn']}: " + (q.get('kan_ikke') or f"{q['type']} {q['areal']} m², DOM {q['dom']} ({q['kilde']})"))
        lagret['hus'][id_] = r
        print(f"\n{id_} {x.get('navn') or ''}  areal {r['areal_for']} m², over terskel {r['inne_over_terskel']}, p90 {r['p90_inne']}")
        for k in r['kropper']:
            print(f"  kropp {k['areal']} m² (inne {k['andel_inne']}) takfot {k['takfot']} møne {k['mone']} form {k['form'].get('form')}")
        for v in r['vegger']:
            print(f"  vegg {v['mot']:>2} {v['retn']:3}° L {v['L']:5} d {v.get('d', '-')!s:>5} {v['status'][:40]:40} bakke {v.get('bakke', {}).get('median')} {v.get('bakke', {}).get('min')}..{v.get('bakke', {}).get('maks')} flate {v.get('flate_over_bakke')}")
        for d in r['forslag']['deler']:
            print(f"  DEL {d['type']} {d['areal']} m² takfot {d.get('takfot')} møne {d.get('mone')} {d.get('takform')}")
        for q in r['kan_ikke'] + r['forslag']['kan_ikke']:
            print('  kan ikke:', q['hva'], '-', q['hvorfor'])
        if skriv:
            skriv_ark(id_, r)
        if bmappe:
            bilde(x, r, os.path.join(bmappe, f'{id_}-dom.jpg'), [y for y in nabo if y['id'] != id_])
    open(UT, 'w', encoding='utf8').write(json.dumps(lagret, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main(sys.argv[1:])
