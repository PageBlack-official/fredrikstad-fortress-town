#!/usr/bin/env python3
"""Logikken over hele byen (fredag-3): trapp under dør og gesims på teglhus. Regelen står i datalag.legg_paa_logikk; dette skriver lista.

    ~/sot-maskin/py/bin/python verktoy/logikk.py              -> rapport/logikk/liste.md (dataene kartet tegner, med målt-laget)
    ~/sot-maskin/py/bin/python verktoy/logikk.py --bilder <før-commit>   -> ~/Claude/fredag-3-gate.jpg (før | etter fra gata, maks 16 hus)
"""
import collections, json, math, os, subprocess, sys

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT, 'verktoy'))
import datalag, fasit  # noqa: E402,E401


def data_og_logg():
    logg = []; ekte = datalag.legg_paa_logikk

    def med(data, bare=None, logg_=None):          # siste kjøring (etter målt-laget) gjelder
        logg.clear()
        return ekte(data, bare, logg)
    datalag.legg_paa_logikk = med
    try:
        d, _ = fasit.endelige_data()
    finally:
        datalag.legg_paa_logikk = ekte
    return d, logg


def liste(d, logg):
    I = {x['id']: x for x in d['bygg']}
    bort = {r['id'] for r in datalag.vegar_linjer() if r['felt'] == 'trapp'}
    logg = [(i, h, 'ikke', 'Vegars lag: trapp=bort') if h == 'trapp' and p == 'på' and i in bort else (i, h, p, t) for i, h, p, t in logg]
    L = ['# Logikken over hele byen: trapp under dør og gesims (datalag.legg_paa_logikk)', '']
    for hva, navn in (('trapp', 'Trapp under dør'), ('gesims', 'Gesims'), ('baand', 'Etasjebånd på tegl')):
        for p in ('på', 'ikke'):
            r = [(i, t) for i, h, q, t in logg if h == hva and q == p]
            if r:
                L += [f"## {navn}: {'lagt på' if p == 'på' else 'ikke'} ({len(r)} på {len({i for i, _ in r})} hus)", '']
                L += [f"- {i} {I[i].get('navn') or ''}: {t}" for i, t in r] + ['']
    os.makedirs(os.path.join(ROT, 'rapport', 'logikk'), exist_ok=True)
    open(os.path.join(ROT, 'rapport', 'logikk', 'liste.md'), 'w', encoding='utf8').write('\n'.join(L))
    print(collections.Counter((h, p) for _, h, p, _ in logg))


def bilder(d, fra):
    import importlib.util
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    from pyproj import Transformer
    from shapely.geometry import LineString, Point, Polygon
    from shapely.strtree import STRtree
    ARB = '/tmp/fredag-3-bilder'
    for u in ('foer', 'etter'):
        os.makedirs(os.path.join(ARB, u), exist_ok=True)
    open(os.path.join(ARB, 'foer', 'index.html'), 'wb').write(subprocess.run(['git', '-C', ROT, 'show', fra + ':ut/enkel/index.html'], capture_output=True, check=True).stdout)
    open(os.path.join(ARB, 'etter', 'index.html'), 'wb').write(open(os.path.join(ROT, 'ut', 'enkel', 'index.html'), 'rb').read())
    spec = importlib.util.spec_from_file_location('hent', os.path.join(ROT, 'rapport', 'hoyder', 'hent.py'))
    hent = importlib.util.module_from_spec(spec); spec.loader.exec_module(hent)
    T = Transformer.from_crs(3857, 4326, always_xy=True)
    B = [x for x in d['bygg'] if not x.get('skjul') and len(x.get('p') or []) > 2]
    P = [Polygon([q[:2] for q in x['p']]).buffer(0) for x in B]; TRE = STRtree(P)

    def kamera(navn, m, n, avst, z, vinkler, fov):
        best = None
        for v in vinkler:
            for a in avst:
                r = math.radians(v); u = (n[0] * math.cos(r) - n[1] * math.sin(r), n[0] * math.sin(r) + n[1] * math.cos(r))
                q = (m[0] + u[0] * a, m[1] + u[1] * a); S = LineString([q, (m[0] + u[0] * 0.6, m[1] + u[1] * 0.6)]).buffer(0.4)
                kost = abs(abs(v) - 30) / 100 + (avst[0] - a) / 20 + sum(5 + S.intersection(P[i]).area for i in TRE.query(S) if S.intersects(P[i]))
                if best is None or kost < best[0]:
                    best = (kost, q, u, a)
        _, q, u, a = best; lon, lat = T.transform(hent.X0 + q[0] * hent.S, hent.Y0 + q[1] * hent.S)
        return dict(navn=navn, lat=float(lat), lon=float(lon), heading=math.degrees(math.atan2(-u[0], -u[1])) % 360,
                    pitch=min(88.5, math.degrees(math.atan2(a, 2.5 - z)) if z < 2.5 else 88.5), fov=fov, oye=2.5)
    pkt, tekst = [], {}
    for x in B:
        tr = [t for t in x.get('trapper') or [] if t.get('regel')]; G = x.get('gesims') or {}
        if tr:
            t = max(tr, key=lambda t: t['h'])
            pkt.append(kamera(x['id'], (t['x'], t['y']), t['n'], (8, 6.5, 5), 1.0, (30, -30, 15, -15, 45, -45, 0), 60))
            tekst[x['id']] = f"trapp, {len(tr)} dør{'er' if len(tr) > 1 else ''}"
        elif G.get('regel'):
            k = max(G['kanter'], key=lambda k: math.hypot(k[2] - k[0], k[3] - k[1]))
            pkt.append(kamera(x['id'], ((k[0] + k[2]) / 2, (k[1] + k[3]) / 2), k[4:6], (13, 10, 7.5), 2.5, (30, -30, 15, -15, 45, -45, 0), 60))
            tekst[x['id']] = 'gesims'
    PW = os.path.join(os.path.dirname(ROT), 'repo', 'node_modules', 'playwright', 'index.js')
    env = dict(os.environ, PW_GPU='1', PW_MODUL=PW, BREDDE='1000', HOYDE='640', PATH='/usr/local/bin:' + os.environ.get('PATH', ''))
    for u in ('foer', 'etter'):
        m = os.path.join(ARB, u); pf = os.path.join(m, 'standpunkter.json'); json.dump(pkt, open(pf, 'w'))
        q = subprocess.run(['node', os.path.join(ROT, 'verktoy', 'gatekamera.mjs'), os.path.join(m, 'index.html'), pf, m], cwd=ROT, env=env, capture_output=True, text=True)
        print(u, 'exit', q.returncode, (q.stdout + q.stderr)[-160:].replace('\n', ' / '), flush=True)
    pw, ph, t = 396, 253, 24; F = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 15)
    les = lambda u, i: Image.open(os.path.join(ARB, u, i + '.png')).convert('RGB').resize((pw, ph))
    ulik = {p['navn']: float((np.abs(np.asarray(les('foer', p['navn']).convert('L'), float) - np.asarray(les('etter', p['navn']).convert('L'), float)) > 12).mean()) for p in pkt}
    syn = sorted((i for i in ulik if ulik[i] > 0.004), key=lambda i: -ulik[i])
    # 10 med trapp og 6 med gesims, Marketenteriet (fløyene) først; færre av det ene gir plass til det andre
    g = [i for i in syn if tekst[i] == 'gesims']; g.sort(key=lambda i: i != 'bnr-193868037'); tr = [i for i in syn if tekst[i] != 'gesims']
    ng = min(len(g), max(6, 16 - len(tr))); med = g[:ng] + tr[:16 - ng]
    print('synlig ulike:', len(syn), 'av', len(pkt), '| ikke synlig ulike:', [i for i in ulik if i not in syn])
    I = {x['id']: x for x in B}; rad = (len(med) + 1) // 2
    a = Image.new('RGB', (4 * pw + 16, rad * (ph + t + 4)), (250, 250, 248)); dr = ImageDraw.Draw(a)
    for j, i in enumerate(med):
        x0, y0 = (j % 2) * (2 * pw + 12), (j // 2) * (ph + t + 4)
        for k, (u, m) in enumerate((('foer', 'FØR'), ('etter', 'ETTER'))):
            a.paste(les(u, i), (x0 + k * (pw + 4), y0))
            dr.text((x0 + k * (pw + 4) + 6, y0 + 4), m, fill=(255, 255, 255), font=F, stroke_width=2, stroke_fill=(0, 0, 0))
        dr.text((x0 + 4, y0 + ph + 3), f"{i}  {I[i].get('navn') or ''}  ({tekst[i]})"[:95], fill=(20, 20, 20), font=F)
    a.save(os.path.expanduser('~/Claude/fredag-3-gate.jpg'), quality=85); print('ark', a.size, len(med))


if __name__ == '__main__':
    D, LOGG = data_og_logg()
    if '--bilder' in sys.argv:
        bilder(D, sys.argv[sys.argv.index('--bilder') + 1])
    else:
        liste(D, LOGG)
