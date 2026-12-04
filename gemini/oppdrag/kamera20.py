"""Tre faste kontrollblikk ved Provianthuset (Vegar 01.12 12:22): striper under kanonene, boksen ved gavlen, Sprøytehuset.
Bruk: python oppdrag/kamera20.py <navn-suffiks>   -> ~/Claude/prov-<suffiks>.jpg (tre bilder side om side) fra ut/lest/index.html"""
import json, os, sys, math, subprocess
H = os.path.expanduser('~/sot-maskin/gemini-test')
G = os.path.expanduser('~/sot-maskin/gemini-ligner')
sys.path.insert(0, G); os.chdir(G)
import datalag
from PIL import Image
lon0, lat0 = 10.95252437079319, 59.20330378706319
def til_ll(x, y):
    lon, lat = lon0, lat0
    for _ in range(8):
        fx, fy = datalag.til_modell(lon, lat)
        h = 1e-6
        ax, ay = datalag.til_modell(lon + h, lat); bx, by = datalag.til_modell(lon, lat + h)
        j11, j21, j12, j22 = (ax - fx) / h, (ay - fy) / h, (bx - fx) / h, (by - fy) / h
        det = j11 * j22 - j12 * j21
        dx, dy = x - fx, y - fy
        lon += (dx * j22 - dy * j12) / det; lat += (dy * j11 - dx * j21) / det
    return lat, lon
def retning(la1, lo1, la2, lo2):
    r = math.pi / 180
    y = math.sin((lo2 - lo1) * r) * math.cos(la2 * r)
    x = math.cos(la1 * r) * math.sin(la2 * r) - math.sin(la1 * r) * math.cos(la2 * r) * math.cos((lo2 - lo1) * r)
    return (math.degrees(math.atan2(y, x)) + 360) % 360
BLIKK = [('striper', (-241.2, -107.4), (-214.2, -134.4), 20, 62), ('boks', (-178.0, -166.0), (-195.1, -142.4), 14, 62), ('sproyte', (-128.0, -118.0), (-166.0, -93.0), 18, 68)]
BLIKK += [(n, k, m, o, p) for n, k, m, o, p in [x.split(':') for x in []]]
pkt = []
for navn, kam, maal, oye, pitch in BLIKK:
    la, lo = til_ll(*kam); mla, mlo = til_ll(*maal)
    pkt.append(dict(navn='prov-' + navn, lat=la, lon=lo, heading=round(retning(la, lo, mla, mlo), 1), pitch=pitch, fov=60, oye=oye))
ut = os.path.join(H, 'kontroll-prov'); os.makedirs(ut, exist_ok=True)
pf = os.path.join(ut, 'standpunkter.json'); json.dump(pkt, open(pf, 'w'))
env = dict(os.environ, PW_GPU='1', PW_MODUL=os.path.join(os.path.dirname(H), 'repo', 'node_modules', 'playwright', 'index.js'), BREDDE='900', HOYDE='900', PATH='/usr/local/bin:' + os.environ.get('PATH', ''))
html = os.path.join(G, 'ut', 'lest', 'index.html')
r = subprocess.run(['node', os.path.join(G, 'verktoy', os.environ.get('GATEKAMERA', 'gatekamera.mjs')), html, pf, ut], cwd=G, env=env, capture_output=True, text=True)
print('gatekamera exit', r.returncode, (r.stdout + r.stderr)[-300:].replace('\n', ' / '))
bilder = [Image.open(os.path.join(ut, p['navn'] + '.png')).convert('RGB') for p in pkt if os.path.exists(os.path.join(ut, p['navn'] + '.png'))]
if bilder:
    w = sum(b.width for b in bilder) + 10 * (len(bilder) - 1)
    c = Image.new('RGB', (w, bilder[0].height), 'white'); x = 0
    for b in bilder:
        c.paste(b, (x, 0)); x += b.width + 10
    suff = sys.argv[1] if len(sys.argv) > 1 else 'naa'
    c.save(os.path.expanduser('~/Claude/prov-%s.jpg' % suff), quality=85); print('ARK', c.size)
