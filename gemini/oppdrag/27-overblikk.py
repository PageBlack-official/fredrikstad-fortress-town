#!/usr/bin/env python3
"""114 Mormors, etterkontroll (Vegar 02.12 20:20: «her har det skjedd mye rart»): hvert av de godkjente husene sett OVENFRA,
foer (ut/lest-naa) og etter (ut/lest). -> ~/Claude/114-oven-1.jpg ... (10 hus per ark, FOER | ETTER)."""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
H = os.path.expanduser('~/sot-maskin/gemini-test'); G = os.path.expanduser('~/sot-maskin/gemini-ligner')
sys.path.insert(0, G); os.chdir(G)
import datalag
lon0, lat0 = 10.95252437079319, 59.20330378706319


def til_ll(x, y):
    lon, lat = lon0, lat0
    for _ in range(8):
        fx, fy = datalag.til_modell(lon, lat); h = 1e-6
        ax, ay = datalag.til_modell(lon + h, lat); bx, by = datalag.til_modell(lon, lat + h)
        j11, j21, j12, j22 = (ax - fx) / h, (ay - fy) / h, (bx - fx) / h, (by - fy) / h
        det = j11 * j22 - j12 * j21; dx, dy = x - fx, y - fy
        lon += (dx * j22 - dy * j12) / det; lat += (dy * j11 - dx * j21) / det
    return lat, lon


def retning(la1, lo1, la2, lo2):
    r = math.pi / 180
    y = math.sin((lo2 - lo1) * r) * math.cos(la2 * r)
    x = math.cos(la1 * r) * math.sin(la2 * r) - math.sin(la1 * r) * math.cos(la2 * r) * math.cos((lo2 - lo1) * r)
    return (math.degrees(math.atan2(y, x)) + 360) % 360


res = json.load(open(os.path.join(H, 'dom', 'resultat.json')))
ider = sys.argv[1:] or sorted(i for i, v in res.items() if v['dom'] == 'inn')
foer = json.load(open(os.path.join(H, 'oppdrag', '26-foer.json')))['bygg']
vink = float(os.environ.get('VINKEL', '225'))
pkt = []
for i in ider:
    p = json.loads(foer[i])['p']
    cx, cy = sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)
    diag = max(math.hypot(q[0] - cx, q[1] - cy) for q in p) * 2
    d = max(30.0, 1.5 * diag)
    kx, ky = cx + d * math.cos(math.radians(vink)), cy + d * math.sin(math.radians(vink))
    la, lo = til_ll(kx, ky); mla, mlo = til_ll(cx, cy)
    pkt.append(dict(navn=i, lat=la, lon=lo, heading=round(retning(la, lo, mla, mlo), 1), pitch=55, fov=50, oye=round(d * 0.7, 1)))
env = dict(os.environ, PW_GPU='1', PW_MODUL=os.path.join(os.path.dirname(H), 'repo', 'node_modules', 'playwright', 'index.js'), BREDDE='800', HOYDE='600', PATH='/usr/local/bin:' + os.environ.get('PATH', ''))
navn = os.environ.get('NAVN', 'oven')
for mappe in ('lest-naa', 'lest'):
    ut = os.path.join(H, 'dom', navn + '-' + mappe); os.makedirs(ut, exist_ok=True)
    pf = os.path.join(ut, 'standpunkter.json'); json.dump(pkt, open(pf, 'w'))
    r = subprocess.run(['node', os.path.join(G, 'verktoy', 'gatekamera.mjs'), os.path.join(G, 'ut', mappe, 'index.html'), pf, ut], cwd=G, env=env, capture_output=True, text=True)
    print(mappe, 'exit', r.returncode, flush=True)
f = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 22)
pw, ph, topp, per = 450, 338, 30, 10
for s in range(0, len(ider), per):
    del_ = ider[s:s + per]; rader = (len(del_) + 1) // 2
    ark = Image.new('RGB', (pw * 4 + 30, (ph + topp + 6) * rader), (250, 250, 248)); t = ImageDraw.Draw(ark)
    for n, i in enumerate(del_):
        x0, y = (n % 2) * (2 * pw + 20), (n // 2) * (ph + topp + 6)
        for c, (m, tekst) in enumerate((('lest-naa', 'FOER  ' + i), ('lest', 'ETTER'))):
            sti = os.path.join(H, 'dom', navn + '-' + m, i + '.png')
            t.text((x0 + c * (pw + 5) + 4, y + 4), tekst, fill=(20, 20, 20), font=f)
            if os.path.exists(sti):
                ark.paste(Image.open(sti).convert('RGB').resize((pw, ph)), (x0 + c * (pw + 5), y + topp))
    ut = os.path.expanduser('~/Claude/114-%s-%d.jpg' % (navn, s // per + 1)); ark.save(ut, quality=85); print('ARK', ut, ark.size)
