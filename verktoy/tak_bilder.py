#!/usr/bin/env python3
"""Bildene til «tak for hele byen» (tak-hele-byen-16122026): tegningen fra kartet før | etter, ingen gatebilder.

    ~/sot-maskin/py/bin/python verktoy/tak_bilder.py <før-commit> [utmappe=~/Claude]
FØR = ut/enkel/index.html i <før-commit>, ETTER = ut/enkel/index.html nå. Leser kilder/tak-dom-ender.json og rapport/tak-dom/liste.md.
Skriver tak-hele-byen-oversikt.jpg (hele Gamlebyen skrått ovenfra fra to himmelretninger), tak-hele-byen-hus-<n>.jpg (de 36 med
størst endring, 12 per ark) og tak-hele-byen-kontroll.jpg (12 tilfeldige: DOM − DTM i husets akser | etter ovenfra)."""
import importlib.util, json, math, os, random, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT, 'verktoy'))
PW = os.path.join(os.path.dirname(ROT), 'repo', 'node_modules', 'playwright', 'index.js')
fra = sys.argv[1]; UT = os.path.expanduser(sys.argv[2] if len(sys.argv) > 2 else '~/Claude')
ARB = '/tmp/tak-hele-byen'
for u in ('foer', 'etter'):
    os.makedirs(os.path.join(ARB, u), exist_ok=True)
open(os.path.join(ARB, 'foer', 'index.html'), 'wb').write(subprocess.run(['git', '-C', ROT, 'show', fra + ':ut/enkel/index.html'], capture_output=True, check=True).stdout)
open(os.path.join(ARB, 'etter', 'index.html'), 'wb').write(open(os.path.join(ROT, 'ut', 'enkel', 'index.html'), 'rb').read())

spec = importlib.util.spec_from_file_location('hent', os.path.join(ROT, 'rapport', 'hoyder', 'hent.py'))
hent = importlib.util.module_from_spec(spec); spec.loader.exec_module(hent)
from pyproj import Transformer  # noqa: E402
T = Transformer.from_crs(3857, 4326, always_xy=True)


def ll(x, y):
    lon, lat = T.transform(hent.X0 + x * hent.S, hent.Y0 + y * hent.S)
    return float(lat), float(lon)


def kamera(navn, cx, cy, heading, pitch, oye, fov=60):
    d = oye * math.tan(math.radians(pitch))
    hx, hy = math.sin(math.radians(heading)), math.cos(math.radians(heading))
    lat, lon = ll(cx - hx * d, cy - hy * d)
    return dict(navn=navn, lat=lat, lon=lon, heading=heading, pitch=pitch, fov=fov, oye=oye)


R = json.load(open(os.path.join(ROT, 'kilder', 'tak-dom-ender.json'), encoding='utf8'))['hus']
TD = json.load(open(os.path.join(ROT, 'kilder', 'husregister', 'tak_dom.json'), encoding='utf8'))['hus']
liste = {}
for l in open(os.path.join(ROT, 'rapport', 'tak-dom', 'liste.md'), encoding='utf8'):
    c = [s.strip() for s in l.strip().strip('|').split('|')]
    if len(c) == 5 and c[0] in R:
        liste[c[0]] = c
VEKT = {('gavl', 'valm'): 2, ('valm', 'gavl'): 2}


def endring(id_):
    f, e = liste[id_][2].split('/'), liste[id_][3].split('/')
    return sum(VEKT.get((a, b), 1) for a, b in zip(f, e) if a != b) * TD[id_]['L']


def midt(id_):
    E = np.array([E['xy'] for E in R[id_]['ender']])
    return E.mean(0), E[1] - E[0]


topp = sorted(R, key=endring, reverse=True)[:36]
random.seed(16122026)
kontroll = random.sample(sorted(R), 12)
pkt = []
# hele Gamlebyen: midten av husene som er endret, fra sørvest og nordøst
alle = np.array([midt(i)[0] for i in R]); c = alle.mean(0)
for h in (35, 215):
    pkt.append(kamera(f'oversikt-{h}', c[0], c[1], h, 55, 420, fov=55))
for i in set(topp) | set(kontroll):
    m, v = midt(i)
    # skrått ovenfra, fra siden så begge endene synes (på tvers av mønet, 30° vridd)
    h = (math.degrees(math.atan2(v[0], v[1])) + 90 + 30) % 360
    s = max(TD[i]['L'], 12)
    pkt.append(kamera(i + '-skraa', m[0], m[1], h, 55, min(s * 1.1, 40), fov=50))
    pkt.append(kamera(i + '-oven', m[0], m[1], (math.degrees(math.atan2(v[0], v[1]))) % 360, 1, min(s * 2.0, 70), fov=50))
env = dict(os.environ, PW_GPU='1', PW_MODUL=PW, BREDDE='1000', HOYDE='640', PATH='/usr/local/bin:' + os.environ.get('PATH', ''))
for u in ('foer', 'etter'):
    d = os.path.join(ARB, u); pf = os.path.join(d, 'standpunkter.json'); json.dump(pkt, open(pf, 'w'))
    if u == 'foer':
        valgt = [p['navn'] for p in pkt if not p['navn'].endswith('-oven')]
        json.dump([p for p in pkt if p['navn'] in valgt], open(pf, 'w'))
    q = subprocess.run(['node', os.path.join(ROT, 'verktoy', 'gatekamera.mjs'), os.path.join(d, 'index.html'), pf, d], cwd=ROT, env=env,
                       capture_output=True, text=True)
    print(u, 'exit', q.returncode, (q.stdout + q.stderr)[-300:].replace('\n', ' / '), flush=True)

F = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 15)
FS = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 13)


def bilde(s, w, h):
    return Image.open(s).convert('RGB').resize((w, h)) if os.path.exists(s) else Image.new('RGB', (w, h), (200, 60, 60))


# oversikt: 2 rader (to retninger) x FØR | ETTER
pw, ph = 990, 634; a = Image.new('RGB', (pw * 2 + 10, (ph + 28) * 2), (250, 250, 248)); d = ImageDraw.Draw(a)
for r, h in enumerate((35, 215)):
    for k, u in enumerate(('foer', 'etter')):
        x, y = k * (pw + 10), r * (ph + 28)
        d.text((x + 4, y + 6), f"{'FØR' if u == 'foer' else 'ETTER'}  ·  hele Gamlebyen sett mot {h}°  ·  {len(R)} hus med nye takender", fill=(20, 20, 20), font=F)
        a.paste(bilde(os.path.join(ARB, u, f'oversikt-{h}.png'), pw, ph), (x, y + 28))
a.save(os.path.join(UT, 'tak-hele-byen-oversikt.jpg'), quality=85); print('oversikt', a.size)

# husene: 12 per ark, 2 par per rad (før | etter), id, navn og endring under
pw, ph, tekst = 480, 307, 40
for n in range(3):
    ark = topp[n * 12:(n + 1) * 12]
    if not ark:
        break
    a = Image.new('RGB', (2 * (2 * pw + 6) + 20, 6 * (ph + tekst + 8)), (250, 250, 248)); d = ImageDraw.Draw(a)
    for j, i in enumerate(ark):
        x0, y0 = (j % 2) * (2 * pw + 26), (j // 2) * (ph + tekst + 8)
        for k, u in enumerate(('foer', 'etter')):
            a.paste(bilde(os.path.join(ARB, u, i + '-skraa.png'), pw, ph), (x0 + k * (pw + 6), y0))
            d.text((x0 + k * (pw + 6) + 6, y0 + 4), 'FØR' if u == 'foer' else 'ETTER', fill=(255, 255, 255), font=F, stroke_width=2, stroke_fill=(0, 0, 0))
        c_ = liste[i]
        d.text((x0 + 4, y0 + ph + 4), f'{i}  {c_[1] or "(uten navn)"}', fill=(20, 20, 20), font=F)
        d.text((x0 + 4, y0 + ph + 22), f'ende 1/ende 2: {c_[2]} -> {c_[3]}   målt {TD[i]["form"]} {TD[i]["endefall"]}', fill=(70, 70, 70), font=FS)
    a.save(os.path.join(UT, f'tak-hele-byen-hus-{n + 1}.jpg'), quality=85); print('hus', n + 1, a.size)

# kontroll: DOM − DTM i husets akser (gråtone, 0,5 m) | etter ovenfra
import tak_dom  # noqa: E402
HO = tak_dom.Hoyde()


def dom_rute(i, px=300):
    m = TD[i]; E0, E1 = np.array(m['ende_xy'])
    u = (E1 - E0) / np.linalg.norm(E1 - E0); w = np.array([-u[1], u[0]]); c = (E0 + E1) / 2
    L, B = m['L'] + 4, m['B'] + 4
    s = np.arange(-L / 2, L / 2, 0.25); t = np.arange(-B / 2, B / 2, 0.25)
    S_, T_ = np.meshgrid(s, t)
    X = c[0] + u[0] * S_ + w[0] * T_; Y = c[1] + u[1] * S_ + w[1] * T_
    Z = HO.z(*np.moveaxis(HO.utm(np.stack([X, Y], -1)), -1, 0))
    lo, hi = m['takfot'] - 1, m['mone'] + 0.5
    g = np.clip((np.nan_to_num(Z, nan=0) - lo) / (hi - lo), 0, 1)
    im = Image.fromarray((g[::-1] * 255).astype(np.uint8)).convert('RGB')
    k = min(px * 1.5 / im.width, px / im.height)
    return im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.NEAREST)


pw, ph, tekst = 460, 300, 40
a = Image.new('RGB', (2 * (2 * pw + 6) + 20, 6 * (ph + tekst + 8)), (250, 250, 248)); d = ImageDraw.Draw(a)
for j, i in enumerate(kontroll):
    x0, y0 = (j % 2) * (2 * pw + 26), (j // 2) * (ph + tekst + 8)
    r_ = dom_rute(i); a.paste(r_, (x0 + (pw - r_.width) // 2, y0 + (ph - r_.height) // 2))
    a.paste(bilde(os.path.join(ARB, 'etter', i + '-oven.png'), pw, ph), (x0 + pw + 6, y0))
    d.text((x0 + 4, y0 + 4), 'DOM − DTM (mønet vannrett)', fill=(200, 30, 30), font=FS)
    d.text((x0 + pw + 12, y0 + 4), 'ETTER ovenfra', fill=(255, 255, 255), font=F, stroke_width=2, stroke_fill=(0, 0, 0))
    c_ = liste[i]
    d.text((x0 + 4, y0 + ph + 4), f'{i}  {c_[1] or "(uten navn)"}', fill=(20, 20, 20), font=F)
    d.text((x0 + 4, y0 + ph + 22), f'{c_[2]} -> {c_[3]}   endefall {TD[i]["endefall"]}  (ende 1 til venstre i ruta)', fill=(70, 70, 70), font=FS)
a.save(os.path.join(UT, 'tak-hele-byen-kontroll.jpg'), quality=85); print('kontroll', a.size)
