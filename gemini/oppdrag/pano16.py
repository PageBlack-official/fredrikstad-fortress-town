import json, os, sys, math, glob
G = os.path.expanduser('~/sot-maskin/gemini-ligner')
sys.path.insert(0, G); os.chdir(G)
import datalag
a, b = (-27.96, 52.3), (-7.65, 44.34)
L = math.hypot(b[0] - a[0], b[1] - a[1]); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-e[1], e[0])
def uv(lon, lat):
    x, y = datalag.til_modell(lon, lat)
    return (x - a[0]) * e[0] + (y - a[1]) * e[1], (x - a[0]) * n[0] + (y - a[1]) * n[1], x, y
u0, d0, _, _ = uv(10.95252437079319, 59.20330378706319)
print('v0-kamera: u=%.1f d=%.1f (fortegnet på d er utsiden)' % (u0, d0))
sett = {}
def gaa(o, fil):
    if isinstance(o, dict):
        if 'lat' in o and 'lon' in o and isinstance(o['lat'], (int, float)):
            pid = o.get('pano') or o.get('id') or o.get('panoid')
            if pid:
                sett[pid] = (o, fil)
        for k, v in o.items():
            if isinstance(v, dict) and 'lat' in v and 'lon' in v:
                sett[k] = (v, fil)
            else:
                gaa(v, fil)
    elif isinstance(o, list):
        for v in o:
            gaa(v, fil)
for f in sorted(glob.glob('kilder/gate/sv_lager*.json')) + sorted(glob.glob('kilder/husark/sv_lager*.json')):
    try:
        gaa(json.load(open(f)), os.path.basename(f))
    except Exception as ex:
        print('FEIL', f, ex)
print('panoramaer i lageret:', len(sett))
ut = []
for pid, (o, fil) in sett.items():
    u, d, x, y = uv(o['lon'], o['lat'])
    if -8 < u < L + 8 and 0 < d * (1 if d0 > 0 else -1) < 16:
        ut.append((round(u, 1), round(abs(d), 1), pid, o.get('dato') or o.get('date') or o.get('aar'), fil, o['lat'], o['lon']))
for r in sorted(ut):
    print(r)
if ut:
    print('nøkler i et panorama:', sorted(sett[ut[0][2]][0].keys()))
