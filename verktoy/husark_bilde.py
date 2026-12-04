#!/usr/bin/env python3
"""Husark, trinn 1: BILDE per fasade (PAG-1724, Vegar 20.11). For hvert bygg velges, for hver fasade som vender mot gate eller
plass, det Street View-panoramaet som er NYEST, står MEST VINKELRETT på fasaden og får med HELE HØYDEN (bakke til møne) i et
vannrett blikk. Ståstedet velges ut fra fotavtrykket, ikke ut fra gata (gate/standpunkter og sv_plan valgte for gata).

    python3 verktoy/husark_bilde.py bnr-193918239 [id ...]   -> kilder/husark/skudd/<id>.json  (ett skudd per fasade)
    node verktoy/sv_hent.mjs kilder/husark/skudd/<id>.json rapport/hus/sv            (lesebildene, synlig Chromium)
    python3 verktoy/husark_kontroll.py <id>                                          (kontrollbildene + ark foto | modell)

Rangering per fasade, i denne rekkefølgen (den første forskjellen avgjør):
  1. nyeste opptak (år, måned)
  2. vinkelrett: avvik fra fasadens normal, i trinn på 10° (innen samme trinn teller neste punkt)
  3. hele veggen i bredden (begge hjørner i bildet)
  4. nærmest 12 m (oppløsning)
Krav (ellers ikke kandidat): foran fasaden (2 m+ ut), 4–45 m unna, høyst 65° fra normalen, fri sikt til begge hjørner og midten,
og hele høyden (bakke under fasaden til mønet) innenfor bildets loddrette synsvinkel med kameraet vannrett.

To bilder per fasade fra samme panorama og retning:
  lesebildet   blikket midt i høyden (pitch fritt), synsvinkel (loddrett, som Street View-lenkas «y») = høyden + 6° margin, 60–100°.
               Kravet «hele høyden» gjelder dette bildet.
  kontroll     vannrett (pitch 88,5 = 1,5° ned), fordi kartets gatekamera ikke kan se over horisonten (src/15_loop __gate: MapLibre
               regner kameraet fra et senterpunkt på bakken; prøvd 20.11 med 93t: kartet forsvinner). Foto og modell tas med samme
               kamera og kan legges side om side. Synsvinkel opptil 110°; når det ikke rommer mønet, er toppen kuttet i begge.

Panoramaene: kilder/gate/sv_lager*.json (alle gatene) og kilder/husark/sv_lager-hus.json (ekstra punkter tatt for husark).
Street View: Googles vilkår for denne bruken er ikke avklart (åpent punkt hos Fable/Vegar); bildene ligger bare lokalt
(rapport/hus/sv/ er gitignorert) og legges aldri i det som publiseres."""
import glob, json, math, os, sys
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.strtree import STRtree

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT, 'verktoy'))
import datalag  # noqa: E402
import vegger as VG  # noqa: E402

OYE, PITCH = 2.5, 88.5          # kamerahøyde (Street View-bilen) og blikk (1,5° ned, det gatekameraet kan tegne)
BREDDE, HOYDE = 1280, 720       # skjermbildet (16:9)
FOV_MIN, FOV_MAX, MARG = 60.0, 100.0, 6.0
KFOV_MAX = 110.0                # kontrollbildet: største synsvinkel i begge (Street View-lenka og gatekameraet)


def panoramaer():
    pan = {}
    for f in sorted(glob.glob(os.path.join(ROT, 'kilder', 'gate', 'sv_lager*.json'))) + \
            [os.path.join(ROT, 'kilder', 'husark', 'sv_lager-hus.json')]:
        if os.path.exists(f):
            pan.update(json.load(open(f)).get('panoramaer', {}))
    return [(k, np.array(datalag.til_modell(v['lon'], v['lat']), float), v) for k, v in pan.items()]


def mone(x):
    """Høyeste punkt på huset over takfoten (m): takflatene og arkene."""
    th = x.get('th') or 0.82; t = 0.0
    for f in (x.get('tak2') or x.get('sk') or []):
        for q in f:
            t = max(t, q[2] * th)
    return float(x.get('h') or 6) + t


def fasader(x, omg, polys, tre):
    """Fasadene som vender mot gate eller plass: fri vegg (ikke felles med nabo), 3 m+, og åpent 3 m ut fra midten."""
    ut = []
    for wi, w in enumerate(VG.vegger(x, omg, slaa_sammen=True)):
        a, c, n = (np.array(w[k], float) for k in ('a', 'c', 'n'))
        if w['L'] < 3 or w['felles'] >= 0.5:
            continue
        m = (a + c) / 2; q = Point(*(m + n * 3))
        if any(polys[i].contains(q) for i in tre.query(q)):
            continue
        mot = 'gate' if w['gate'] is not None else 'sti' if w['sti'] is not None else 'plass' if w['bygg'] > 8 else None
        if mot is None:
            continue
        ut.append(dict(vegg=wi, a=a, c=c, n=n, L=w['L'], mot=mot))
    return ut


class Hinder:
    """Det som står mellom kameraet og fasaden og ikke er et hus (PAG-1737): voll, mur, tre/hekk, parkerte biler.
    Kilder: data/voller.json (kammen, ± 5 m), data/murer.json (mur, ruin, gjerde; ikke støttemur, kameraet står over den),
    data/gjerder.json over 2 m (hekk = tre, ellers mur), data/traer.json (krone med radius s), data/parkering.json (flatene)."""
    def __init__(self, A):
        from shapely.geometry import LineString as LS
        self.voll = [LS(v).buffer(5.0) for v in A.get('voller', []) if len(v) >= 2]
        mur = [LS(m['p']) for m in A.get('murer', []) if len(m['p']) >= 2 and m.get('t') != 'retaining_wall']
        hekk = []
        for g in A.get('gjerder', []):
            if len(g.get('p') or []) >= 2 and (g.get('h') or 0) > 2.0:
                (hekk if g.get('typ') == 'hekk' else mur).append(LS(g['p']))
        self.mur = mur; self.krone = [Point(t[0], t[1]).buffer(max(1.0, t[2])) for t in A.get('traer', [])] + [h.buffer(0.6) for h in hekk]
        self.bil = [Polygon(p['p']).buffer(0) for p in A.get('parkering', []) if len(p.get('p') or []) >= 3]
        self.t = {k: STRtree(getattr(self, k)) if getattr(self, k) else None for k in ('voll', 'mur', 'krone', 'bil')}

    def _treff(self, k, g, unntak=None):
        T = self.t[k]
        if T is None:
            return False
        L = getattr(self, k)
        return any(L[i].intersects(g) and not (unntak is not None and L[i].contains(unntak)) for i in T.query(g))

    def sjekk(self, P, a, c, n):
        """Første hinder for kameraet P mot fasaden a–c (normal n): 'voll', 'mur', 'tre', 'bil' eller None."""
        pts = [a + (c - a) * t + n * 0.4 for t in (0.05, 0.25, 0.5, 0.75, 0.95)]
        lin = [LineString([tuple(P), tuple(q)]) for q in pts]; Pp = Point(*P)
        if sum(self._treff('voll', s, unntak=Pp) for s in lin) >= 2:
            return 'voll'
        if sum(self._treff('mur', s) for s in lin) >= 2:
            return 'mur'
        if sum(self._treff('krone', s, unntak=Pp) for s in lin) >= 2:
            return 'tre'
        foran = []
        for q in pts:
            d = q - P; L = float(np.linalg.norm(d))
            foran.append(LineString([tuple(q - d / L * min(8.0, L)), tuple(q)]))
        if sum(self._treff('bil', s) for s in foran) >= 2:
            return 'bil'
        return None


def velg(x, F, PP, polys, tre, hinder=None, med_grunn=False):
    """Kandidatene for fasaden F, best først. hinder: Hinder (voll/mur/tre/bil stopper også). med_grunn: gir (kandidater,
    grunn), der grunn er hvorfor det best rangerte panoramaet som står foran fasaden falt ut ('ingen pano', 'for nær', 'hus' …)."""
    def fri(P, q):
        ls = LineString([tuple(P), tuple(q)])
        return not any(polys[i].intersects(ls) for i in tre.query(ls))
    topp = mone(x); a, c, n = F['a'], F['c'], F['n']; m = (a + c) / 2
    kand = []; ute = []
    for pid, P, v in PP:
        dv = P - m; d = float(np.linalg.norm(dv))
        if d < 4 or d > 45 or dv @ n < 2:
            continue
        skraa = math.degrees(math.acos(max(-1.0, min(1.0, float(dv @ n) / d))))
        if skraa > 65:
            continue
        rang = (v.get('aar') or 0, v.get('mnd') or 0, -round(skraa / 10), -abs(d - 12))
        inn = n * 0.4
        if not all(fri(P, q + inn + (m - q) * 0.03) for q in (a, c, m)):
            ute.append((rang, 'hus')); continue
        h = hinder.sjekk(P, a, c, n) if hinder is not None else None
        if h:
            ute.append((rang, h)); continue
        # hele høyden: fra bakken under fasaden til mønet, sett fra kameraet (vannrett pluss 1,5° ned). Nærmeste punkt på veggen styrer.
        naer = float(LineString([tuple(a), tuple(c)]).distance(Point(*P)))
        opp = math.degrees(math.atan2(topp - OYE, max(naer, 0.5)))
        ned = math.degrees(math.atan2(OYE, max(naer, 0.5)))
        fov = opp + ned + 2 * MARG                            # lesebildet: blikket midt i høyden (pitch fritt, Street View kan se opp)
        if fov > FOV_MAX:
            ute.append((rang, 'for nær')); continue
        fov = max(FOV_MIN, round(fov)); pitch = round(90 + (opp - ned) / 2, 1)
        # kontrollbildet (foto | modell): samme panorama og retning, vannrett (PITCH), synsvinkel som rommer høyden om mulig
        kfov = min(KFOV_MAX, max(FOV_MIN, round(2 * max(opp + (90 - PITCH), ned - (90 - PITCH)) + 2 * MARG)))
        hd = math.degrees(math.atan2(m[0] - P[0], m[1] - P[1]))
        halv_v = math.degrees(math.atan(math.tan(math.radians(fov / 2)) * BREDDE / HOYDE))
        vink = [((math.degrees(math.atan2(*(q - P))) - hd + 540) % 360) - 180 for q in (a, c)]
        hel = max(abs(t) for t in vink) <= halv_v - 3
        poeng = (v.get('aar') or 0, v.get('mnd') or 0, -round(skraa / 10), hel, -abs(d - 12))
        kand.append((poeng, dict(pano=pid, lat=v['lat'], lon=v['lon'], dato=v.get('dato'), aar=v.get('aar'), heading=round((hd + 360) % 360, 1),
                                 pitch=pitch, fov=fov, oye=OYE, kontroll=dict(pitch=PITCH, fov=kfov), avstand=round(d, 1), skraa=round(skraa), hel_bredde=hel,
                                 hoyde_m=round(topp, 2))))
    kand.sort(key=lambda k: k[0], reverse=True)
    K = [k[1] for k in kand]
    if not med_grunn:
        return K
    if K:
        return K, ''
    return K, (max(ute, key=lambda u: u[0])[1] if ute else 'ingen pano')


def main(ider):
    A = datalag.alle(); B = {x['id']: x for x in A['bygg']}
    omg = VG.Omgivelser(A['bygg'], A['veier'], A['gardsrom'])
    polys = [Polygon(b['p']).buffer(0) for b in A['bygg'] if b.get('p') and len(b['p']) > 2 and not b.get('skjul')]
    tre = STRtree(polys); PP = panoramaer(); H = Hinder(A)
    os.makedirs(os.path.join(ROT, 'kilder', 'husark', 'skudd'), exist_ok=True)
    for id_ in ider:
        x = B[id_]; skudd = []
        for F in fasader(x, omg, polys, tre):
            K = velg(x, F, PP, polys, tre, hinder=H)
            ret = (math.degrees(math.atan2(F['n'][0], F['n'][1])) + 360) % 360
            kompass = ['N', 'NØ', 'Ø', 'SØ', 'S', 'SV', 'V', 'NV'][int((ret + 22.5) // 45) % 8]
            r = dict(id=id_, del_=f"v{F['vegg']}", vegg=F['vegg'], vender=kompass, mot=F['mot'], lengde=round(F['L'], 1),
                     a=[round(float(t), 2) for t in F['a']], b=[round(float(t), 2) for t in F['c']])
            if not K:
                print(f"{id_} vegg {F['vegg']} ({kompass}, {F['L']:.1f} m mot {F['mot']}): INGEN panorama ser hele høyden"); continue
            r.update(K[0]); r['alternativer'] = [{k: v[k] for k in ('pano', 'dato', 'skraa', 'avstand', 'fov', 'hel_bredde')} for v in K[1:4]]
            skudd.append(r)
            print(f"{id_} vegg {F['vegg']} ({kompass}, {F['L']:.1f} m mot {F['mot']}): {r['pano']} {r['dato']}  {r['skraa']}° fra normalen, "
                  f"{r['avstand']} m, fov {r['fov']}, hel bredde {r['hel_bredde']}")
        json.dump(skudd, open(os.path.join(ROT, 'kilder', 'husark', 'skudd', id_ + '.json'), 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main(sys.argv[1:])
