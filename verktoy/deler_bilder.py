#!/usr/bin/env python3
"""Bildene til «sammensatte hus» (fredag-2): hus delt i egne kropper, før | etter skrått, og nærbilder av fløyer fra floy_dom.json.

    ~/sot-maskin/py/bin/python verktoy/deler_bilder.py <før-commit> --hus id … --floy id …
FØR = ut/enkel/index.html i <før-commit>, ETTER = ut/enkel/index.html nå. Skriver ~/Claude/fredag-2-hus.jpg (maks 16 hus, bare der ETTER
er synlig ulik FØR) og ~/Claude/fredag-2-floyer.jpg (DOM − DTM | FØR | ETTER, kamera 12–18 m fra fløyveggen). 1600 px brede."""
import importlib.util, json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pyproj import Transformer
from shapely.geometry import LineString, Point, Polygon
from shapely.strtree import STRtree

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT, 'verktoy'))
import datalag  # noqa: E402
import tak_dom  # noqa: E402

arg = sys.argv[1:]; fra = arg[0]
HUS = [a for a in arg[arg.index('--hus') + 1:(arg.index('--floy') if '--floy' in arg else None)]] if '--hus' in arg else []
FLOY = arg[arg.index('--floy') + 1:] if '--floy' in arg else []
UT = os.path.expanduser('~/Claude'); ARB = '/tmp/fredag-2-bilder'
PW = os.path.join(os.path.dirname(ROT), 'repo', 'node_modules', 'playwright', 'index.js')
for u in ('foer', 'etter'):
    os.makedirs(os.path.join(ARB, u), exist_ok=True)
open(os.path.join(ARB, 'foer', 'index.html'), 'wb').write(subprocess.run(['git', '-C', ROT, 'show', fra + ':ut/enkel/index.html'], capture_output=True, check=True).stdout)
open(os.path.join(ARB, 'etter', 'index.html'), 'wb').write(open(os.path.join(ROT, 'ut', 'enkel', 'index.html'), 'rb').read())

spec = importlib.util.spec_from_file_location('hent', os.path.join(ROT, 'rapport', 'hoyder', 'hent.py'))
hent = importlib.util.module_from_spec(spec); spec.loader.exec_module(hent)
T = Transformer.from_crs(3857, 4326, always_xy=True)
A = datalag.alle(); BYGG = [x for x in A['bygg'] if not x.get('skjul') and len(x.get('p') or []) > 2]
IND = {x['id']: x for x in BYGG}; POL = [Polygon(x['p']).buffer(0) for x in BYGG]; TRE = STRtree(POL)
topp = [x['h'] + max([q[2] for f in x.get('tak2') or [] for q in f] or [0]) * (x.get('th') or 1) for x in BYGG]


def kamera(navn, maal, ut, oye, avst, z, id_, vinkler, fov):
    """Kameraet står avst m fra punktet maal, i retning ut (dreid med den vinkelen som gir minst bygg i veien), og ser på høyden z."""
    best = None
    for v in vinkler:
        for d in avst:
            r = math.radians(v); u = np.array([ut[0] * math.cos(r) - ut[1] * math.sin(r), ut[0] * math.sin(r) + ut[1] * math.cos(r)])
            q = np.array(maal) + u * d; S = LineString([q, np.array(maal) + u * 0.5]); kost = abs(v) / 200
            for i in TRE.query(S.buffer(1)):
                if BYGG[i]['id'].split('~')[0] == id_:
                    if POL[i].buffer(1).contains(Point(*q)):
                        kost += 50
                    continue
                I = S.buffer(1).intersection(POL[i])
                if I.is_empty:
                    continue
                s = Point(*q).distance(I) / d; zl = oye + (z - oye) * s          # synslinja i høyden der bygget står
                if topp[i] > zl - 0.5:
                    kost += 5 + I.area / 20
            if best is None or kost < best[0]:
                best = (kost, q, u, d)
    _, q, u, d = best
    lon, lat = T.transform(hent.X0 + q[0] * hent.S, hent.Y0 + q[1] * hent.S)
    return dict(navn=navn, lat=float(lat), lon=float(lon), heading=math.degrees(math.atan2(-u[0], -u[1])) % 360,
                pitch=math.degrees(math.atan2(d, oye - z)), fov=fov, oye=oye)


pkt = []
for id_ in HUS:
    kr = [x for x in BYGG if x['id'].split('~')[0] == id_]
    U = [Polygon(x['p']).buffer(0) for x in kr]; c = np.mean([[g.centroid.x, g.centroid.y] for g in U], axis=0)
    a = datalag.husark_alle().get(id_) or {}; n = np.zeros(2)
    for F in a.get('fasader') or []:
        if F.get('venstre') and F.get('hoyre'):
            (_, _), _, nn, L = datalag._fasade_ramme(F); n += np.array(nn) * L
    if np.linalg.norm(n) < 1:
        n = np.array([0.5, -1.0])
    n = n / np.linalg.norm(n); r = max(g.distance(Point(*c)) + math.sqrt(g.area) for g in U)
    avst = [max(22, r * 1.9)]
    pkt.append(kamera(id_ + '-hus', c, n, max(17, r * 1.3), avst, 3.0, id_, (0, 20, -20, 35, -35, 50, -50), 50))
FD = json.load(open(os.path.join(ROT, 'kilder', 'husregister', 'floy_dom.json'), encoding='utf8'))['hus']
for id_ in FLOY:
    R = FD[id_]; f = max(R['floyer'], key=lambda f: f['b'])
    E0, E1 = np.array(R['ende_xy'], float); u = (E1 - E0) / np.linalg.norm(E1 - E0); w = np.array([-u[1], u[0]]); n = w * f['side']
    m = (E0 + E1) / 2 + u * f['s'] + n * R['B'] / 2
    pkt.append(kamera(id_ + '-floy', m, n, R['mone'] + 2.5, [15, 13, 17, 18, 12], R['takfot'], id_, (0, 15, -15, 30, -30, 45, -45, 60, -60), 60))
env = dict(os.environ, PW_GPU='1', PW_MODUL=PW, BREDDE='1000', HOYDE='640', PATH='/usr/local/bin:' + os.environ.get('PATH', ''))
for u in ('foer', 'etter'):
    d = os.path.join(ARB, u); pf = os.path.join(d, 'standpunkter.json'); json.dump(pkt, open(pf, 'w'))
    q = subprocess.run(['node', os.path.join(ROT, 'verktoy', 'gatekamera.mjs'), os.path.join(d, 'index.html'), pf, d], cwd=ROT, env=env, capture_output=True, text=True)
    print(u, 'exit', q.returncode, (q.stdout + q.stderr)[-200:].replace('\n', ' / '), flush=True)

F_ = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 15)


def les(u, navn, w, h):
    return Image.open(os.path.join(ARB, u, navn + '.png')).convert('RGB').resize((w, h))


def merke(d, x, y, t):
    d.text((x + 6, y + 4), t, fill=(255, 255, 255), font=F_, stroke_width=2, stroke_fill=(0, 0, 0))


def ulik(id_):
    a, b = (np.asarray(les(u, id_ + '-hus', 500, 320).convert('L'), float) for u in ('foer', 'etter'))
    return float((np.abs(a - b) > 12).mean())          # husene utenfor Gamlebyen er tegnet lyst: lav grense


if HUS:
    an = {i: ulik(i) for i in HUS}; med = [i for i in HUS if an[i] > 0.005][:16]
    print('utelatt (ikke synlig ulik):', [i for i in HUS if i not in med])
    pw, ph, t = 396, 253, 24; rad = (len(med) + 1) // 2
    a = Image.new('RGB', (4 * pw + 16, rad * (ph + t + 4)), (250, 250, 248)); d = ImageDraw.Draw(a)
    for j, i in enumerate(med):
        x0, y0 = (j % 2) * (2 * pw + 12), (j // 2) * (ph + t + 4)
        for k, (u, m) in enumerate((('foer', 'FØR'), ('etter', 'ETTER'))):
            a.paste(les(u, i + '-hus', pw, ph), (x0 + k * (pw + 4), y0)); merke(d, x0 + k * (pw + 4), y0, m)
        navn = (IND[i].get('navn') or (datalag.husark_alle().get(i) or {}).get('navn') or '')
        d.text((x0 + 4, y0 + ph + 3), f'{i}  {navn}'[:88], fill=(20, 20, 20), font=F_)
    a.save(os.path.join(UT, 'fredag-2-hus.jpg'), quality=85); print('hus', a.size, len(med))

if FLOY:
    HO = tak_dom.Hoyde(); pw, ph, t = 530, 339, 24
    a = Image.new('RGB', (3 * pw + 8, len(FLOY) * (ph + t + 4)), (250, 250, 248)); d = ImageDraw.Draw(a)
    for j, i in enumerate(FLOY):
        R = FD[i]; f = max(R['floyer'], key=lambda f: f['b']); y0 = j * (ph + t + 4)
        E0, E1 = np.array(R['ende_xy'], float); u = (E1 - E0) / np.linalg.norm(E1 - E0); w = np.array([-u[1], u[0]]); c = (E0 + E1) / 2
        L, B = R['L'] + 6, R['B'] + 6
        S_, T_ = np.meshgrid(np.arange(-L / 2, L / 2, 0.25), np.arange(-B / 2, B / 2, 0.25))
        Z = HO.z(*np.moveaxis(HO.utm(np.stack([c[0] + u[0] * S_ + w[0] * T_, c[1] + u[1] * S_ + w[1] * T_], -1)), -1, 0))
        g = np.clip((np.nan_to_num(Z) - R['takfot'] + 1) / (R['mone'] - R['takfot'] + 2), 0, 1)
        im = Image.fromarray((g[::-1] * 255).astype(np.uint8)).convert('RGB'); k = min(pw / im.width, ph / im.height)
        im = im.resize((int(im.width * k), int(im.height * k)), Image.NEAREST); dd = ImageDraw.Draw(im)
        px = lambda s, q: ((s + L / 2) / 0.25 * k, im.height - (q + B / 2) / 0.25 * k)
        q0, q1 = f['side'] * (R['B'] / 2 + 0.6), f['side'] * (R['B'] / 2 - 2.5)
        (xa, ya), (xb, yb) = px(f['s'] - f['b'] / 2, q0), px(f['s'] + f['b'] / 2, q1)
        dd.rectangle([min(xa, xb), min(ya, yb), max(xa, xb), max(ya, yb)], outline=(230, 40, 30), width=3)
        a.paste(im, ((pw - im.width) // 2, y0 + (ph - im.height) // 2)); merke(d, 0, y0, 'DOM − DTM, fløyen i rødt')
        for k_, (uu, m) in enumerate((('foer', 'FØR'), ('etter', 'ETTER')), 1):
            a.paste(les(uu, i + '-floy', pw, ph), (k_ * (pw + 4), y0)); merke(d, k_ * (pw + 4), y0, m)
        d.text((4, y0 + ph + 3), f"{i}  {IND[i].get('navn') or ''}  fløy b {f['b']} m, takfot {f['takfot']}, spiss {f['spiss']}, hovedtak {R['takfot']}/{R['mone']}, "
                                 f"{f['over_tak']} m over taket, på: {f.get('paa')}", fill=(20, 20, 20), font=F_)
    a.save(os.path.join(UT, 'fredag-2-floyer.jpg'), quality=85); print('floyer', a.size)
