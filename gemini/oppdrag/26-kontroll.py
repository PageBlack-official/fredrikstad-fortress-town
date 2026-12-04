#!/usr/bin/env python3
"""114 Mormors, steg 7: kontroll etter bygget. FOTO | FOER (lest-naa = det som ligger ute) | ETTER (ut/lest) for de to vernede husene og noen av de nye.
-> ~/Claude/114-kontroll.jpg, og andel endrede piksler per bilde."""
import glob, json, os, subprocess, sys
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat
H = os.path.expanduser('~/sot-maskin/gemini-test'); W = os.path.expanduser('~/sot-maskin/gemini-ligner')
PW = os.path.expanduser('~/sot-maskin/repo/node_modules/playwright/index.js')
kam = {}
for f in glob.glob(os.path.join(H, 'sv-alle', 'hent-*.json')):
    kam.update(json.load(open(f)))
nok = json.load(open(os.path.join(H, 'dom', 'nokkel.json')))
vern = ['bnr-193867588-v0b', 'bnr-193867588-v0c'] + sorted(k for k in kam if k.startswith('bnr-193991718-'))[:2]
nye = [nok[i]['bilde'] for i in sys.argv[1:] if i in nok]
valg = [b for b in vern + nye if b in kam and os.path.exists(os.path.join(H, 'sv-alle', b + '.jpg'))]
pkt = [dict(navn=b, lat=kam[b]['lat'], lon=kam[b]['lon'], heading=kam[b]['heading'], pitch=min(kam[b].get('pitch', 88.5), 88.5), fov=min(kam[b].get('fov', 90), 110), oye=2.5) for b in valg]
env = dict(os.environ, PW_GPU='1', PW_MODUL=PW, BREDDE='1280', HOYDE='720', PATH='/usr/local/bin:' + os.environ.get('PATH', ''))
for mappe, ut in (('lest-naa', 'k-foer'), ('lest', 'k-etter')):
    u = os.path.join(H, 'dom', ut); os.makedirs(u, exist_ok=True)
    pf = os.path.join(u, 'standpunkter.json'); json.dump(pkt, open(pf, 'w'))
    r = subprocess.run(['node', os.path.join(W, 'verktoy', 'gatekamera.mjs'), os.path.join(W, 'ut', mappe, 'index.html'), pf, u], cwd=W, env=env, capture_output=True, text=True)
    print(mappe, 'exit', r.returncode, flush=True)
f = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 24)
pw, ph, topp = 600, 338, 36
ark = Image.new('RGB', (pw * 3 + 20, (ph + topp + 6) * len(valg)), (250, 250, 248)); t = ImageDraw.Draw(ark)
for r, b in enumerate(valg):
    A = Image.open(os.path.join(H, 'dom', 'k-foer', b + '.png')).convert('RGB'); B = Image.open(os.path.join(H, 'dom', 'k-etter', b + '.png')).convert('RGB')
    d = ImageChops.difference(A, B).convert('L').point(lambda p: 255 if p > 24 else 0)
    print('PIKSLER ENDRET', b, '%.4f' % (ImageStat.Stat(d).mean[0] / 255.0), 'VERNET' if b in vern else 'ny')
    y = r * (ph + topp + 6)
    for c, (tekst, im) in enumerate((('FOTO  ' + b, Image.open(os.path.join(H, 'sv-alle', b + '.jpg')).convert('RGB')), ('LIGGER UTE', A), ('NYTT BYGG', B))):
        t.text((c * (pw + 10) + 6, y + 6), tekst, fill=(20, 20, 20), font=f); ark.paste(im.resize((pw, ph)), (c * (pw + 10), y + topp))
ark.save(os.path.expanduser('~/Claude/114-kontroll.jpg'), quality=85); print('ARK', ark.size, len(valg))
