#!/usr/bin/env python3
"""SKRÅ: ett hus sett skrått ovenfra fra fire kanter (drone 16 m opp, 30 m unna), til øyet. Hører til verktoy/se.py.
    ~/sot-maskin/py/bin/python verktoy/skraa.py <bygg-id> [merke]     -> <UT>/<id>-skraa-<merke>.jpg (2 × 2 bilder)"""
import importlib.util, json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
from pyproj import Transformer
ROT = os.path.expanduser('~/sot-maskin/gemini-ligner')
UT = os.path.expanduser(os.environ.get('UT', '~/Claude'))
id_ = sys.argv[1]; merke = sys.argv[2] if len(sys.argv) > 2 else 'naa'
html = os.path.expanduser(os.environ.get('HTML', os.path.join(ROT, 'ut', 'enkel', 'index.html')))
spec = importlib.util.spec_from_file_location('hent', os.path.join(ROT, 'rapport', 'hoyder', 'hent.py'))
hent = importlib.util.module_from_spec(spec); spec.loader.exec_module(hent)
T = Transformer.from_crs(3857, 4326, always_xy=True)
def ll(x, y):
    lon, lat = T.transform(hent.X0 + x * hent.S, hent.Y0 + y * hent.S); return float(lat), float(lon)
h = open(html, encoding='utf8').read()
P = json.JSONDecoder().raw_decode(h, h.find('{"id":"%s"' % id_))[0]['p']
cx, cy = sum(q[0] for q in P) / len(P), sum(q[1] for q in P) / len(P)
r = max(math.hypot(q[0] - cx, q[1] - cy) for q in P)
d = max(26, r * 1.9); H = 16
pkt = []
for navn, hd in (('fra-N', 180), ('fra-O', 270), ('fra-S', 0), ('fra-V', 90)):   # hd = blikkretning (kompass); kameraet står motsatt
    a = math.radians(hd); lat, lon = ll(cx - math.sin(a) * d, cy - math.cos(a) * d)
    pkt.append(dict(navn=navn, lat=lat, lon=lon, heading=hd, pitch=90 - math.degrees(math.atan2(H - 3, d)), fov=50, oye=H))
arb = os.path.join('/tmp/se', merke + '-skraa'); os.makedirs(arb, exist_ok=True)
pf = os.path.join(arb, 'pkt.json'); json.dump(pkt, open(pf, 'w'))
PW = os.path.join(os.path.dirname(ROT), 'repo', 'node_modules', 'playwright', 'index.js')
if not os.path.exists(PW): PW = os.path.join(ROT, 'node_modules', 'playwright', 'index.js')
env = dict(os.environ, PW_GPU='1', PW_MODUL=PW, BREDDE='1100', HOYDE='700', PATH='/usr/local/bin:' + os.environ.get('PATH', ''))
q = subprocess.run(['node', os.path.join(ROT, 'verktoy', 'gatekamera.mjs'), html, pf, arb], cwd=ROT, env=env, capture_output=True, text=True)
F = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 22)
ark = Image.new('RGB', (2206, 1406), (255, 255, 255)); dr = ImageDraw.Draw(ark)
for k, p in enumerate(pkt):
    f = os.path.join(arb, p['navn'] + '.png')
    if not os.path.exists(f): print('FEIL', p['navn'], (q.stdout + q.stderr)[-200:]); continue
    x, y = (k % 2) * 1106, (k // 2) * 706; ark.paste(Image.open(f).convert('RGB'), (x, y)); dr.text((x + 10, y + 664), f'{p["navn"]} ({merke})', fill=(0, 0, 0), font=F, stroke_width=3, stroke_fill=(255, 255, 255))
ut = os.path.join(UT, f'{id_}-skraa-{merke}.jpg'); ark.save(ut, quality=80); print(os.path.basename(ut), os.path.getsize(ut))
