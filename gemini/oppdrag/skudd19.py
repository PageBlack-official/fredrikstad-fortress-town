import json, os, sys
H = os.path.expanduser('~/sot-maskin/gemini-test')
G = os.path.expanduser('~/sot-maskin/gemini-ligner')
sys.path.insert(0, G); os.chdir(G)
import datalag
lon0, lat0 = 10.95252437079319, 59.20330378706319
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
# navn, kamera (modell), mål (modell): gjerdet mellom 59B og 59A sett fra gata
skudd = []
for navn, kam, maal in (('g1', (-15.5, 52.6), (-15.5, 56.85)),):
    la, lo = til_ll(*kam); mla, mlo = til_ll(*maal)
    skudd.append(dict(id='bnr-193991718', del_=navn, vegg=4, lat=la, lon=lo, mlat=mla, mlon=mlo, heading=0.0, fov=75, oye=2.5,
                      grunn='Vegar 01.12: høyt gjerde med liten dør mellom 59B og 59A; kontrollbilde'))
json.dump(skudd, open(os.path.join(H, 'oppdrag', '19-skudd.json'), 'w'), ensure_ascii=False, indent=1)
print('ok')
