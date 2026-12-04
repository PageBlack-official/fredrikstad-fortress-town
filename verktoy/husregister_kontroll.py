#!/usr/bin/env python3
"""Kontrollen for husregisteret (PAG-1738 punkt 5, Vegar 21.11: «kontrollen er målt, ikke dømt»).

    python3 verktoy/husregister_kontroll.py <id> [<id> …]     -> kilder/husregister/kontroll/<id>.json (+ bevis i rapport/husregister/kontroll/, lokalt)
    python3 verktoy/husregister_kontroll.py hendelser         alle husene med ubehandlede hendelser fra vakta

Per fasade i husarket: huset projiseres inn i fotoet arket er lest fra (samme kamera: posisjon, retning, pitch og synsvinkel fra
Street View-lenka), og avviket måles i tall. Ingen render: modellens trær og naboer står ikke i veien, og det er arkets mål som prøves.
  1. Registrering. Googles posisjon ligger 1–3 m feil (LESMEG «Husark»). Hele fasaden flyttes og skaleres i bildet (± 48 px,
     0,9–1,1) til kantene i fotoet passer best med vinduenes og dørenes rammer (kantstyrke langs rammene). Dette er kameraets
     feil, ikke husets, og den rettes én gang for hele fasaden.
  2. Elementene. Hvert vindu, hver dør og port søkes for seg ± 0,8 m langs veggen og i høyden fra den registrerte plassen; der
     rammene passer best, er målt plass. Avviket står i meter (du langs veggen, dz i høyden). Et element der fotoet ikke har
     klare kanter (kontrast under grensen: tre, skygge, bil foran), er «ikke sett» og teller ikke.
  3. Takfoten (langsider: der taket har takfot over veggen). Langs fasaden søkes høyden der fargen skifter mest fra vegg til tak
     (0,3 m under mot 0,3 m over), ± 1,2 m rundt arkets takfot; avviket i meter.
  4. Veggfargen. Median i Lab av veggpikslene (fasaden minus elementene, minus grønt og himmel), mot arkets veggfarge. Avviket
     er kuløren (ΔE i a*b*); sol og skygge flytter mest lysheten, som står for seg (dL) og ikke gir rødt.
Grensene (GRENSE): over grensen er huset rødt i registeret.
Bildene ligger bare lokalt (kilder/arkiv/<id>/, rapport/hus*/sv/; Street View legges aldri i git eller i det som publiseres).
"""
import glob, json, math, os, sys, time
import numpy as np
from PIL import Image, ImageDraw

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT)
import datalag, husregister as HR  # noqa: E402

GRENSE = dict(element_m=0.5, takfot_m=0.5, dE=15.0, andel_elementer=0.34)
# Når målingen er god nok til å gi en dom (ellers «kan ikke måles», og huset står som ukontrollert, aldri grønt eller rødt):
# vannrett bilde med vanlig synsvinkel (vidvinkel tett på veggen er ikke rettlinjet nok, LESMEG «Husark»), registreringen
# flyttet fasaden høyst 1,5 m, og minst 3 elementer er sett. Fargen dømmes bare når veggen i fotoet ikke ligger i dyp skygge.
KVALITET = dict(fov_maks=75, pitch_maks=3.0, registrering_m=1.5, elementer_min=3, L_min=35)
KDIR = os.path.join(HR.REG_DIR, 'kontroll')
BEVIS = os.path.join(ROT, 'rapport', 'husregister', 'kontroll')
UI_TOPP, UI_BUNN = 0, 0                   # Street View-skjermbildet har knapper; elementer under dem blir «ikke sett» av kontrasten


def bildemapper():
    ekstra = [p for p in os.environ.get('HUSREGISTER_BILDER', '').split(',') if p]
    return ekstra + [os.path.join(ROT, 'rapport', d, 'sv') for d in ('hus2', 'hus')]


def finn_bilde(id_, del_):
    """(fil, standpunkt) for fotoet del_ av huset: kontrollbildet (<del>k, vannrett) foran lesebildet."""
    for d in [os.path.join(ROT, 'kilder', 'arkiv', id_)] + bildemapper():
        hent = {}
        for f in glob.glob(os.path.join(d, 'hent-*.json')) + glob.glob(os.path.join(d, 'standpunkter*.json')):
            try:
                j = json.load(open(f))
            except Exception:
                continue
            if isinstance(j, dict):
                hent.update(j)
        for navn in (f'{id_}-{del_}k', f'{id_}-{del_}'):
            fil = os.path.join(d, navn + '.jpg')
            if os.path.exists(fil):
                s = hent.get(navn) or _standpunkt_modell(d, navn)
                if s:
                    return fil, s
    return None, None


def _standpunkt_modell(d, navn):
    p = os.path.join(os.path.dirname(d), 'modell', navn + '.json')
    if os.path.exists(p):
        m = json.load(open(p)); s = dict(m['standpunkt']); s['bakke'] = m['kamera'].get('bakke'); return s
    return None


class Kamera:
    def __init__(self, s, bakke, W, H):
        self.x, self.y = datalag.til_modell(s['lon'], s['lat'])
        self.z = (s.get('bakke') if s.get('bakke') is not None else bakke) + s.get('oye', 2.5)
        h, t = math.radians(s['heading']), math.radians(s.get('pitch', 90) - 90)
        self.f = np.array([math.sin(h) * math.cos(t), math.cos(h) * math.cos(t), math.sin(t)])
        self.r = np.array([math.cos(h), -math.sin(h), 0.0])
        self.u = np.cross(self.r, self.f)
        self.W, self.H = W, H
        self.fp = (H / 2) / math.tan(math.radians(s.get('fov', 75)) / 2)     # fov i lenka er loddrett (gatekamera.mjs, målt 07.11)

    def __call__(self, P):
        d = np.array(P, float) - (self.x, self.y, self.z); zc = d @ self.f
        if zc <= 0.3:
            return None
        return np.array([self.W / 2 + (d @ self.r) / zc * self.fp, self.H / 2 - (d @ self.u) / zc * self.fp])


def lab(rgb):
    c = np.asarray(rgb, float) / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def kanter(g):
    gx = np.zeros_like(g); gy = np.zeros_like(g)
    gx[:, 1:-1] = np.abs(g[:, 2:] - g[:, :-2]); gy[1:-1, :] = np.abs(g[2:, :] - g[:-2, :])
    return gx, gy


def _linjer(gx, gy, q):
    H, W = gx.shape; s = 0.0; n = 0
    for (a, b), G in (((q[0], q[3]), gx), ((q[1], q[2]), gx), ((q[0], q[1]), gy), ((q[3], q[2]), gy)):
        L = max(2, int(np.hypot(*(b - a))))
        t = np.linspace(0, 1, L)
        xs = np.clip((a[0] + (b[0] - a[0]) * t).astype(int), 0, W - 1); ys = np.clip((a[1] + (b[1] - a[1]) * t).astype(int), 0, H - 1)
        s += float(G[ys, xs].sum()); n += L
    return s / max(n, 1)


def ramme_poeng(gx, gy, q):
    """Kantstyrke langs rammen til et element (firkant q: 4 punkter i bildet) minus kantstyrken i en ring utenfor (rammen
    1,35 ganger så stor). Tekstur (taktegl, panel, løv) har kanter overalt og gir null; et vindu i en rolig vegg gir mye."""
    m = q.mean(0)
    return _linjer(gx, gy, q) - _linjer(gx, gy, (q - m) * 1.35 + m)


def kontroller_fasade(a, F, fil, s, bakke, x=None):
    im = Image.open(fil).convert('RGB'); W, H = im.size
    A = np.asarray(im, float); g = A.mean(2)
    gx, gy = kanter(g)
    K = Kamera(s, bakke, W, H)
    (ax, ay), (bx, by) = F['venstre'], F['hoyre']; L = math.hypot(bx - ax, by - ay); ex, ey = (bx - ax) / L, (by - ay) / L
    z0 = bakke; tf = a['hus']['takfot']

    def P(u, z):
        return (ax + ex * u, ay + ey * u, z0 + z)
    el = [e for e in F['elementer'] if e.get('form') in ('vindu', 'dor', 'aapning', 'port') and 'z' in e and 'h' in e]

    def boks(e, du=0.0, dz=0.0, T=None):
        q = [K(P(e['u'] + du + sx * e['b'] / 2, e['z'] + dz + zz)) for sx, zz in ((-1, 0), (1, 0), (1, e['h']), (-1, e['h']))]
        if any(p is None for p in q):
            return None
        q = np.array(q)
        return T(q) if T else q
    midt = K(P(L / 2, tf / 2))
    if midt is None or not el:
        return dict(navn=F['navn'], bilde=os.path.basename(fil), status='ikke sett (fasaden er bak kameraet eller uten elementer)')

    def T_(dx, dy, sk):
        return lambda q: (q - midt) * sk + midt + (dx, dy)
    # 1. registrering: hele fasaden (kameraets feil)
    best = (-1, 0, 0, 1)
    for sk in (0.9, 0.95, 1.0, 1.05, 1.1):
        for dx in range(-48, 49, 4):
            for dy in range(-48, 49, 4):
                T = T_(dx, dy, sk); p = 0.0
                for e in el:
                    q = boks(e, T=T)
                    if q is not None:
                        p += ramme_poeng(gx, gy, q)
                if p > best[0]:
                    best = (p, dx, dy, sk)
    _, dx, dy, sk = best
    for ddx in range(-5, 6):          # fin
        for ddy in range(-5, 6):
            T = T_(dx + ddx, dy + ddy, sk); p = sum(ramme_poeng(gx, gy, q) for q in (boks(e, T=T) for e in el) if q is not None)
            if p > best[0]:
                best = (p, dx + ddx, dy + ddy, sk)
    _, dx, dy, sk = best; T = T_(dx, dy, sk)
    # meter per piksel ved fasaden (til å regne registreringen om til meter)
    p0, p1 = T(np.array([K(P(0, 0)), K(P(L, 0))]))
    m_px = L / max(1.0, float(np.hypot(*(p1 - p0))))
    bakgrunn = float(np.median(np.hypot(gx, gy))) + 1.0
    # 2. elementene
    res = []
    for e in el:
        q0 = boks(e, T=T)
        if q0 is None:
            res.append(dict(form=e['form'], u=e['u'], z=e['z'], sett=False)); continue
        bp = (ramme_poeng(gx, gy, q0), 0.0, 0.0)
        for du in np.arange(-0.8, 0.81, 0.1):
            for dz in np.arange(-0.8, 0.81, 0.1):
                q = boks(e, du, dz, T)
                if q is not None:
                    p = ramme_poeng(gx, gy, q)
                    if p > bp[0]:
                        bp = (p, float(du), float(dz))
        sett = bp[0] > 1.5 * bakgrunn and min(q0[:, 1]) > UI_TOPP
        res.append(dict(form=e['form'], type=e.get('type'), u=e['u'], z=e['z'], sett=bool(sett), du=round(bp[1], 2), dz=round(bp[2], 2),
                        avvik=round(math.hypot(bp[1], bp[2]), 2), kontrast=round(bp[0] / max(bakgrunn, 1e-6), 1)))
    # 3. takfoten: der veggfargen slutter og taket begynner (størst fargeskille mellom 0,3 m under og 0,3 m over), ± 1,2 m.
    # Bare der taket faktisk har takfot over veggen (langsida); en gavl går til mønet og har ingen vannrett takfot.
    tk = None
    nx_, ny_ = ey, -ex
    t_inn = datalag.tak_t(x, ax + ex * L / 2 - nx_ * 0.4, ay + ey * L / 2 - ny_ * 0.4) if x else None
    if t_inn is not None and t_inn < 0.5:
        prof = []
        Lb = lab(A)
        for dzt in np.arange(-1.2, 1.21, 0.05):
            d_ = []
            for u in np.linspace(0.1 * L, 0.9 * L, 40):
                o, n_ = K(P(u, tf + dzt + 0.3)), K(P(u, tf + dzt - 0.3))
                if o is None or n_ is None:
                    continue
                o, n_ = T(np.array([o]))[0], T(np.array([n_]))[0]
                if 0 <= o[0] < W and 0 <= o[1] < H and 0 <= n_[0] < W and 0 <= n_[1] < H:
                    d_.append(float(np.linalg.norm(Lb[int(o[1]), int(o[0])] - Lb[int(n_[1]), int(n_[0])])))
            prof.append((float(np.median(d_)) if len(d_) >= 8 else 0.0, float(dzt)))
        if prof and max(prof)[0] > 8:
            tk = round(max(prof)[1], 2)
    # 4. veggfargen
    mask = Image.new('L', (W, H), 0); dm = ImageDraw.Draw(mask)
    vegg = T(np.array([K(P(u, z)) for u, z in ((0.05 * L, 0.3), (0.95 * L, 0.3), (0.95 * L, tf - 0.3), (0.05 * L, tf - 0.3))]))
    dm.polygon([tuple(p) for p in vegg], fill=255)
    for e in el:
        q = boks(e, T=T)
        if q is not None:
            dm.polygon([tuple(p) for p in q], fill=0)
    M = np.asarray(mask) > 0
    R, G, B = A[..., 0], A[..., 1], A[..., 2]
    M &= ~((G > R + 10) & (G > B + 10)) & ~((B > R + 15) & (B > 150))      # grønt (trær, gress) og himmel ut
    dE = None; dL = None; foto_rgb = None
    if M.sum() > 200:
        foto_rgb = [int(v) for v in np.median(A[M], 0)]
        lf, la_ = lab(foto_rgb), lab(a['hus']['vegg'])
        dE = round(float(np.linalg.norm(lf[1:] - la_[1:])), 1)      # kulør (a*, b*): sol og skygge flytter mest lysheten
        dL = round(float(lf[0] - la_[0]), 1)
    sett_el = [r for r in res if r.get('sett')]
    reg_m = math.hypot(dx, dy) * m_px
    hindre = []
    if s.get('fov', 75) > KVALITET['fov_maks']: hindre.append(f"vidvinkel (fov {s.get('fov')})")
    if abs(s.get('pitch', 90) - 90) > KVALITET['pitch_maks']: hindre.append(f"skrått bilde (pitch {s.get('pitch')})")
    if reg_m > KVALITET['registrering_m']: hindre.append(f"registreringen flyttet fasaden {reg_m:.1f} m")
    if len(sett_el) < KVALITET['elementer_min']: hindre.append(f"bare {len(sett_el)} elementer sett")
    utenfor = [r for r in sett_el if r['avvik'] > GRENSE['element_m']]
    rod = []
    if hindre:
        sett_el, utenfor, tk = [], [], None
    if dE is not None and (hindre or lab(foto_rgb)[0] < KVALITET['L_min']):
        dE = None
    if sett_el and len(utenfor) / len(sett_el) > GRENSE['andel_elementer']:
        rod.append(f"{len(utenfor)} av {len(sett_el)} elementer står over {GRENSE['element_m']} m fra fotoet")
    if tk is not None and abs(tk) > GRENSE['takfot_m']:
        rod.append(f"takfoten {tk:+.2f} m fra fotoets kant")
    if dE is not None and dE > GRENSE['dE']:
        rod.append(f"veggfargen ΔE(a*b*) {dE}")
    ut = dict(navn=F['navn'], bilde=os.path.basename(fil), registrering=dict(dx=dx, dy=dy, skala=sk, m=round(math.hypot(dx, dy) * m_px, 2)),
              elementer=res, sett=len(sett_el), median_avvik_m=round(float(np.median([r['avvik'] for r in sett_el])), 2) if sett_el else None,
              takfot_avvik_m=tk, kan_ikke_maales=hindre, vegg_foto=foto_rgb, vegg_ark=a['hus']['vegg'], dE=dE, dL=dL, rod=rod)
    # bevis (lokalt)
    os.makedirs(BEVIS, exist_ok=True)
    d = ImageDraw.Draw(im)
    d.polygon([tuple(p) for p in vegg], outline=(255, 0, 0))
    for e, r in zip(el, res):
        q = boks(e, T=T)
        if q is None:
            continue
        d.polygon([tuple(p) for p in q], outline=(255, 255, 0))
        if r.get('sett'):
            d.polygon([tuple(p) for p in boks(e, r['du'], r['dz'], T)], outline=(0, 255, 0) if r['avvik'] <= GRENSE['element_m'] else (255, 0, 0))
    im.save(os.path.join(BEVIS, f"{a['id']}-{F['navn']}.jpg"), quality=85)
    return ut


def kontroller(id_):
    ark = datalag.husark_ark().get(id_)
    if not ark:
        return dict(id=id_, status='ingen godkjent husark: ingenting å kontrollere mot ennå')
    x = next(b for b in datalag.alle()['bygg'] if b['id'] == id_)
    bakke = 0.0
    fas = []
    for F in ark['fasader']:
        dels = [d.strip() for d in str(F.get('bilde') or '').replace(' og ', ',').split(',') if d.strip()]
        fil = s = None
        for del_ in dels:
            fil, s = finn_bilde(id_, del_)
            if fil:
                break
        if not fil:
            fas.append(dict(navn=F['navn'], status=f"fotoet ({F.get('bilde')}) finnes ikke lokalt (kilder/arkiv/{id_}/)")); continue
        fas.append(kontroller_fasade(ark, F, fil, s, bakke, x))
    rod = [f"{f['navn']}: {r}" for f in fas for r in f.get('rod') or []]
    kontrollert = [f for f in fas if 'rod' in f and not f.get('kan_ikke_maales')]
    ut = dict(id=id_, navn=x.get('navn'), dato=time.strftime('%Y-%m-%d'), grenser=GRENSE, kvalitet=KVALITET, fasader=fas,
              rod=bool(rod), grunn=rod, kontrollert=len(kontrollert), av=len(fas), alle_maalt=len(kontrollert) == len(fas))
    if not kontrollert:
        ut['status'] = 'ingen fasade kunne måles (foto mangler eller holder ikke: se kan_ikke_maales per fasade)'
    elif not rod and len(kontrollert) < len(fas):
        ut['status'] = f'grønn på {len(kontrollert)} av {len(fas)} fasader; resten kan ikke måles (huset står som ukontrollert)'
    return ut


def main(ids):
    os.makedirs(KDIR, exist_ok=True)
    if ids == ['hendelser']:
        H = json.load(open(os.path.join(HR.REG_DIR, 'hendelser.json'))) if os.path.exists(os.path.join(HR.REG_DIR, 'hendelser.json')) else {'hendelser': []}
        ids = sorted({h['id'] for h in H['hendelser'] if not h.get('behandlet')})
    for id_ in ids:
        k = kontroller(id_)
        if 'fasader' in k:
            json.dump(k, open(os.path.join(KDIR, id_ + '.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
        print(f"{id_} {k.get('navn') or ''}: " + (('RØDT ' + '; '.join(k['grunn'])) if k.get('rod') else k.get('status') or f"grønn ({k['kontrollert']} av {k['av']} fasader)"))
        for f in k.get('fasader', []):
            if 'rod' in f:
                print(f"   {f['navn']} ({f['bilde']}): {'KAN IKKE MÅLES: ' + ', '.join(f['kan_ikke_maales']) + '; ' if f['kan_ikke_maales'] else ''}registrering {f['registrering']['m']} m, {f['sett']}/{len(f['elementer'])} elementer sett, "
                      f"median avvik {f['median_avvik_m']} m, takfot {f['takfot_avvik_m']} m, ΔE {f['dE']} (foto {f['vegg_foto']} / ark {f['vegg_ark']})")
            else:
                print(f"   {f['navn']}: {f.get('status')}")


if __name__ == '__main__':
    main(sys.argv[1:])
