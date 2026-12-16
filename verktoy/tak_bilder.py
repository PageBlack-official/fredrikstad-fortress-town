#!/usr/bin/env python3
"""Bildene til «tak for hele byen» (tak-hele-byen-16122026): tegningen fra kartet før | etter, ingen gatebilder.

    ~/sot-maskin/py/bin/python verktoy/tak_bilder.py <før-commit> [utmappe=~/Claude] [runde1-commit]
FØR = ut/enkel/index.html i <før-commit>, ETTER = ut/enkel/index.html nå. Leser kilder/tak-dom-ender.json og rapport/tak-dom/liste.md.
Skriver tak-hele-byen-oversikt.jpg (hele Gamlebyen skrått ovenfra fra to himmelretninger), tak-hele-byen-hus-<n>.jpg (de 36 med
størst endring, 12 per ark) og tak-hele-byen-kontroll.jpg (12 tilfeldige: DOM − DTM i husets akser | etter ovenfra).
Runde 2 (tak-hele-byen-2): kameraet flyttes bakover til det står utenfor alle omriss (2 m) og over mønet; hus med navn og hus
innenfor vollene (gml) kommer først; et par tas bare med når ETTER er synlig forskjellig fra FØR (over 0,5 % av pikslene endret).
Med [runde1-commit]: tak-hele-byen-floyer.jpg, alle hus som fikk fløy i runde 1 (floy_dom.json i den commiten): DOM − DTM | FØR |
ETTER skrått fra den sida fløyen står. Fløyer med paa: false nå vises slik runde 1 tegnet dem, merket «forslag»."""
import importlib.util, json, math, os, random, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT, 'verktoy'))
PW = os.path.join(os.path.dirname(ROT), 'repo', 'node_modules', 'playwright', 'index.js')
fra = sys.argv[1]; UT = os.path.expanduser(sys.argv[2] if len(sys.argv) > 2 else '~/Claude')
RUNDE1 = sys.argv[3] if len(sys.argv) > 3 else None
ARB = '/tmp/tak-hele-byen'
for u in ('foer', 'etter', 'runde1'):
    os.makedirs(os.path.join(ARB, u), exist_ok=True)
if RUNDE1:
    open(os.path.join(ARB, 'runde1', 'index.html'), 'wb').write(subprocess.run(['git', '-C', ROT, 'show', RUNDE1 + ':ut/enkel/index.html'], capture_output=True, check=True).stdout)
open(os.path.join(ARB, 'foer', 'index.html'), 'wb').write(subprocess.run(['git', '-C', ROT, 'show', fra + ':ut/enkel/index.html'], capture_output=True, check=True).stdout)
open(os.path.join(ARB, 'etter', 'index.html'), 'wb').write(open(os.path.join(ROT, 'ut', 'enkel', 'index.html'), 'rb').read())

spec = importlib.util.spec_from_file_location('hent', os.path.join(ROT, 'rapport', 'hoyder', 'hent.py'))
hent = importlib.util.module_from_spec(spec); spec.loader.exec_module(hent)
from pyproj import Transformer  # noqa: E402
T = Transformer.from_crs(3857, 4326, always_xy=True)


def ll(x, y):
    lon, lat = T.transform(hent.X0 + x * hent.S, hent.Y0 + y * hent.S)
    return float(lat), float(lon)


import datalag  # noqa: E402
from shapely.geometry import Point, Polygon  # noqa: E402
from shapely.strtree import STRtree  # noqa: E402
BYGG = [x for x in datalag.alle()['bygg'] if not x.get('skjul') and len(x.get('p') or []) > 2]
BIND = {x['id']: x for x in BYGG}
POL = [Polygon(x['p']).buffer(2.0) for x in BYGG]; PTRE = STRtree(POL)


def kamera(navn, cx, cy, heading, pitch, oye, fov=60, mone=None):
    """Kameraet står utenfor alle omriss (2 m) og minst 6 m over mønet: flyttes bakover langs synslinja til det gjør det."""
    if mone is not None:
        oye = max(oye, mone + 6)
    hx, hy = math.sin(math.radians(heading)), math.cos(math.radians(heading))
    for _ in range(40):
        d = oye * math.tan(math.radians(pitch))
        q = Point(cx - hx * d, cy - hy * d)
        if pitch <= 5 or not any(POL[i].contains(q) for i in PTRE.query(q)):
            break
        oye *= 1.1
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


def rang(id_):
    x = BIND.get(id_) or {}
    return (not x.get('navn'), not x.get('gml'), -endring(id_))


topp = sorted(R, key=rang)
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
    pkt.append(kamera(i + '-skraa', m[0], m[1], h, 55, min(s * 1.1, 40), fov=50, mone=TD[i]['mone']))
    pkt.append(kamera(i + '-oven', m[0], m[1], (math.degrees(math.atan2(v[0], v[1]))) % 360, 1, min(s * 2.0, 70), fov=50))
FL = {}
if RUNDE1:
    G1 = json.loads(subprocess.run(['git', '-C', ROT, 'show', RUNDE1 + ':kilder/husregister/floy_dom.json'], capture_output=True, check=True).stdout)['hus']
    NA = json.load(open(os.path.join(ROT, 'kilder', 'husregister', 'floy_dom.json'), encoding='utf8'))['hus']
    for i, Rf in G1.items():
        paa1 = [f for f in Rf['floyer'] if f.get('paa')]
        if not paa1:
            continue
        f = max(paa1, key=lambda f: f['b'])
        E0, E1 = np.array(Rf['ende_xy'], float); u = (E1 - E0) / np.linalg.norm(E1 - E0); w = np.array([-u[1], u[0]]); c0 = (E0 + E1) / 2
        n = w * f['side']; mm = c0 + u * f['s'] + n * Rf['B'] / 2
        hd = math.degrees(math.atan2(-n[0], -n[1])) % 360
        naa = [g for g in (NA.get(i) or {}).get('floyer') or [] if g.get('paa')]
        FL[i] = dict(f=f, n_paa1=len(paa1), n_naa=len(naa), R=Rf)
        pkt.append(kamera(i + '-floy', mm[0], mm[1], (hd + 20) % 360, 60, 14, fov=55, mone=Rf['mone']))
env = dict(os.environ, PW_GPU='1', PW_MODUL=PW, BREDDE='1000', HOYDE='640', PATH='/usr/local/bin:' + os.environ.get('PATH', ''))
for u in (('foer', 'etter', 'runde1') if RUNDE1 else ('foer', 'etter')):
    d = os.path.join(ARB, u); pf = os.path.join(d, 'standpunkter.json'); json.dump(pkt, open(pf, 'w'))
    if u == 'foer':
        valgt = [p['navn'] for p in pkt if not p['navn'].endswith('-oven')]
        json.dump([p for p in pkt if p['navn'] in valgt], open(pf, 'w'))
    if u == 'runde1':
        json.dump([p for p in pkt if p['navn'].endswith('-floy')], open(pf, 'w'))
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

def ulik(i):
    """Andel piksler som er synlig endret mellom FØR og ETTER (skrått)."""
    a_, b_ = (os.path.join(ARB, u, i + '-skraa.png') for u in ('foer', 'etter'))
    if not (os.path.exists(a_) and os.path.exists(b_)):
        return 0.0
    A_ = np.asarray(Image.open(a_).convert('L').resize((500, 320)), float); B_ = np.asarray(Image.open(b_).convert('L').resize((500, 320)), float)
    return float((np.abs(A_ - B_) > 25).mean())


synlig = {i: ulik(i) for i in topp}
ikke_synlig = [i for i in topp if synlig[i] <= 0.005]
topp = [i for i in topp if synlig[i] > 0.005][:36]
json.dump(dict(med=topp, ikke_synlig=ikke_synlig, andel={i: round(v, 4) for i, v in synlig.items()}),
          open(os.path.join(ARB, 'synlig.json'), 'w'), ensure_ascii=False, indent=1)
print('synlig forskjellig', len(topp), 'ikke synlig', len(ikke_synlig))
for f_ in os.listdir(UT):
    if re.fullmatch(r'tak-hele-byen-hus-\d+\.jpg', f_):
        os.remove(os.path.join(UT, f_))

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
        d.text((x0 + 4, y0 + ph + 4), f'{i}  {c_[1] or "(uten navn)"}{"" if (BIND.get(i) or {}).get("gml") else "  (utenfor Gamlebyen)"}', fill=(20, 20, 20), font=F)
        d.text((x0 + 4, y0 + ph + 22), f'ende 1/ende 2: {c_[2]} -> {c_[3]}   målt {TD[i]["form"]} {TD[i]["endefall"]}', fill=(70, 70, 70), font=FS)
    a.save(os.path.join(UT, f'tak-hele-byen-hus-{n + 1}.jpg'), quality=85); print('hus', n + 1, a.size)

# kontroll: DOM − DTM i husets akser (gråtone, 0,5 m) | etter ovenfra
import tak_dom  # noqa: E402
HO = tak_dom.Hoyde()


def dom_rute(i, px=300, m=None):
    m = m or TD[i]; E0, E1 = np.array(m['ende_xy'])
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

# fløyene: DOM − DTM | FØR | ETTER skrått fra den sida fløyen står
if FL:
    ids = sorted(FL, key=lambda i: (not (BIND.get(i) or {}).get('navn'), not (BIND.get(i) or {}).get('gml'), i))
    pw, ph, tekst = 400, 256, 40
    a = Image.new('RGB', (3 * pw + 12, len(ids) * (ph + tekst + 8)), (250, 250, 248)); d = ImageDraw.Draw(a)
    for j, i in enumerate(ids):
        y0 = j * (ph + tekst + 8); V = FL[i]
        r_ = dom_rute(i, px=ph - 10, m=V['R']); r_.thumbnail((pw, ph)); a.paste(r_, ((pw - r_.width) // 2, y0 + (ph - r_.height) // 2))
        d.text((4, y0 + 4), 'DOM − DTM (mønet vannrett)', fill=(200, 30, 30), font=FS)
        av = V['n_naa'] == 0
        kol = (('foer', 'FØR'), ('runde1' if av else 'etter', 'ETTER (runde 1, nå av: forslag)' if av else 'ETTER'))
        for k, (u, t) in enumerate(kol):
            a.paste(bilde(os.path.join(ARB, u, i + '-floy.png'), pw, ph), ((k + 1) * (pw + 6), y0))
            d.text(((k + 1) * (pw + 6) + 6, y0 + 4), t, fill=(255, 255, 255), font=F, stroke_width=2, stroke_fill=(0, 0, 0))
        x = BIND.get(i) or {}; f = V['f']
        d.text((4, y0 + ph + 4), f"{i}  {x.get('navn') or '(uten navn)'}{'' if x.get('gml') else '  (utenfor Gamlebyen)'}", fill=(20, 20, 20), font=F)
        d.text((4, y0 + ph + 22), f"fløyer på i runde 1: {V['n_paa1']}, på nå: {V['n_naa']}   største: vegg {f['vegg']}, b {f['b']} m, "
                                  f"{f['over_tak']} m over hovedtaket, spiss {f['spiss']} m", fill=(70, 70, 70), font=FS)
    a.save(os.path.join(UT, 'tak-hele-byen-floyer.jpg'), quality=85); print('floyer', a.size, len(ids))
