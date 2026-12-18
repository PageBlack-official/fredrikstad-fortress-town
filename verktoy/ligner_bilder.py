#!/usr/bin/env python3
"""Bilder til ligner-16122026: FOTO | FØR | ETTER fra gata for hvert TEGNES-hus (kameraet der fotoet er tatt, som
gemini-test/foer-etter-rask.py), og Gamlebyen skrått ovenfra FØR | ETTER. Gatebildene skrives bare til UT (~/Claude), aldri i repoet.

    ~/sot-maskin/py/bin/python verktoy/ligner_bilder.py <før-commit>      (FØR = ut/enkel i <før-commit>, ETTER = ut/enkel nå)
"""
import glob
import json
import math
import os
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT, 'verktoy'))
GT = os.path.join(os.path.dirname(ROT), 'gemini-test')
UT = os.path.expanduser(os.environ.get('UT', '~/Claude'))
ARB = os.path.join('/tmp', 'ligner-bilder')
fra = sys.argv[1]
for u in ('foer', 'etter'):
    os.makedirs(os.path.join(ARB, u), exist_ok=True)
open(os.path.join(ARB, 'foer', 'index.html'), 'wb').write(subprocess.run(['git', '-C', ROT, 'show', fra + ':ut/enkel/index.html'], capture_output=True, check=True).stdout)
open(os.path.join(ARB, 'etter', 'index.html'), 'wb').write(open(os.path.join(ROT, 'ut', 'enkel', 'index.html'), 'rb').read())

import importlib.util  # noqa: E402
spec = importlib.util.spec_from_file_location('hent', os.path.join(ROT, 'rapport', 'hoyder', 'hent.py'))
hent = importlib.util.module_from_spec(spec); spec.loader.exec_module(hent)
from pyproj import Transformer  # noqa: E402
T = Transformer.from_crs(3857, 4326, always_xy=True)
import datalag  # noqa: E402


def ll(x, y):
    lon, lat = T.transform(hent.X0 + x * hent.S, hent.Y0 + y * hent.S)
    return float(lat), float(lon)


# TEGNES i rekkefølgen fra lista (Torvet/Torvgaten, Voldportgaten, Kirkegaten, Raadhusgaten, Toldbodgaten, resten)
liste = open(os.path.join(ROT, 'rapport', 'ligner', 'liste.md'), encoding='utf8').read().split('## HOLDES')[0]
rader = [(m.group(1), m.group(2)) for m in re.finditer(r'^\| (\S+) \| (.*?) \| \d+ \|', liste, re.M)]
NYE = os.environ.get('NYE') == '1'     # NYE=1 (fredag-1): bare hus som ikke ble tegnet på ligner i <før-commit>, og der ETTER er synlig ulik FØR
NAVN = os.environ.get('NAVN', 'ligner-gate')
if NYE:
    g = json.loads(subprocess.run(['git', '-C', ROT, 'show', fra + ':kilder/husark-ligner.json'], capture_output=True, check=True).stdout)['hus']
    rader = [r for r in rader if not (g.get(r[0]) or {}).get('ja')]
N = int(os.environ.get('N', '0'))     # N=24: bare de N første husene (ark 1 og 2), ingen oversikt (ligner-2)
if N and not NYE:
    rader = rader[:N]
A = datalag.husark_alle()
kam = {}
for f in glob.glob(os.path.join(GT, 'sv-alle', 'hent-*.json')):
    kam.update(json.load(open(f)))

pkt, valg = [], []
for id_, navn in rader:
    a = A[id_]
    xb = json.loads(json.dumps(a['tegning']['bygg']))
    ok, _ = datalag.ligner_fasader(xb, a)
    k = sorted(x for x in kam if x.startswith(id_ + '-') and os.path.exists(os.path.join(GT, 'sv-alle', x + '.jpg')))
    if k:
        # bildet som ser mest rett på en lest fasade
        def mot(x):
            h = math.radians(kam[x]['heading'])
            return -max((-math.sin(h) * datalag._fasade_ramme(r['M'])[2][0] - math.cos(h) * datalag._fasade_ramme(r['M'])[2][1])
                        for r in ok) if ok else 0
        x = min(k, key=mot); c = kam[x]
        pkt.append(dict(navn=id_, lat=c['lat'], lon=c['lon'], heading=c['heading'], pitch=min(c.get('pitch', 88.5), 88.5),
                        fov=min(c.get('fov', 90), 110), oye=2.5))
        valg.append((id_, navn, os.path.join(GT, 'sv-alle', x + '.jpg')))
    else:
        # uten foto: 14 m ut fra midten av den lengste leste fasaden, mot den
        r = max(ok, key=lambda r: r['L_kart'])
        (ax, ay), (ex, ey), (nx, ny), L = datalag._fasade_ramme(r['M'])
        mx, my = ax + ex * L / 2 + nx * 14, ay + ey * L / 2 + ny * 14
        lat, lon = ll(mx, my)
        pkt.append(dict(navn=id_, lat=lat, lon=lon, heading=math.degrees(math.atan2(-nx, -ny)) % 360, pitch=85, fov=75, oye=2.5))
        valg.append((id_, navn, None))
# Gamlebyen skrått ovenfra (midten av TEGNES-husene, fra sørvest)
B = {} if N else {x['id']: x for x in datalag.alle()['bygg']}
ms = [] if N else [(sum(q[0] for q in B[i]['p']) / len(B[i]['p']), sum(q[1] for q in B[i]['p']) / len(B[i]['p'])) for i, _ in rader if i in B]
if not N:
  cx, cy = sum(m[0] for m in ms) / len(ms), sum(m[1] for m in ms) / len(ms)
  h = 35; d = 420 * math.tan(math.radians(55))
  lat, lon = ll(cx - math.sin(math.radians(h)) * d, cy - math.cos(math.radians(h)) * d)
  pkt.append(dict(navn='oversikt', lat=lat, lon=lon, heading=h, pitch=55, fov=55, oye=420))

PW = os.path.join(os.path.dirname(ROT), 'repo', 'node_modules', 'playwright', 'index.js')
if not os.path.exists(PW):
    PW = os.path.join(ROT, 'node_modules', 'playwright', 'index.js')
env = dict(os.environ, PW_GPU='1', PW_MODUL=PW, BREDDE='1280', HOYDE='720', PATH='/usr/local/bin:' + os.environ.get('PATH', ''))
for u in ('foer', 'etter'):
    ut = os.path.join(ARB, u); pf = os.path.join(ut, 'standpunkter.json'); json.dump(pkt, open(pf, 'w'))
    q = subprocess.run(['node', os.path.join(ROT, 'verktoy', 'gatekamera.mjs'), os.path.join(ut, 'index.html'), pf, ut], cwd=ROT, env=env,
                       capture_output=True, text=True)
    print(u, 'exit', q.returncode, (q.stdout + q.stderr)[-200:].replace('\n', ' / '), flush=True)

f = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 18)
pw, ph, topp, bunn = (528, 297, 28, 30) if NYE else (640, 360, 28, 30)     # fredag-1: ark maks 1600 px brede


def bilde(s):
    if s and os.path.exists(s):
        im = Image.open(s).convert('RGB'); w, hh = im.size; r = pw / ph
        if w / hh > r:
            nw = int(hh * r); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, hh))
        else:
            nh = int(w / r); im = im.crop((0, (hh - nh) // 2, w, (hh - nh) // 2 + nh))
        return im.resize((pw, ph))
    return Image.new('RGB', (pw, ph), (225, 225, 222))


if NYE:
    from PIL import ImageChops
    def ulik(id_):
        a_, b_ = (bilde(os.path.join(ARB, u, id_ + '.png')).convert('L') for u in ('foer', 'etter'))
        h_ = ImageChops.difference(a_, b_).histogram()
        return sum(h_[25:]) / (pw * ph)
    maal = {v[0]: ulik(v[0]) for v in valg}
    print('likt fra gata, ikke med på arkene:', ', '.join(i for i, m in maal.items() if m < 0.003))
    valg = [v for v in valg if maal[v[0]] >= 0.003][:N or None]
ark = [valg[i:i + 12] for i in range(0, len(valg), 12)]
for n, del_ in enumerate(ark, 1):
    a = Image.new('RGB', (pw * 3 + 12, (ph + topp + bunn) * len(del_)), (250, 250, 248)); d = ImageDraw.Draw(a)
    for r, (id_, navn, foto) in enumerate(del_):
        y = r * (ph + topp + bunn)
        for c, (t, s) in enumerate((('FOTO' if foto else 'FOTO (ingen i sv-alle)', foto), ('FØR', os.path.join(ARB, 'foer', id_ + '.png')),
                                    ('ETTER', os.path.join(ARB, 'etter', id_ + '.png')))):
            d.text((c * (pw + 6) + 4, y + 4), t, fill=(20, 20, 20), font=f)
            a.paste(bilde(s), (c * (pw + 6), y + topp))
        d.text((4, y + topp + ph + 5), f"{id_}  {navn[:150]}", fill=(20, 20, 20), font=f)
    a.save(os.path.join(UT, f'{NAVN}-{n}.jpg'), quality=82); print('ark', n, a.size)
if N:
    sys.exit(0)
a = Image.new('RGB', (pw * 2 + 6, ph + topp), (250, 250, 248)); d = ImageDraw.Draw(a)
for c, u in enumerate(('foer', 'etter')):
    d.text((c * (pw + 6) + 4, 4), ('FØR' if u == 'foer' else 'ETTER') + ' (Gamlebyen skrått ovenfra, fra SV)', fill=(20, 20, 20), font=f)
    a.paste(bilde(os.path.join(ARB, u, 'oversikt.png')), (c * (pw + 6), topp))
a.save(os.path.join(UT, 'ligner-oversikt.jpg'), quality=85); print('oversikt', a.size)
