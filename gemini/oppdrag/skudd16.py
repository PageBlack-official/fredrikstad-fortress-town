import json, os, sys, math
H = os.path.expanduser('~/sot-maskin/gemini-test')
G = os.path.expanduser('~/sot-maskin/gemini-ligner')
sys.path.insert(0, G); os.chdir(G)
import datalag
a, b = (-27.96, 52.3), (-7.65, 44.34)
L = math.hypot(b[0] - a[0], b[1] - a[1]); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-e[1], e[0])
lon0, lat0 = 10.95252437079319, 59.20330378706319          # kameraet til v0 (kjent utside)
x0, y0 = datalag.til_modell(lon0, lat0)
if (x0 - a[0]) * n[0] + (y0 - a[1]) * n[1] < 0:
    n = (-n[0], -n[1])
def til_ll(x, y):
    lon, lat = lon0, lat0
    for _ in range(6):
        fx, fy = datalag.til_modell(lon, lat)
        h = 1e-6
        ax, ay = datalag.til_modell(lon + h, lat); bx, by = datalag.til_modell(lon, lat + h)
        j11, j21, j12, j22 = (ax - fx) / h, (ay - fy) / h, (bx - fx) / h, (by - fy) / h
        det = j11 * j22 - j12 * j21
        dx, dy = x - fx, y - fy
        lon += (dx * j22 - dy * j12) / det; lat += (dy * j11 - dx * j21) / det
    return lat, lon
def pkt(u, d):
    return a[0] + e[0] * u + n[0] * d, a[1] + e[1] * u + n[1] * d
skudd = []
for navn, u_kam, u_maal in (('v0c', 16.8, 17.3),):
    la, lo = til_ll(*pkt(u_kam, 4.8)); mla, mlo = til_ll(*pkt(u_maal, 0.0))
    skudd.append(dict(id='bnr-193867588', del_=navn, vegg=0, vender='N', mot='gate', lengde=round(L, 1), a=list(a), b=list(b),
                      lat=la, lon=lo, mlat=mla, mlon=mlo, heading=0.0, fov=96, oye=2.5,
                      grunn='Vegar 01.12: gatefronten mot Torvgaten er feil; venstre del av veggen var aldri fotografert (v0 dekker dør til port)'))
json.dump(skudd, open(os.path.join(H, 'oppdrag', '16-skudd-c.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(skudd)[:500])
