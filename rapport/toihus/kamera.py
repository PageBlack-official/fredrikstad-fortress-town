# kamera.py: Vegars tre ståsteder (22.11) som gatekamera-standpunkter. Posisjonen er regnet fra fotoet: punktet fotoet sikter på,
# avstand og vinkel fra veggens normal. Skriver standpunkter.json (gatekamera.mjs).
import json, math, sys
sys.path.insert(0, '/Users/vegarbakken/sot-maskin/toihus'); import datalag as dl
def fra_modell(x, y):
    mx = x / dl._S + dl._MX0; my = y / dl._S + dl._MY0
    return math.degrees(math.atan(math.sinh(my / dl._R))), math.degrees(mx / dl._R)
V = json.load(open('vegger.json'))
def vegg(i, k): return next(w for w in V[i] if w['k'] == k)
def punkt(navn, i, k, u, avst, vinkel, fov, oye=1.6, pitch=88.5, dh=0.0):
    w = vegg(i, k); a = w['venstre']; c = w['hoyre']; L = w['L']; ex, ey = (c[0]-a[0])/L, (c[1]-a[1])/L; nx, ny = ey, -ex
    m = (a[0]+ex*u, a[1]+ey*u); v = math.radians(vinkel)      # vinkel > 0: kameraet står mot veggens venstre ende
    dx, dy = math.cos(v)*nx - math.sin(v)*ex, math.cos(v)*ny - math.sin(v)*ey
    cx, cy = m[0]+dx*avst, m[1]+dy*avst; lat, lon = fra_modell(cx, cy)
    hd = (math.degrees(math.atan2(m[0]-cx, m[1]-cy)) + 360 + dh) % 360
    return dict(navn=navn, lat=round(lat, 7), lon=round(lon, 7), heading=round(hd, 1), pitch=pitch, fov=fov, oye=oye, modell=[round(cx, 2), round(cy, 2)])
args = dict(a.split('=') for a in sys.argv[1:])
f = lambda k, d: float(args.get(k, d))
P = [punkt('vegar1', 'pb-69', 4, f('u1', 20.0), f('d1', 30), f('v1', 0), f('fov1', 66), f('o1', 2.6)),
     punkt('vegar2', 'pb-69', 4, f('u2', 48.6), f('d2', 25), f('v2', 25), f('fov2', 66), f('o2', 2.6)),
     punkt('vegar3', 'pb-68', 0, f('u3', 9.0), f('d3', 11), f('v3', 0), f('fov3', 91), f('o3', 1.6))]
json.dump(P, open('standpunkter.json', 'w'), indent=1); print(json.dumps(P))
