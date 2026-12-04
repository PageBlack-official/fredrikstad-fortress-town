#!/usr/bin/env python3
"""Husark, mål fra bildet (PAG-1724): et punkt i et Street View-skjermbilde -> (u, z) på fasaden. u = meter fra venstre hjørne
sett utenfra (mot veggen), z = meter over kameraets bakke (kamera 2,5 m over bakken der bilen sto). Kamera fra hent-*.json
(panorama-posisjon, retning, pitch, loddrett synsvinkel), fasaden fra kilder/husark/skudd/<id>.json (a, b).

    python3 verktoy/husark_maal.py <id> <del> x,y [x,y ...]     f.eks.  bnr-193918239 v9 320,480 700,690
Bildet er rettlinjet (Street View i nettleseren tegner perspektiv, ikke fiskeøye), så strålen fra kameraet gjennom pikselen
skjæres med veggens loddrette plan. Usikkerhet: Googles posisjon kan ligge 1–3 m feil; kontroller mot et kjent mål (veggens
lengde mellom hjørnene) og skaler (skriv hva du målte mot i husarket)."""
import glob, json, math, os, sys
ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT)
import datalag  # noqa: E402
W, H = 1280, 720


def kamera(id_, del_):
    for f in glob.glob(os.path.join(ROT, 'rapport', 'hus', 'sv', 'hent-*.json')) + glob.glob(os.path.join(ROT, 'rapport', 'hus2', 'sv', 'hent-*.json')):
        k = json.load(open(f)).get(f'{id_}-{del_}')
        if k: return k
    raise SystemExit(f'{id_}-{del_} ikke hentet')


def fasade(id_, del_):
    for s in json.load(open(os.environ.get('SKUDD') or os.path.join(ROT, 'kilder', 'husark', 'skudd', id_ + '.json'))):
        if s['del_'] == del_.rstrip('k'):
            return s
    raise SystemExit('fasade ikke i skuddlista')


def til_fasade(k, F, px, py, oye=2.5):
    cx, cy = datalag.til_modell(k['lon'], k['lat'])
    h, p = math.radians(k['heading']), math.radians(k['pitch'] - 90)
    tv = math.tan(math.radians(k['fov'] / 2)); th = tv * W / H
    X, Y = (px - W / 2) / (W / 2) * th, (H / 2 - py) / (H / 2) * tv
    f = (math.cos(p) * math.sin(h), math.cos(p) * math.cos(h), math.sin(p)); r = (math.cos(h), -math.sin(h), 0.0)
    u = (-math.sin(p) * math.sin(h), -math.sin(p) * math.cos(h), math.cos(p))
    d = [f[i] + X * r[i] + Y * u[i] for i in range(3)]
    a, b = F['a'], F['b']; L = math.hypot(b[0] - a[0], b[1] - a[1]); ex, ey = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = ey, -ex
    if (cx - a[0]) * nx + (cy - a[1]) * ny < 0: nx, ny = -nx, -ny          # normalen mot kameraet (utover)
    t = ((a[0] - cx) * nx + (a[1] - cy) * ny) / (d[0] * nx + d[1] * ny)
    qx, qy, qz = cx + d[0] * t, cy + d[1] * t, oye + d[2] * t
    hoyre = (-nx * 0 + ny * 1, -nx)                                         # sett utenfra (blikk = -n): høyre = (−n_y, n_x)·(−1)
    hoyre = (ny, -nx) if False else (-ny, nx)
    hoyre = (ny * -1 * -1, -nx) if False else hoyre
    # venstre hjørne sett utenfra: det av a/b som ligger minst langs «høyre»
    sa = a[0] * hoyre[0] + a[1] * hoyre[1]; sb = b[0] * hoyre[0] + b[1] * hoyre[1]; v0 = a if sa < sb else b
    return round((qx - v0[0]) * hoyre[0] + (qy - v0[1]) * hoyre[1], 2), round(qz, 2), round(t, 1)


if __name__ == '__main__':
    id_, del_ = sys.argv[1], sys.argv[2]; k = kamera(id_, del_); F = fasade(id_, del_)
    for s in sys.argv[3:]:
        x, y = map(float, s.split(','))
        print(s, '-> u %.2f  z %.2f  (avstand %.1f m)' % til_fasade(k, F, x, y))
