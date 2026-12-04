#!/usr/bin/env python3
"""Takformen og gavlene målt i høydemodellen (PAG-1738, første døgn fra PAG-1737: «skråfoto + DTM for gavlene»).

Kilde: DOM 1 m og DTM 1 m fra Kartverket (rapport/hoyder/kilder/dom1_25832.tif og dtm1_25832.tif, CC BY 4.0), med
forskyvningen fra rapport/hoyder/tall.json. DOM − DTM er høyden over bakken. Dette er en måling, ikke en regel.

Per hus (fotavtrykket fra modellen, lagt i UTM):
  lengdeaksen fra minste omskrevne rektangel; mønets profil = p90 av høyden tvers over huset, for hver 0,5 m langs huset
  møne = p90 av profilen på midtre halvdel; takfot = p20 av høyden i et bånd 0,5–1,5 m innenfor langveggene
  endefall per ende = avstanden fra enden til profilen når takfot + 75 % av (møne − takfot), delt på halve bredden
    gavl (saltak) < 0,20 ≤ halvvalm < 0,55 ≤ valm. Pyramide: ingen gavl, møneplatået under 30 % av lengden og bredde/lengde > 0,85.
  Kalibrert 22.11 på hus med kjent form: Provianthuset og Arnesgården (saltak) 0,03–0,16, Ekserserhuset (halvvalm, foto) 0,27/0,42,
  Laboratoriet (halvvalm, RA og SEFRAK) 0,21/0,29, Isegranhuset (valm) 0,97/0,45. Skillet gavl / ikke gavl er sikkert; skillet
  halvvalm / valm er det ikke (ender over 0,4 kan være begge).
Kan ikke måles når: under 30 piksler, møne − takfot under 1,2 m, over 30 % av taket under trekroner (data/traer.json),
  eller fotavtrykket er sammensatt (vinkelhus: under 80 % av omskrevet rektangel; da må fløyene måles hver for seg).

Tverrprofilet (knekk = høyden 35 % av halv bredde inn fra langveggen, som andel av møne − takfot) skiller IKKE knekktak
(mansard) fra saltak med 1 m-rutene: SEFRAK-husene 22.11 gir median 0,34 for mansard (10 hus) og 0,35 for saltak (46). Det
står i resultatet som data, men brukes ikke til å avgjøre formen.

Skråfoto: Norge i bilder / Kartverkets skråfoto krever lisens og er ikke hentet. Gavlen leses derfor fra høydemodellen.

    python3 verktoy/tak_dom.py [id …]     -> kilder/husregister/tak_dom.json (alle hus uten argument)"""
import importlib.util, json, os, sys
import numpy as np
from shapely.geometry import Point, Polygon
from shapely.strtree import STRtree

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT)
import datalag  # noqa: E402

HD = os.path.join(ROT, 'rapport', 'hoyder')
UT = os.path.join(ROT, 'kilder', 'husregister', 'tak_dom.json')
GAVL, HALV = 0.20, 0.55


def _hent():
    spec = importlib.util.spec_from_file_location('hent', os.path.join(HD, 'hent.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


class Hoyde:
    def __init__(self):
        self.h = _hent()
        dom, self.gt = self.h.les(os.path.join(HD, 'kilder', 'dom1_25832.tif'))
        dtm, gt2 = self.h.les(os.path.join(HD, 'kilder', 'dtm1_25832.tif'))
        assert dom.shape == dtm.shape and tuple(self.gt) == tuple(gt2)
        self.ndh = dom - dtm
        self.SH = np.array(json.load(open(os.path.join(HD, 'tall.json')))['forskyvning'], float)

    def utm(self, p):
        return self.h.til_utm(np.asarray(p, float)) + self.SH

    def z(self, E, N):
        x0, y1, dx, dy = self.gt; H, W = self.ndh.shape
        fc = (E - x0) / dx - 0.5; fr = (y1 - N) / dy - 0.5
        c = np.floor(fc).astype(int); r = np.floor(fr).astype(int)
        ok = (c >= 0) & (c < W - 1) & (r >= 0) & (r < H - 1)
        out = np.full(np.shape(E), np.nan)
        c, r, tx, ty = c[ok], r[ok], (fc - np.floor(fc))[ok], (fr - np.floor(fr))[ok]
        a = self.ndh
        out[ok] = (a[r, c] * (1 - tx) + a[r, c + 1] * tx) * (1 - ty) + (a[r + 1, c] * (1 - tx) + a[r + 1, c + 1] * tx) * ty
        return out


def form_av(r):
    return 'gavl' if r < GAVL else ('halvvalm' if r < HALV else 'valm')


def maal(x, HO, krone=None, KT=None):
    p = x.get('p') or []
    if len(p) < 3:
        return dict(status='kan ikke måles', grunn='mangler fotavtrykk')
    pm = Polygon(p).buffer(0)
    pg = Polygon(HO.utm(p)).buffer(0)
    if pg.area < 12:
        return dict(status='kan ikke måles', grunn=f'for lite ({pg.area:.0f} m²)')
    fyll = pg.area / pg.minimum_rotated_rectangle.area
    if fyll < 0.8:
        if x.get('_flo'):
            return dict(status='kan ikke måles', grunn=f'fløyen er ikke rektangulær ({fyll:.0%})')
        # vinkelhus: hver fløy (tak_enkel.kropper) måles for seg. En ende som møter en annen fløy, står høyt og leses som gavl
        sys.path.insert(0, os.path.join(ROT, 'verktoy'))
        import tak_enkel as TE
        th, K = TE.kropper(pm, None, maks=3)
        floy = []
        for k in K:
            d = k.get('del_')
            if d is None or d.area < 20:
                continue
            q = TE.fra_lokal(np.array(d.exterior.coords), th)
            floy.append(maal(dict(p=[list(map(float, v)) for v in q], _flo=1), HO, krone, KT))
        malt = [f for f in floy if f.get('status') == 'målt']
        if not malt:
            # formen kan ikke leses, men mønet kan: p90 av høyden innenfor omrisset (0,3 m inn), takfoten p20 i båndet 0,5–1,5 m inn
            import shapely
            b0 = pg.bounds; gx, gy = np.meshgrid(np.arange(b0[0], b0[2], 0.5), np.arange(b0[1], b0[3], 0.5))
            inn = shapely.contains_xy(pg.buffer(-0.3), gx, gy); kant = inn & ~shapely.contains_xy(pg.buffer(-1.5), gx, gy) & shapely.contains_xy(pg.buffer(-0.5), gx, gy)
            Zi = HO.z(gx[inn], gy[inn]); Zk = HO.z(gx[kant], gy[kant])
            ekstra = {}
            if np.isfinite(Zi).sum() >= 120 and np.isfinite(Zk).sum() >= 20:
                ekstra = dict(mone=round(float(np.nanpercentile(Zi, 90)), 1), takfot=round(float(np.nanpercentile(Zk, 20)), 1),
                              hoyde_merknad='mønet og takfoten over hele omrisset (p90 / p20 i kantbåndet); formen er ikke lest')
            return dict(status='kan ikke måles', grunn=f'sammensatt fotavtrykk ({fyll:.0%}), ingen fløy kan måles', floyer=floy, **ekstra)
        frie = [e for f in malt for e in f['ender']]
        return dict(status='målt', form='fløyer: ' + ' / '.join(f['form'] for f in malt), floyer=floy,
                    gavl=['gavl' == e for e in frie], ender=frie, mone=max(f['mone'] for f in malt), takfot=min(f['takfot'] for f in malt),
                    merknad='en ende som møter en annen fløy, leses som gavl')
    under = 0.0
    if KT is not None:
        under = sum(krone[i].intersection(pm).area for i in KT.query(pm)) / pm.area
    q = np.array(pg.minimum_rotated_rectangle.exterior.coords)[:4]
    e1, e2 = q[1] - q[0], q[2] - q[1]
    u, w = (e1, e2) if np.hypot(*e1) >= np.hypot(*e2) else (e2, e1)
    L, W = float(np.hypot(*u)), float(np.hypot(*w)); u, w = u / L, w / W
    c = q.mean(0)
    s = np.arange(-L / 2 + 0.25, L / 2, 0.5); t = np.arange(-W / 2 + 0.25, W / 2, 0.5)
    S_, T_ = np.meshgrid(s, t, indexing='ij')
    E = c[0] + u[0] * S_ + w[0] * T_; N = c[1] + u[1] * S_ + w[1] * T_
    import shapely
    inn = shapely.contains_xy(pg.buffer(-0.3), E, N)
    Z = np.where(inn, HO.z(E, N), np.nan)
    n = int(np.isfinite(Z).sum() / 4)                       # 0,5 m-ruter -> 1 m-piksler
    if n < 30:
        return dict(status='kan ikke måles', grunn=f'{n} piksler', L=round(L, 1), B=round(W, 1))
    with np.errstate(all='ignore'):
        prof = np.nanpercentile(Z, 90, axis=1)
        kant = (np.abs(T_) >= W / 2 - 1.5) & (np.abs(T_) <= W / 2 - 0.5)
        takfot = float(np.nanpercentile(np.where(kant, Z, np.nan), 20))
    mid = np.abs(s) <= L / 4
    mone = float(np.nanpercentile(prof[mid], 90)) if np.isfinite(prof[mid]).any() else float('nan')
    res = dict(L=round(L, 1), B=round(W, 1), mone=round(mone, 1), takfot=round(takfot, 1), piksler=n, under_tre=round(under, 2))
    # tverrprofilet over midtre halvdel (median langs huset): høyden ved 35 % av halv bredde inn fra hver langvegg, som andel av
    # møne − takfot. Saltak og valm står lineært (ca. 0,35); knekktak (mansard) står høyt fordi den bratte nedre delen tar det meste
    with np.errstate(all='ignore'):
        tvers = np.nanmedian(np.where(mid[:, None], Z, np.nan), axis=0)
    kn = []
    for side in (1, -1):
        tt = W / 2 - 0.35 * W / 2
        j = int(np.argmin(np.abs(t - side * tt)))
        if np.isfinite(tvers[j]) and mone - takfot > 0:
            kn.append(round(float((tvers[j] - takfot) / (mone - takfot)), 2))
    res['tvers'] = [round(float(v), 1) if np.isfinite(v) else None for v in tvers]
    res['knekk'] = kn
    if not (np.isfinite(mone) and np.isfinite(takfot)) or mone - takfot < 1.2:
        return dict(res, status='kan ikke måles', grunn=f'møne − takfot {mone - takfot:.1f} m (flatt tak eller støy)')
    if under > 0.3:
        return dict(res, status='kan ikke måles', grunn=f'{under:.0%} av taket under trekroner')
    mal = takfot + 0.75 * (mone - takfot)
    ok = np.isfinite(prof)
    ender = []
    for side in (1, -1):
        idx = np.where(ok)[0][::side]
        start = idx[0]
        hit = next((i for i in idx if prof[i] >= mal), None)
        if hit is None:
            ender.append(None); continue
        d = abs(s[hit] - s[start]) + 0.25                   # fra veggen (første rute ligger 0,25 m inn)
        ender.append(round(d / (W / 2), 2))
    plat = float(np.sum(prof[ok] >= mone - 0.4) * 0.5) / L
    res.update(endefall=ender, moneplatå=round(plat, 2))
    # midten av endeveggene i modellmeter, i samme rekkefølge som ender (lav s, høy s): husarket kan da si formen per ende
    EN = np.array([c - u * L / 2, c + u * L / 2]) - HO.SH
    mx, my = HO.h.til_modell(EN[:, 0], EN[:, 1])
    res['ende_xy'] = [[round(float(a), 2), round(float(b), 2)] for a, b in zip(mx, my)]
    if None in ender:
        return dict(res, status='kan ikke måles', grunn='profilen når ikke mønet')
    former = [form_av(r) for r in ender]
    res['gavl'] = ['gavl' == f for f in former]
    if plat < 0.3 and W / L > 0.85 and 'gavl' not in former:
        return dict(res, status='målt', form='pyramide', ender=former)
    if set(former) == {'gavl'}:
        form = 'saltak'
    elif set(former) <= {'valm'}:
        form = 'helvalm'
    elif set(former) <= {'halvvalm'}:
        form = 'halvvalm'
    elif 'gavl' in former:
        form = 'gavl+' + next(f for f in former if f != 'gavl')
    else:
        form = 'valm (hel eller halv)'
    return dict(res, status='målt', form=form, ender=former)


def main(ider):
    A = datalag.alle()
    HO = Hoyde()
    krone = [Point(t[0], t[1]).buffer(max(1.0, t[2])) for t in A.get('traer', [])]; KT = STRtree(krone) if krone else None
    hus = [x for x in A['bygg'] if not x.get('skjul') and len(x.get('p') or []) > 2 and (not ider or x['id'] in ider)]
    ut = {}
    for x in hus:
        r = maal(x, HO, krone, KT)
        r['tegnet'] = datalag.tegnet_takform(x)[0]
        r['modell'] = x.get('takform')
        ut[x['id']] = r
        if ider:
            print(x['id'], x.get('navn') or '', json.dumps(r, ensure_ascii=False))
    if not ider:
        meta = dict(om=__doc__.split('\n\n')[0], kilde='Kartverket DOM 1 m − DTM 1 m (CC BY 4.0), rapport/hoyder/kilder',
                    grenser=dict(gavl=GAVL, halvvalm=HALV))
        json.dump(dict(meta=meta, hus=ut), open(UT, 'w'), ensure_ascii=False, indent=1)
        from collections import Counter
        print(len(ut), 'hus', Counter(v['status'] for v in ut.values()), Counter(v.get('form') for v in ut.values() if v.get('form')))
    return ut


if __name__ == '__main__':
    main(set(sys.argv[1:]))
