"""fasade_plan.py [id ...]: står fasadene i husarket i veggplanet? (PAG-1981, GEOMETRI 7 kodehull 4: Kasernegt. 51 gavl_nv)
Felt og tegn står 3,5 cm ut fra fasadens linje (venstre -> hoyre), vinduene 5 cm. Ligger linja inne i huset i forhold til
omrisset kartet tegner, er de skjult i veggen. For hver fasade med elementer: nærmeste parallelle kant i omrisset (hovedkroppen
eller en del) og avviket i hver ende, med fortegn (+ = utenfor veggen, - = inne i huset). Skriver ingenting; --json gir lista."""
import json, math, os, sys, glob
ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [ROT]; os.chdir(ROT)
import datalag
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union

def avvik(F, polys):
    (ax, ay), (ex, ey), (nx, ny), L = datalag._fasade_ramme(F)
    best = None
    for pid, p in polys:
        R = p[:]; 
        for k in range(len(R)):
            a, c = R[k], R[(k + 1) % len(R)]; Lk = math.hypot(c[0] - a[0], c[1] - a[1])
            if Lk < 0.5: continue
            kx, ky = (c[0] - a[0]) / Lk, (c[1] - a[1]) / Lk
            vin = math.degrees(math.acos(min(1, abs(kx * ex + ky * ey))))
            if vin > 10: continue
            # avstand langs fasadens normal fra kantens linje til fasadens ender (+ = fasaden står utenfor kanten)
            mx, my = ky, -kx
            if mx * nx + my * ny < 0: mx, my = -mx, -my      # kantens normal, samme side som fasadens utover-normal
            d = lambda q: ((q[0] - a[0]) * mx + (q[1] - a[1]) * my)
            # kanten må overlappe fasaden langs e
            s = sorted([(a[0] - ax) * ex + (a[1] - ay) * ey, (c[0] - ax) * ex + (c[1] - ay) * ey])
            ov = min(s[1], L) - max(s[0], 0)
            if ov < 0.3 * min(L, Lk): continue
            dv, dh = -d(F['venstre']), -d(F['hoyre'])   # minus: avstanden fasadens ende står innenfor kanten
            m = max(abs(dv), abs(dh))
            if best is None or m < best[0]:
                best = (m, pid, k, round(-dv, 3), round(-dh, 3), round(vin, 1))
    return best

def main(ider, js=False):
    D = datalag.alle(); B = {b['id']: b for b in D['bygg']}
    ut = []
    for f in sorted(glob.glob('kilder/husark/*.json')):
        id_ = os.path.basename(f)[:-5]
        if ider and id_ not in ider: continue
        a = json.load(open(f))
        if not a.get('fasader') or id_ not in B: continue
        polys = [(k, B[k]['p']) for k in B if (k == id_ or k.startswith(id_ + '~')) and B[k].get('p')]
        for F in a['fasader']:
            if not F.get('elementer') or not F.get('venstre') or not F.get('hoyre'): continue
            b = avvik(F, polys)
            felt = sum(1 for e in F['elementer'] if datalag.er_fasadefelt(e))
            r = dict(id=id_, godkjent=bool(a['godkjent'].get('ja')), fasade=F['navn'], felt=felt, n=len(F['elementer']))
            # snudd fasade (F5 i PAG-1981, Salamandergården): venstre/hoyre byttet, så utover-normalen peker inn i huset
            (ax, ay), (ex, ey), (nx, ny), L = datalag._fasade_ramme(F)
            U = unary_union([Polygon(p).buffer(0.02) for _, p in polys])
            mx, my = ax + ex * L / 2, ay + ey * L / 2
            r['snudd'] = bool(U.contains(Point(mx + nx * 0.5, my + ny * 0.5)) and not U.contains(Point(mx - nx * 0.5, my - ny * 0.5)))
            if b is None: r.update(kant=None)
            else: r.update(bygg=b[1], kant=b[2], venstre=b[3], hoyre=b[4], vinkel=b[5])
            ut.append(r)
    if js: print(json.dumps(ut, ensure_ascii=False, indent=1)); return
    for r in ut:
        if r.get('kant') is None: print(f"{r['id']} {r['fasade']}: ingen parallell kant i omrisset" + (' SNUDD' if r.get('snudd') else '')); continue
        inne = min(r['venstre'], r['hoyre'])
        flagg = 'SKJULT' if r['felt'] and inne < -0.035 else ('inne' if inne < -0.05 else '')
        if r.get('snudd'): flagg = (flagg + ' SNUDD (venstre/hoyre byttet)').strip()
        if flagg or ider:
            print(f"{r['id']} {'G' if r['godkjent'] else '-'} {r['fasade']}: {r['bygg']} kant {r['kant']}, venstre {r['venstre']:+.2f} hoyre {r['hoyre']:+.2f} m (vinkel {r['vinkel']}°), {r['felt']} felt av {r['n']} {flagg}")

if __name__ == '__main__':
    a = sys.argv[1:]; main([x for x in a if not x.startswith('--')], '--json' in a)
