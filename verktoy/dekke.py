#!/usr/bin/env python3
"""Bar bakke: land i kartet som ikke har noe dekke (Vegar 22.11, PAG-1775: «Alle de hvite områdene må også fylles på med grus
eller gress»). Kartet tegner terrenget lyst (0xefece4) der ingenting annet ligger; det er «bar bakke» og finnes ikke i virkeligheten.

    python3 verktoy/dekke.py bar [omraade]      bar bakke per sammenhengende flate (m²), hele terrengrammen eller et område
    python3 verktoy/dekke.py fyll <omraade> [-n] dekker den bare bakken i området fra ortofoto 2024: grønt = gress, ellers grus;
                                                bart fjell (lyst grått, ru) ved vannet = svaberg. Skriver flatene i data/flater.json
                                                (id fl-<n> i id-registeret) med kilde og grunn per flate. -n: bare vis. DEKKE_ARK=<fil.jpg>: kontrollbilde.
    python3 verktoy/dekke.py ark <omraade> <ut.jpg>   ortofoto med bar bakke (magenta) og dekket som fylles (gult/grønt/grått)

Område: navn i OMRAADER (modellmeter-polygon). Regelen (regler/53_ingen_bar_bakke.py) bruker maske() og samme definisjon.

Dekke = alt kartet tegner oppå terrenget, slik src/03, 08, 17 og 05 gjør det:
  terrenggress (src/08: det gamle festningsbitmapet, landskap.fest, sirkelfortets gårdsplass), grøntflatene (gront), gårdsrommenes
  gress, flatene (flater, alle typer med farge), fortets grus, parkering med flate, brosteinsgrunnen, veiene (båndbredde w),
  husene, bryggene og terrassene. Belagte gårdsrom uten egen flate er ikke dekke (de tegnes ikke).
Land = terrengrammen (data/bakke.json) minus vannet (data/vann.json, samme rastrering som regel 16).
"""
import json, math, os, sys, time
ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT, 'verktoy'))
import datalag

MPP = 0.5          # m per piksel i masken
SMAL = 1.0         # m: bare striper smalere enn ca. 2 × dette (fuger mellom to flater) regnes ikke
# områder som skal være helt dekket (modellmeter). Isegran: øya og parken vest for Minehallen; vestkanten er DOM-fila (x −512), utenfor den kan et hus ikke skilles fra bakken.
OMRAADER = {
    'isegran': [[-512, -230], [-512, 160], [-230, 160], [-230, -230]],
}


def ramme():
    d = json.load(open(os.path.join(ROT, 'data', 'bakke.json'), encoding='utf8'))
    return d['x0'], d['y0'], d['x0'] + (d['nx'] - 1) * d['g'], d['y0'] + (d['ny'] - 1) * d['g']


def _rist(R, mpp=MPP):
    x0, y0, x1, y1 = R
    W, H = int(math.ceil((x1 - x0) / mpp)), int(math.ceil((y1 - y0) / mpp))
    return W, H, (lambda x, y: ((x - x0) / mpp, (y1 - y) / mpp))


def maske(d=None, R=None, mpp=MPP):
    """(land, dekket, px, R) som uint8-maskene i rutenettet over R (standard: terrengrammen)."""
    import cv2, numpy as np
    d = d or datalag.alle(); R = R or ramme(); W, H, px = _rist(R, mpp)
    P = lambda p: np.round(np.array([px(q[0], q[1]) for q in p]) * 8).astype(np.int32)
    def fyll(M, p, v=1):
        if p and len(p) >= 3: cv2.fillPoly(M, [P(p)], v, shift=3)
    # land: ikke vann
    vann = np.zeros((H, W), np.uint8)
    for w in d['vann']:
        if w.get('skjul'): continue
        fyll(vann, w['p'])
        for h in w.get('h', []): fyll(vann, h, 0)
    land = (1 - vann).astype(np.uint8)
    D = np.zeros((H, W), np.uint8)
    # terrenggress (src/08): gamle festningsbitmapet + landskap.fest + sirkelfortets gårdsplass
    T = d['landskap'].get('terreng')
    if T and T.get('m'):
        import base64
        mb = np.frombuffer(base64.b64decode(T['m']), np.uint8); bits = np.unpackbits(mb)[:T['nx'] * T['ny']].reshape(T['ny'], T['nx'])
        ys, xs = np.nonzero(bits)
        for j, i in zip(ys, xs):
            x, y = T['x0'] + i * T['g'], T['y0'] + j * T['g']; c, r = px(x, y); s = T['g'] / mpp / 2
            cv2.rectangle(D, (int(c - s), int(r - s)), (int(c + s), int(r + s)), 1, -1)
    for p in d['landskap'].get('fest', []): fyll(D, p)
    for b in d['bygg']:
        if b.get('skjul'): continue
        F = b.get('fort')
        if F:
            c, r = px(F['cx'], F['cy']); cv2.circle(D, (int(c), int(r)), int((F.get('ro') or 16) / mpp), 1, -1)
            for p in F.get('grus', []): fyll(D, p)
        if b.get('p'): fyll(D, b['p'])
    for g in d['gront']:
        if not g.get('skjul'): fyll(D, g['p'])
    for g in d.get('gardsrom', []):
        if g.get('skjul'): continue
        if g.get('gress'):
            for q in g['gress']: fyll(D, q)
        elif g.get('typ') == 'gress': fyll(D, g['p'])
    for f in d.get('flater', []):
        if not f.get('skjul'): fyll(D, f['p'])
    for p in d.get('parkering', []):
        if p.get('p') and not p.get('skjul'): fyll(D, p['p'])
    if d.get('brostein') and len(d['brostein']) > 2: fyll(D, d['brostein'])
    for k in ('brygger', 'terrasser'):
        for o in d.get(k, []):
            if isinstance(o, dict) and o.get('p') and not o.get('skjul'): fyll(D, o['p'])
    for v in d['landskap']['veier']:
        Q = np.round(np.array([px(q[0], q[1]) for q in v['p']])).astype(np.int32)
        cv2.polylines(D, [Q], False, 1, max(1, int(round(v['w'] / mpp))))
    return land, D, px, R


def bar(d=None, R=None, mpp=MPP, omraade=None):
    """Bar bakke: [(areal m², midtpunkt (x, y), kontur i modellmeter)] størst først, og masken."""
    import cv2, numpy as np
    land, D, px, R = maske(d, R, mpp)
    B = (land & (1 - D)).astype(np.uint8)
    if omraade:
        M = np.zeros_like(B); cv2.fillPoly(M, [np.round(np.array([px(*q) for q in omraade])).astype(np.int32)], 1); B &= M
    k = max(1, int(round(2 * SMAL / mpp))) | 1
    B = cv2.morphologyEx(B, cv2.MORPH_OPEN, np.ones((k, k), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(B, connectivity=8)
    x0, y0, x1, y1 = R; ut = []
    for i in range(1, n):
        a = st[i, cv2.CC_STAT_AREA] * mpp * mpp
        if a < 4: continue
        m = (lab == i).astype(np.uint8); ys, xs = np.nonzero(m)
        ut.append((round(a, 1), (round(x0 + xs.mean() * mpp, 1), round(y1 - ys.mean() * mpp, 1)), i))
    ut.sort(key=lambda t: -t[0])
    return ut, B, lab, px, R


def ndsm(R, mpp=MPP):
    """DOM − DTM (Kartverket NHM 1 m, rapport/hoyder/kilder) i rutenettet over R."""
    import importlib.util, numpy as np
    H = os.path.join(ROT, 'rapport', 'hoyder')
    spec = importlib.util.spec_from_file_location('hent', os.path.join(H, 'hent.py')); hent = importlib.util.module_from_spec(spec); spec.loader.exec_module(hent)
    dom, gt = hent.les(os.path.join(H, 'kilder', 'dom1_25832.tif')); dtm, _ = hent.les(os.path.join(H, 'kilder', 'dtm1_25832.tif'))
    SH = np.array(json.load(open(os.path.join(H, 'tall.json')))['forskyvning']); ex0, ny0, dx, dy = gt
    W, Hh, px = _rist(R, mpp); x0, y0, x1, y1 = R
    xs = x0 + (np.arange(W) + 0.5) * mpp; ys = y1 - (np.arange(Hh) + 0.5) * mpp
    X, Y = np.meshgrid(xs, ys); U = hent.til_utm(np.stack([X.ravel(), Y.ravel()], 1)) + SH
    c = np.clip(((U[:, 0] - ex0) / dx).astype(int), 0, dom.shape[1] - 1); r = np.clip(((ny0 - U[:, 1]) / dy).astype(int), 0, dom.shape[0] - 1)
    ci = ((U[:, 0] - ex0) / dx).astype(int); ri = ((ny0 - U[:, 1]) / dy).astype(int)
    inne = (ci >= 0) & (ci < dom.shape[1]) & (ri >= 0) & (ri < dom.shape[0])   # utenfor DOM-fila: ingen høyde (0), ikke kantverdien
    return np.where(inne, dom[r, c] - dtm[r, c], 0).reshape(Hh, W)


def hus_uten_modell(d, R, px, shape, mpp=MPP):
    """Bygg Matrikkelen har (bygningspunkt, status TB/MB/IP) som modellen ikke tegner: taket rundt punktet (DOM − DTM > 2 m,
    sammenhengende, innen 30 m). Der er det et hus, ikke bakke; flaten fylles ikke, og regelen fører den som manglende hus."""
    import cv2, numpy as np
    from shapely.geometry import Point, Polygon
    pol = [Polygon(b['p']).buffer(1.0) for b in d['bygg'] if b.get('p') and not b.get('skjul') and len(b['p']) >= 3]
    N = ndsm(R, mpp); hoy = (N > 2.0).astype(np.uint8); ut = np.zeros(shape, np.uint8); liste = []
    n, lab = cv2.connectedComponents(hoy, connectivity=4)
    for m in json.load(open(os.path.join(ROT, 'kilder', 'matrikkel-bygningspunkt.json')))['punkter']:
        x, y = datalag.til_modell(*m['lonlat'])
        if not (R[0] < x < R[2] and R[1] < y < R[3]) or any(p.contains(Point(x, y)) for p in pol): continue
        c, r = [int(v) for v in px(x, y)]
        if not (0 <= r < shape[0] and 0 <= c < shape[1]) or lab[r, c] == 0: continue
        k = (lab == lab[r, c]).astype(np.uint8); ys, xs = np.nonzero(k)
        if (xs.max() - xs.min()) * mpp > 60 or (ys.max() - ys.min()) * mpp > 60: continue   # skog, ikke tak
        ut |= k; liste.append((m['bygningsnummer'], round(x, 1), round(y, 1), round(k.sum() * mpp * mpp)))
    return ut, liste


# ---- fylling fra ortofotoet ----
def _klasser(im):
    """Per piksel i ortofotoet: 0 grus (lyst grått/beige og alt annet), 1 gress, 2 svaberg (lyst grått, ru, umettet)."""
    import cv2, numpy as np
    import flater as F
    g = F.gront_maske(im)
    grå = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    mu = cv2.blur(grå, (9, 9)); sd = np.sqrt(np.maximum(cv2.blur(grå * grå, (9, 9)) - mu * mu, 0))
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    berg = ((hsv[..., 1] < 40) & (sd > 18)).astype(np.uint8)
    k = np.zeros(im.shape[:2], np.uint8); k[g > 0] = 1; k[(berg > 0) & (g == 0)] = 2
    k[(hsv[..., 2] < 95) & (g == 0)] = 255      # skygge (trær, hus): klassen tas fra omgivelsene
    return k


def _polygoner(M, x0, y1, mpp=MPP, minste=6.0):
    """Masken som polygoner uten hull (kartet tegner bare ytterkanten, src/17): flater med hull deles med en loddrett linje
    gjennom hvert hull til ingen hull er igjen. Forenklet 0,4 m. Gir [(punkter, areal)]."""
    import cv2, numpy as np
    from shapely.geometry import Polygon, LineString
    from shapely.ops import split
    cs, hier = cv2.findContours(M, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    if hier is None: return []
    til = lambda c: [(x0 + (q[0][0] + 0.5) * mpp, y1 - (q[0][1] + 0.5) * mpp) for q in c]
    ut = []
    for i, c in enumerate(cs):
        if hier[0][i][3] != -1 or len(c) < 3: continue
        hull = []; j = hier[0][i][2]
        while j != -1:
            if len(cs[j]) >= 3 and cv2.contourArea(cs[j]) * mpp * mpp >= 2: hull.append(til(cs[j]))
            j = hier[0][j][0]
        P = Polygon(til(c), hull).buffer(0).simplify(0.4)
        ko = [P]; ferdig = []
        for _ in range(200):
            if not ko: break
            q = ko.pop()
            for g in getattr(q, 'geoms', [q]):
                if g.is_empty or g.area < minste: continue
                if not g.interiors: ferdig.append(g); continue
                hx = g.interiors[0].centroid.x; b = g.bounds
                deler = split(g, LineString([(hx, b[1] - 1), (hx, b[3] + 1)]))
                ko.extend(deler.geoms)
        for g in ferdig:
            pts = [[round(x, 1), round(y, 1)] for x, y in list(g.exterior.coords)[:-1]]
            if len(pts) >= 3: ut.append((pts, g.area))
    return ut


def fyll(navn, skriv=True):
    """Den bare bakken i området fylles: hver piksel får klassen ortofotoet viser der (gress / grus / svaberg), utjevnet over 2 m,
    og klassene vektoriseres til polygoner (Douglas-Peucker 0,4 m). Svaberg bare innen 12 m fra vannet."""
    import cv2, numpy as np
    import flater as F
    d = datalag.alle(); omr = OMRAADER[navn]
    xs = [q[0] for q in omr]; ys = [q[1] for q in omr]
    R = (min(xs), min(ys), max(xs), max(ys))   # også utenfor terrengrammen: flatene legges da i kanthøyden (src/08 hTer)
    ut, B, lab, px, R = bar(d, R, MPP, omr)
    HUS, husliste = hus_uten_modell(d, R, px, B.shape)
    B = B & (1 - cv2.dilate(HUS, np.ones((3, 3), np.uint8)))
    for h in husliste: print('  hus i Matrikkelen uten modell (fylles ikke):', h)
    im, opx = F.ortofoto(*R, MPP)
    if im.shape[:2] != B.shape: im = cv2.resize(im, (B.shape[1], B.shape[0]), interpolation=cv2.INTER_AREA)
    K = _klasser(im)
    land, _, _, _ = maske(d, R, MPP)
    naer_vann = cv2.dilate((1 - land).astype(np.uint8), np.ones((int(24 / MPP) | 1,) * 2, np.uint8))
    K[(K == 2) & (naer_vann == 0)] = 0
    # skygge får flertallet rundt seg (6 m), deretter flertall i 2 m-vindu, så flatene får rolige kanter
    s6 = int(6 / MPP) | 1
    stem = np.stack([cv2.blur((K == c).astype(np.float32), (s6, s6)) for c in range(3)])
    K = np.where(K == 255, stem.argmax(0), K).astype(np.uint8)
    s = int(2 / MPP) | 1
    stem = np.stack([cv2.blur((K == c).astype(np.float32), (s, s)) for c in range(3)])
    K = stem.argmax(0).astype(np.uint8)
    # fyll litt inn under naboflatene (0,5 m), så det ikke står en lys fuge igjen mellom gammel og ny flate
    Bf = cv2.dilate(B, np.ones((3, 3), np.uint8)) & land
    TYP = {1: 'gress', 0: 'grus', 2: 'svaberg'}
    x0, y0, x1, y1 = R; rett = datalag.les('rettelser'); reg = open(os.path.join(ROT, 'kilder', 'id-register.txt')).read().split()
    brukt = {int(i[3:]) for i in reg if i.startswith('fl-') and i[3:].isdigit()} | {int(f['id'][3:]) for f in d['flater'] if f['id'][3:].isdigit()}
    nr = max(brukt) + 1; nye = []; dato = time.strftime('%Y-%m-%d'); tall = {}
    for c, typ in TYP.items():
        M = ((K == c) & (Bf > 0)).astype(np.uint8)
        M = cv2.morphologyEx(M, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        for p, a in _polygoner(M, x0, y1):
            fid = f'fl-{nr}'; nr += 1; tall[typ] = tall.get(typ, 0) + a
            grunn = (f"bar bakke ({navn}) dekket etter ortofoto 2024: {'grønt' if c == 1 else 'lyst grått, ru (fjell)' if c == 2 else 'lyst grått/beige'}"
                     f" i {a:.0f} m² (verktoy/dekke.py fyll {navn}, Vegar 22.11: «Alle de hvite områdene må også fylles på med grus eller gress»)")
            nye.append({'emne': 'flater', 'id': fid, 'op': 'ny', 'hvem': 'Studio', 'dato': dato, 'grunn': grunn,
                        'verdi': {'id': fid, 'typ': typ, 'p': p, 'grunn': grunn, 'kilde': 'ortofoto 2024 (verktoy/dekke.py)', 'omraade': navn}})
    print(len(nye), 'nye flater', {k: round(v) for k, v in tall.items()}, 'm²')
    if os.environ.get('DEKKE_ARK'):   # kontrollbilde: ortofotoet med de nye flatene (grønt gress, gult grus, grått svaberg, rødt hus uten modell)
        o = im.copy(); FG = {'gress': (60, 200, 60), 'grus': (80, 220, 240), 'svaberg': (160, 160, 160)}
        for r in nye:
            Q = np.round(np.array([px(*q) for q in r['verdi']['p']])).astype(np.int32)
            cv2.fillPoly(o, [Q], FG[r['verdi']['typ']]); cv2.polylines(im, [Q], True, FG[r['verdi']['typ']], 1)
        o[HUS > 0] = (40, 40, 230)
        cv2.imwrite(os.environ['DEKKE_ARK'], cv2.addWeighted(o, 0.55, im, 0.45, 0))
    if skriv:
        # grunndataene, ikke rettelseslaget: regel 14 krever at hver fl-id finnes i data/flater.json (bakke.py overflater beholder
        # flater som ikke er «ortofoto 2024 klassifisert»)
        fil = os.path.join(ROT, 'data', 'flater.json'); s = open(fil, encoding='utf8').read().rstrip()
        s = s[:-1].rstrip() + ',\n' + ',\n'.join(json.dumps(r['verdi'], ensure_ascii=False, separators=(',', ':')) for r in nye) + '\n]\n'
        open(fil, 'w', encoding='utf8').write(s)
        with open(os.path.join(ROT, 'kilder', 'id-register.txt'), 'a') as f:
            for r in nye: f.write(r['id'] + '\n')
    return nye


def ark(navn, ut):
    import cv2, numpy as np
    import flater as F
    omr = OMRAADER[navn]; xs = [q[0] for q in omr]; ys = [q[1] for q in omr]; R = (min(xs), min(ys), max(xs), max(ys))
    res, B, lab, px, R = bar(None, R, 0.25, omr)
    im, _ = F.ortofoto(*R, 0.25)
    lag = im.copy(); lag[B > 0] = (255, 0, 255)
    o = cv2.addWeighted(lag, 0.55, im, 0.45, 0)
    cv2.putText(o, f"bar bakke {sum(a for a, _, _ in res):.0f} m2 ({navn})", (10, 30), 0, 0.8, (255, 255, 255), 2)
    cv2.imwrite(ut, o)


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == 'bar':
        omr = OMRAADER.get(a[1]) if len(a) > 1 else None
        res, *_ = bar(omraade=omr)
        print(f"bar bakke: {sum(r[0] for r in res):.0f} m² i {len(res)} flater")
        for r in res[:25]: print(f"  {r[0]:8.0f} m²  ved {r[1]}")
    elif a[0] == 'fyll': fyll(a[1], skriv='-n' not in a)
    elif a[0] == 'ark': ark(a[1], a[2])
