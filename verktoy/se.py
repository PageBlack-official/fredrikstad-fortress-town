#!/usr/bin/env python3
"""SE (19.12.2026, Vegar: «tving deg selv til å se som et menneske ved å sende skjermbilder til deg selv»).
Ett hus: hvert gatefoto ved siden av kartet. Bildene er til øyet, ikke til tall. Se på dem FØR og ETTER hver endring.

    ~/sot-maskin/py/bin/python verktoy/se.py <bygg-id> [merke] [del ...]

Kartet ses rett forfra: kameraet står midt foran veggen fotoet viser, i fotoets avstand (5,5–11 m), øyehøyde 2,5 m.
(Street View-posisjonen brukes ikke: den bommer med flere meter, og på 5 m hold ser en da feil vegg. Oppdaget 19.12.)
Skriver <UT>/<id>-<del>-<merke>.jpg (FOTO | KART, 2 × 1100 px). UT = miljøvariabelen UT, ellers ~/Claude. Gatefoto skrives aldri i repoet.
HTML = miljøvariabelen HTML, ellers ut/enkel/index.html (det som nettopp er bygd)."""
import glob, importlib.util, json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
from pyproj import Transformer
ROT = os.path.expanduser('~/sot-maskin/gemini-ligner')
GT = os.path.join(os.path.dirname(ROT), 'gemini-test')
UT = os.path.expanduser(os.environ.get('UT', '~/Claude'))
id_ = sys.argv[1]; merke = sys.argv[2] if len(sys.argv) > 2 else 'naa'; bare = sys.argv[3:]
html = os.path.expanduser(os.environ.get('HTML', os.path.join(ROT, 'ut', 'enkel', 'index.html')))
spec = importlib.util.spec_from_file_location('hent', os.path.join(ROT, 'rapport', 'hoyder', 'hent.py'))
hent = importlib.util.module_from_spec(spec); spec.loader.exec_module(hent)
T = Transformer.from_crs(3857, 4326, always_xy=True)
def ll(x, y):
    lon, lat = T.transform(hent.X0 + x * hent.S, hent.Y0 + y * hent.S); return float(lat), float(lon)
kam = {}
for f in glob.glob(os.path.join(GT, 'sv-alle', 'hent-*.json')):
    kam.update(json.load(open(f)))
valg = sorted(x for x in kam if x.startswith(id_ + '-') and os.path.exists(os.path.join(GT, 'sv-alle', x + '.jpg')))
if bare: valg = [x for x in valg if x.split('-')[-1] in bare]
if not valg: sys.exit('ingen gatefoto for ' + id_)
sk = {}
sf = os.path.join(ROT, 'kilder', 'husark', 'skudd', id_ + '.json')
if os.path.exists(sf):
    for s in json.load(open(sf)):
        sk[s['del_']] = s
        for a in s.get('alternativer', []): sk.setdefault(a['del_'], dict(s, **a))
h = open(html, encoding='utf8').read()
P = json.JSONDecoder().raw_decode(h, h.find('{"id":"%s"' % id_))[0]['p']
cx, cy = sum(q[0] for q in P) / len(P), sum(q[1] for q in P) / len(P)
arb = os.path.join('/tmp/se', merke); os.makedirs(arb, exist_ok=True); os.makedirs(UT, exist_ok=True)
PW = os.path.join(os.path.dirname(ROT), 'repo', 'node_modules', 'playwright', 'index.js')
if not os.path.exists(PW): PW = os.path.join(ROT, 'node_modules', 'playwright', 'index.js')
F = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 20)
for x in valg:
    c = kam[x]; foto = Image.open(os.path.join(GT, 'sv-alle', x + '.jpg')).convert('RGB'); s = sk.get(x.split('-')[-1])
    if s and os.environ.get('MODUS') != 'foto':
        (ax, ay), (bx, by) = s['a'], s['b']; mx, my = (ax + bx) / 2, (ay + by) / 2; L = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / L, -(bx - ax) / L
        if (mx - cx) * nx + (my - cy) * ny < 0: nx, ny = -nx, -ny
        d = min(max(float(s.get('avstand') or 7), 5.5), 11.0)
        lat, lon = ll(mx + nx * d, my + ny * d)
        pkt = [dict(navn=x, lat=lat, lon=lon, heading=math.degrees(math.atan2(-nx, -ny)) % 360, pitch=88.5, fov=min(c.get('fov', 85), 100), oye=2.5)]
        hvor = f'rett forfra, {d:.1f} m'
    else:
        pkt = [dict(navn=x, lat=c['lat'], lon=c['lon'], heading=c['heading'], pitch=min(c.get('pitch', 88.5), 88.5), fov=min(c.get('fov', 90), 110), oye=c.get('oye', 2.5))]
        hvor = 'fra fotoets standpunkt'
    pf = os.path.join(arb, x + '.pkt.json'); json.dump(pkt, open(pf, 'w'))
    env = dict(os.environ, PW_GPU='1', PW_MODUL=PW, BREDDE=str(foto.width), HOYDE=str(foto.height), PATH='/usr/local/bin:' + os.environ.get('PATH', ''))
    q = subprocess.run(['node', os.path.join(ROT, 'verktoy', 'gatekamera.mjs'), html, pf, arb], cwd=ROT, env=env, capture_output=True, text=True)
    kp = os.path.join(arb, x + '.png')
    if q.returncode or not os.path.exists(kp):
        print(x, 'FEIL', (q.stdout + q.stderr)[-300:]); continue
    kart = Image.open(kp).convert('RGB')
    w = 1100; hh = int(foto.height * w / foto.width)
    ark = Image.new('RGB', (2 * w + 6, hh + 30), (255, 255, 255)); dr = ImageDraw.Draw(ark)
    ark.paste(foto.resize((w, hh), Image.LANCZOS), (0, 30)); ark.paste(kart.resize((w, hh), Image.LANCZOS), (w + 6, 30))
    dr.text((6, 4), f'FOTO {x} ({c.get("dato", "")})', fill=(0, 0, 0), font=F)
    dr.text((w + 12, 4), f'KART {merke} ({hvor})', fill=(0, 0, 0), font=F)
    ut = os.path.join(UT, f'{x}-{merke}.jpg'); ark.save(ut, quality=80)
    print(x, '->', os.path.basename(ut), os.path.getsize(ut), (q.stdout + q.stderr)[-70:].replace('\n', ' '))
