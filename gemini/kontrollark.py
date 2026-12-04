#!/usr/bin/env python3
"""Kontrollark for den målte utgaven: FOTO | /RASK (før) | MÅLT (etter), fra samme standpunkt som fotoet.
Bruk: /usr/bin/python3 kontrollark.py [antall=4] [hopp=0]   -> ark/maalt-kontroll.jpg (+ kopi i ~/Claude/)"""
import glob, json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

H = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(os.path.dirname(H), 'gemini-ligner')
RASK = os.path.join(os.path.dirname(H), 'rask-samlet', 'ut', 'enkel', 'index.html')
LEST = os.path.join(W, 'ut', 'lest', 'index.html')
PW = os.path.join(os.path.dirname(H), 'repo', 'node_modules', 'playwright', 'index.js')
n, hopp = int(sys.argv[1]) if len(sys.argv) > 1 else 4, int(sys.argv[2]) if len(sys.argv) > 2 else 0

kam = {}
for f in glob.glob(os.path.join(H, 'sv-alle', 'hent-*.json')):
    kam.update(json.load(open(f)))
# de veggene som faktisk ble lagt inn (maalt-bygg.log: «id, vegg, tatt bort, satt inn»), flest elementer først, ett bilde per hus
inn = {}
for l in open(os.path.join(H, 'maalt-bygg.log'), encoding='utf-8'):
    d = [s.strip() for s in l.split(',')]
    if len(d) == 4 and d[3].isdigit():
        inn[(d[0], d[1])] = int(d[3])
valg, sett = [], set()
for (id_, vegg), ant in sorted(inn.items(), key=lambda t: -t[1]):
    if id_ in sett:
        continue
    m = json.load(open(os.path.join(H, 'maalt-inn', id_ + '.json')))
    fa = next((x for x in m['fasader'] if str(x['vegg']) == vegg), None)
    navn = '%s-%s' % (id_, fa['bilde']) if fa else None
    if navn in kam and os.path.exists(os.path.join(H, 'sv-alle', navn + '.jpg')):
        valg.append((navn, ant))
        sett.add(id_)
valg = valg[hopp:hopp + n]
if os.environ.get('BILDER'):
    valg = [(b, 0) for b in os.environ['BILDER'].split() if b in kam]
pkt = [dict(navn=v[0], lat=kam[v[0]]['lat'], lon=kam[v[0]]['lon'], heading=kam[v[0]]['heading'], pitch=min(kam[v[0]].get('pitch', 88.5), 88.5),
            fov=min(kam[v[0]].get('fov', 90), 110), oye=2.5) for v in valg]
env = dict(os.environ, PW_GPU='1', PW_MODUL=PW, BREDDE='1280', HOYDE='720', PATH='/usr/local/bin:' + os.environ.get('PATH', ''))
for html, mappe in ((RASK, 'kontroll-rask'), (LEST, 'kontroll-maalt')):
    ut = os.path.join(H, mappe)
    os.makedirs(ut, exist_ok=True)
    pf = os.path.join(ut, 'standpunkter.json')
    json.dump(pkt, open(pf, 'w'))
    r = subprocess.run(['node', os.path.join(W, 'verktoy', 'gatekamera.mjs'), html, pf, ut], cwd=W, env=env, capture_output=True, text=True)
    print(mappe, 'exit', r.returncode, (r.stdout + r.stderr)[-200:].replace('\n', ' / '))
f = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 26)
pw, ph, topp = 660, 371, 40
ark = Image.new('RGB', (pw * 3 + 20, (ph + topp + 8) * len(valg)), (250, 250, 248))
d = ImageDraw.Draw(ark)
for r, (navn, ant) in enumerate(valg):
    for c, (sti, tekst) in enumerate([(os.path.join(H, 'sv-alle', navn + '.jpg'), 'FOTO  ' + navn), (os.path.join(H, 'kontroll-rask', navn + '.png'), '/RASK I DAG'),
                                      (os.path.join(H, 'kontroll-maalt', navn + '.png'), 'MÅLT (%d nye)' % ant)]):
        x, y = c * (pw + 10), r * (ph + topp + 8)
        d.text((x + 6, y + 6), tekst, fill=(20, 20, 20), font=f)
        if os.path.exists(sti):
            ark.paste(Image.open(sti).convert('RGB').resize((pw, ph)), (x, y + topp))
ut = os.path.join(H, 'ark', 'maalt-kontroll.jpg')
ark.save(ut, quality=85)
ark.save(os.path.expanduser('~/Claude/maalt-kontroll.jpg'), quality=85)
print('ARK', ut, ark.size, [v[0] for v in valg])
