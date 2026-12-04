#!/usr/bin/env python3
"""114 Mormors, steg 3: ett domsbilde per hus. A = FOTO, B og C = kartet i dag og kartet med arket, i tilfeldig rekkefolge.
Bildet velges for fasaden med flest leste elementer: fasadens eget bilde, ellers samme vegg-skudd (v3b -> v3), ellers skuddet
som staar mest rett paa fasaden. Alle tre felt klippes likt rundt midten naar huset staar langt unna.
-> dom/<id>.jpg, dom/nokkel.json (hvem som er B og C), dom/like.json (hus der arket ikke endrer bildet)."""
import glob, json, math, os, random, subprocess, sys
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat
H = os.path.expanduser('~/sot-maskin/gemini-test')
W = os.path.expanduser('~/sot-maskin/gemini-ligner')
PW = os.path.expanduser('~/sot-maskin/repo/node_modules/playwright/index.js')
sys.path.insert(0, W)
try:
    import datalag
    til = datalag.til_modell
except Exception as e:
    til = None; print('datalag ikke lastet:', e)
kam = {}
for f in glob.glob(os.path.join(H, 'sv-alle', 'hent-*.json')):
    kam.update(json.load(open(f)))
har = lambda n: n in kam and os.path.exists(os.path.join(H, 'sv-alle', n + '.jpg'))


def geo(F, k):
    """(avstand, rett paa 0..1) fra kamera k til fasaden F."""
    if til is None or not isinstance(F.get('venstre'), list) or not isinstance(F.get('hoyre'), list):
        return None
    c = til(kam[k]['lon'], kam[k]['lat']); L, R = F['venstre'], F['hoyre']
    m = ((L[0] + R[0]) / 2, (L[1] + R[1]) / 2); v = (m[0] - c[0], m[1] - c[1]); d = (R[0] - L[0], R[1] - L[1])
    a, b = math.hypot(*v), math.hypot(*d)
    if a < 0.5 or b < 0.5:
        return None
    return a, abs(d[0] * v[1] - d[1] * v[0]) / (a * b)


ok = json.load(open(os.path.join(H, 'oppdrag', '25-kandidater.json')))['ok']
valg, uten = {}, []
for id_ in ok:
    a = json.load(open(os.path.join(W, 'kilder', 'husark', id_ + '.json'), encoding='utf8'))
    fas = sorted([f for f in a['fasader'] if f.get('elementer')], key=lambda f: -len(f['elementer']))
    mine = sorted(k for k in kam if k.startswith(id_ + '-') and har(k))
    if not mine:
        uten.append(id_); continue
    F = fas[0]; b = F.get('bilde') if isinstance(F.get('bilde'), str) else ''
    n, hvordan = None, None
    if har(id_ + '-' + b):
        n, hvordan = id_ + '-' + b, 'fasadens bilde'
    if not n and b:
        pre = sorted((k for k in mine if b.startswith(k[len(id_) + 1:]) or k[len(id_) + 1:].startswith(b)), key=lambda k: -len(k))
        if pre:
            n, hvordan = pre[0], 'samme vegg-skudd'
    if not n:
        g = [(geo(F, k), k) for k in mine]; g = [(t, k) for t, k in g if t]
        if g:
            t, n = max(g, key=lambda x: x[0][1] - x[0][0] / 60.0); hvordan = 'mest rett paa (%.2f, %.0f m)' % (t[1], t[0])
        else:
            n, hvordan = mine[0], 'reserve'
    t = geo(F, n)
    valg[id_] = dict(bilde=n, fasade=F.get('navn'), elementer=len(F['elementer']), valgt=hvordan, avstand=round(t[0], 1) if t else None, rett=round(t[1], 2) if t else None)
print('VALGT', len(valg), 'UTEN BILDE', len(uten), uten[:12], flush=True)
pkt = [dict(navn=id_, lat=kam[v['bilde']]['lat'], lon=kam[v['bilde']]['lon'], heading=kam[v['bilde']]['heading'],
            pitch=min(kam[v['bilde']].get('pitch', 88.5), 88.5), fov=min(kam[v['bilde']].get('fov', 90), 110), oye=2.5) for id_, v in valg.items()]
fw, fh = Image.open(os.path.join(H, 'sv-alle', next(iter(valg.values()))['bilde'] + '.jpg')).size
bw = 1280; bh = int(round(bw * fh / fw))
print('FOTO', fw, fh, 'TEGNING', bw, bh, flush=True)
env = dict(os.environ, PW_GPU='1', PW_MODUL=PW, BREDDE=str(bw), HOYDE=str(bh), PATH='/usr/local/bin:' + os.environ.get('PATH', ''))
D = os.path.join(H, 'dom'); os.makedirs(D, exist_ok=True)
if '--bare-ark' not in sys.argv:
    for mappe in ('lest-naa', 'lest-ark'):
        ut = os.path.join(D, mappe); os.makedirs(ut, exist_ok=True)
        pf = os.path.join(ut, 'standpunkter.json'); json.dump(pkt, open(pf, 'w'))
        r = subprocess.run(['node', os.path.join(W, 'verktoy', 'gatekamera.mjs'), os.path.join(W, 'ut', mappe, 'index.html'), pf, ut], cwd=W, env=env, capture_output=True, text=True)
        print(mappe, 'exit', r.returncode, (r.stdout + r.stderr)[-120:].replace('\n', ' / '), flush=True)
f = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 34)
pw = 900; ph = int(round(pw * fh / fw)); topp = 50
for g in glob.glob(os.path.join(D, '*.jpg')):
    os.remove(g)


def klipp(im, andel):
    w, h = im.size; cw, ch = int(w * andel), int(h * andel)
    x0, y0 = (w - cw) // 2, (h - ch) // 2
    return im.crop((x0, y0, x0 + cw, y0 + ch)).resize((pw, ph), Image.LANCZOS)


nokkel, like = {}, {}
for id_, v in valg.items():
    naa, ark = os.path.join(D, 'lest-naa', id_ + '.png'), os.path.join(D, 'lest-ark', id_ + '.png')
    if not (os.path.exists(naa) and os.path.exists(ark)):
        like[id_] = 'mangler tegning'; continue
    A, B = Image.open(naa).convert('RGB'), Image.open(ark).convert('RGB')
    d = ImageChops.difference(A, B).convert('L').point(lambda p: 255 if p > 24 else 0)
    andel = ImageStat.Stat(d).mean[0] / 255.0
    v['endret_andel'] = round(andel, 4)
    if andel < 0.002:
        like[id_] = 'arket endrer ikke bildet (%.4f)' % andel; continue
    av = v.get('avstand') or 0
    kl = 1.0 if av < 16 else (0.72 if av < 30 else 0.5)
    v['klipp'] = kl
    rekke = ['naa', 'ark']; random.Random(id_).shuffle(rekke)
    bilder = dict(naa=A, ark=B)
    img = Image.new('RGB', (pw * 3 + 20, ph + topp), (250, 250, 248)); t = ImageDraw.Draw(img)
    for c, (tekst, im) in enumerate([('A  FOTO', Image.open(os.path.join(H, 'sv-alle', v['bilde'] + '.jpg')).convert('RGB')), ('B  TEGNING', bilder[rekke[0]]), ('C  TEGNING', bilder[rekke[1]])]):
        x = c * (pw + 10)
        t.text((x + 8, 8), tekst, fill=(20, 20, 20), font=f)
        img.paste(klipp(im, kl), (x, topp))
        t.polygon([(x + pw // 2 - 14, topp - 26), (x + pw // 2 + 14, topp - 26), (x + pw // 2, topp - 2)], fill=(220, 30, 30))
    img.save(os.path.join(D, id_ + '.jpg'), quality=88)
    nokkel[id_] = dict(v, B=rekke[0], C=rekke[1])
json.dump(nokkel, open(os.path.join(D, 'nokkel.json'), 'w'), ensure_ascii=False, indent=0)
json.dump(dict(like=like, uten_bilde=uten), open(os.path.join(D, 'like.json'), 'w'), ensure_ascii=False, indent=0)
print('DOMSBILDER', len(nokkel), 'LIKE', len(like), 'UTEN BILDE', len(uten))
import collections
print(collections.Counter(v['valgt'].split(' (')[0] for v in nokkel.values()).most_common())
