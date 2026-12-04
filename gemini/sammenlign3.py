#!/usr/bin/env python3
"""Tre utgaver mot fotoet (Vegar 03.12: «er /lest bedre enn /prove og /rask?»). Henter prove/rask/lest slik de LIGGER UTE (pages/gh-pages),
tegner samme hus fra samme sted i alle tre, fra gata og ovenfra. -> ark/s3-gate-N.jpg, ark/s3-oven-N.jpg (+ kopi i UT hvis satt).
Bruk: /usr/bin/python3 sammenlign3.py   (env UT=<mappe for kopier>, ANKER="id id" overstyrer ankerhusene)"""
import glob, json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__))
ROT = os.path.dirname(H)
W = os.path.join(ROT, 'gemini-ligner'); R = os.path.join(ROT, 'rask-samlet')
PW = os.path.join(ROT, 'repo', 'node_modules', 'playwright', 'index.js')
ARB = os.path.join(H, 's3'); os.makedirs(ARB, exist_ok=True)
UTG = [('prove', '/PROVE'), ('rask', '/RASK'), ('lest', '/LEST')]
meta = {}
for u, _ in UTG:
    os.makedirs(os.path.join(ARB, u), exist_ok=True)
    b = subprocess.run(['git', '-C', R, 'show', 'pages/gh-pages:%s/index.html' % u], capture_output=True).stdout
    open(os.path.join(ARB, u, 'index.html'), 'wb').write(b)
    t = b[:4000].decode('utf8', 'ignore'); i = t.find('name="kilde" content="')
    meta[u] = t[i + 22:i + 30].split('"')[0] if i > 0 else '?'
print('UTE', meta, flush=True)
kam = {}
for f in glob.glob(os.path.join(H, 'sv-alle', 'hent-*.json')):
    kam.update(json.load(open(f)))
def har(n): return n in kam and os.path.exists(os.path.join(H, 'sv-alle', n + '.jpg'))
def bilde_for(id_, foretrukket=None):
    if foretrukket and har(foretrukket): return foretrukket
    k = sorted(n for n in kam if n.startswith(id_ + '-') and har(n))
    return k[0] if k else None
# A: hus der /lest er ulik /rask (målt lagt inn)
inn = {}
for l in open(os.path.join(H, 'maalt-bygg.log'), encoding='utf-8'):
    d = [s.strip() for s in l.split(',')]
    if len(d) == 4 and d[3].isdigit(): inn[(d[0], d[1])] = int(d[3])
A = {}
for (id_, vegg), ant in sorted(inn.items(), key=lambda t: -t[1]):
    if id_ in A: continue
    p = os.path.join(H, 'maalt-inn', id_ + '.json')
    if not os.path.exists(p): continue
    m = json.load(open(p)); fa = next((x for x in m['fasader'] if str(x['vegg']) == vegg), None)
    n = bilde_for(id_, '%s-%s' % (id_, fa['bilde']) if fa else None)
    if n: A[id_] = n
# B: hus der /rask er ulik /prove (husark endret mellom de to kildene)
r = subprocess.run(['git', '-C', R, 'diff', '--name-only', '358dec1', 'ac474b0', '--', 'kilder/husark'], capture_output=True, text=True).stdout
B = {}
for l in r.splitlines():
    if '/skudd/' in l or not l.endswith('.json'): continue
    id_ = os.path.basename(l)[:-5]
    n = bilde_for(id_)
    if n: B[id_] = n
anker = os.environ.get('ANKER', 'bnr-193918239 bnr-193867588 bnr-193867987 bnr-193870317 bnr-193991718 bnr-13394024').split()
C = {i: bilde_for(i) for i in anker if bilde_for(i)}
def spre(d, n, unnta):
    k = sorted(i for i in d if i not in unnta)
    if len(k) <= n: return k
    s = len(k) / float(n); return [k[int(j * s + s / 2)] for j in range(n)]
vA = spre(A, 7, set(C)); vB = spre(B, 7, set(C) | set(vA))
valg = [(i, C[i], 'ANKER') for i in C] + [(i, A[i], 'LEST ulik RASK') for i in vA] + [(i, B[i], 'RASK ulik PROVE') for i in vB]
print('A', len(A), 'B', len(B), 'C', len(C), 'valgt', len(valg), flush=True)
json.dump(valg, open(os.path.join(ARB, 'valg.json'), 'w'))
pkt = []
for id_, n, _ in valg:
    k = kam[n]
    pkt.append(dict(navn=n, lat=k['lat'], lon=k['lon'], heading=k['heading'], pitch=min(k.get('pitch', 88.5), 88.5), fov=min(k.get('fov', 90), 110), oye=2.5))
    pkt.append(dict(navn=n + '-oven', lat=k['lat'], lon=k['lon'], heading=k['heading'], pitch=58, fov=60, oye=24))
env = dict(os.environ, PW_GPU='1', PW_MODUL=PW, BREDDE='1280', HOYDE='720', PATH='/usr/local/bin:' + os.environ.get('PATH', ''))
for u, _ in UTG:
    ut = os.path.join(ARB, u); pf = os.path.join(ut, 'standpunkter.json'); json.dump(pkt, open(pf, 'w'))
    q = subprocess.run(['node', os.path.join(W, 'verktoy', 'gatekamera.mjs'), os.path.join(ut, 'index.html'), pf, ut], cwd=W, env=env, capture_output=True, text=True)
    print(u, 'exit', q.returncode, (q.stdout + q.stderr)[-300:].replace('\n', ' / '), flush=True)
f = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 17)
def ark(navn, rader, kol, pw, ph, per):
    filer = []; nk = len(kol(*rader[0]))
    for s in range(0, len(rader), per):
        del_ = rader[s:s + per]; topp = 26
        a = Image.new('RGB', (pw * nk + 6 * (nk - 1), (ph + topp + 6) * len(del_)), (250, 250, 248)); d = ImageDraw.Draw(a)
        for r_, (id_, n, gruppe) in enumerate(del_):
            for c, (tekst, sti) in enumerate(kol(id_, n, gruppe)):
                x, y = c * (pw + 6), r_ * (ph + topp + 6)
                d.text((x + 4, y + 4), tekst, fill=(20, 20, 20), font=f)
                if os.path.exists(sti): a.paste(Image.open(sti).convert('RGB').resize((pw, ph)), (x, y + topp))
        ut = os.path.join(H, 'ark', '%s-%d.jpg' % (navn, s // per + 1)); a.save(ut, quality=82); filer.append(ut)
        if os.environ.get('UT'): a.save(os.path.join(os.environ['UT'], os.path.basename(ut)), quality=82)
    return filer
def gate(id_, n, g):
    return [('FOTO %s  [%s]' % (n, g), os.path.join(H, 'sv-alle', n + '.jpg'))] + [('%s %s' % (t, meta[u]), os.path.join(ARB, u, n + '.png')) for u, t in UTG]
def oven(id_, n, g):
    return [('%s %s  %s' % (t, n if u == 'prove' else '', g if u == 'prove' else ''), os.path.join(ARB, u, n + '-oven.png')) for u, t in UTG]
print('ARK', ark('s3-gate', valg, gate, 384, 216, 5), ark('s3-oven', valg, oven, 512, 288, 5), flush=True)
print('FERDIG', flush=True)
