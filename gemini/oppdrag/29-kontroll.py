#!/usr/bin/env python3
"""Teksturproeven: Torvgaten fra gata og ovenfra, UTEN bryter og MED ?tekstur=1, pluss sjekk at kartet uten bryter er likt det som ligger ute.
-> ~/Claude/tekstur-gata.jpg, ~/Claude/tekstur-oven.jpg, ~/Claude/tekstur-naer.jpg"""
import glob, json, math, os, subprocess, sys
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat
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


kam = {}
for f in glob.glob(os.path.join(H, 'sv-alle', 'hent-*.json')):
    kam.update(json.load(open(f)))
foer = json.load(open(os.path.join(H, 'oppdrag', '26-foer.json')))['bygg']
gata = [b for b in ('bnr-193867588-v0b', 'bnr-13394024-v1', 'bnr-193991718-v4', 'bnr-193867618-v3') if b in kam]
pkt = [dict(navn='g-' + b, lat=kam[b]['lat'], lon=kam[b]['lon'], heading=kam[b]['heading'], pitch=min(kam[b].get('pitch', 88.5), 88.5), fov=min(kam[b].get('fov', 90), 110), oye=2.5) for b in gata]
oven = []
for navn, i, d, vink in (('o-dunk-naer', 'bnr-193867588', 34, 225), ('o-torvgaten', 'bnr-193867855', 70, 45), ('o-byen', 'bnr-193867588', 190, 200)):
    p = json.loads(foer[i])['p']; cx, cy = sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)
    kx, ky = cx + d * math.cos(math.radians(vink)), cy + d * math.sin(math.radians(vink))
    la, lo = til_ll(kx, ky); mla, mlo = til_ll(cx, cy)
    pkt.append(dict(navn=navn, lat=la, lon=lo, heading=round(retning(la, lo, mla, mlo), 1), pitch=55, fov=50, oye=round(d * 0.7, 1))); oven.append(navn)
env0 = dict(os.environ, PW_GPU='1', PW_MODUL=os.path.join(os.path.dirname(H), 'repo', 'node_modules', 'playwright', 'index.js'), BREDDE='1280', HOYDE='720', PATH='/usr/local/bin:' + os.environ.get('PATH', ''))
D = os.path.join(H, 'tekstur'); os.makedirs(D, exist_ok=True)
for mappe, html, ekstra in (('ute', 'lest-naa', ''), ('uten', 'lest', ''), ('med', 'lest', '&tekstur=1')):
    ut = os.path.join(D, mappe); os.makedirs(ut, exist_ok=True)
    pf = os.path.join(ut, 'standpunkter.json'); json.dump(pkt, open(pf, 'w'))
    r = subprocess.run(['node', os.path.join(G, 'verktoy', 'gatekamera-x.mjs'), os.path.join(G, 'ut', html, 'index.html'), pf, ut], cwd=G, env=dict(env0, EKSTRA=ekstra), capture_output=True, text=True)
    print(mappe, 'exit', r.returncode, (r.stdout + r.stderr)[-90:].replace('\n', ' / '), flush=True)


def andel(a, b):
    d = ImageChops.difference(Image.open(a).convert('RGB'), Image.open(b).convert('RGB')).convert('L').point(lambda p: 255 if p > 8 else 0)
    return ImageStat.Stat(d).mean[0] / 255.0


for p in pkt:
    n = p['navn'] + '.png'
    print('PIKSLER', p['navn'], 'ute->uten %.5f' % andel(os.path.join(D, 'ute', n), os.path.join(D, 'uten', n)), 'uten->med %.4f' % andel(os.path.join(D, 'uten', n), os.path.join(D, 'med', n)))
f = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 26)


def ark(navn, sti, pw, klipp=None):
    ph = int(pw * 720 / 1280); topp = 38
    a = Image.new('RGB', (pw * 2 + 10, (ph + topp + 6) * len(navn)), (250, 250, 248)); t = ImageDraw.Draw(a)
    for r, n in enumerate(navn):
        for c, (m, tekst) in enumerate((('uten', 'I DAG  ' + n), ('med', 'MED TEKSTUR'))):
            im = Image.open(os.path.join(D, m, n + '.png')).convert('RGB')
            if klipp:
                w, h = im.size; cw, ch = int(w * klipp), int(h * klipp); x0, y0 = (w - cw) // 2, int((h - ch) * 0.45)
                im = im.crop((x0, y0, x0 + cw, y0 + ch))
            y = r * (ph + topp + 6)
            t.text((c * (pw + 10) + 6, y + 6), tekst, fill=(20, 20, 20), font=f); a.paste(im.resize((pw, ph), Image.LANCZOS), (c * (pw + 10), y + topp))
    a.save(sti, quality=90); print('ARK', sti, a.size)


ark(['g-' + b for b in gata], os.path.expanduser('~/Claude/tekstur-gata.jpg'), 900)
ark(oven, os.path.expanduser('~/Claude/tekstur-oven.jpg'), 900)
ark(['g-' + gata[0], 'o-dunk-naer'], os.path.expanduser('~/Claude/tekstur-naer.jpg'), 900, klipp=0.45)
