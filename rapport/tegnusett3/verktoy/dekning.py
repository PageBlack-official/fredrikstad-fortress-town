import json, math, os, sys
os.chdir(os.path.expanduser('~/sot-maskin/vinduer-2411')); sys.path.insert(0,'.')
import datalag
K = {h['id']: h for h in json.load(open('rapport/hus2/kalkyle.json'))['hus']}
U = json.load(open(os.path.expanduser('~/sot-maskin/r52-verktoy/utvalg.json')))
AZ = {'N':0,'NØ':45,'Ø':90,'SØ':135,'S':180,'SV':225,'V':270,'NV':315}
D = {x['id']: x for x in datalag.alle()['bygg']}
from shapely.geometry import Polygon
def az_ut(f, P):
    (ax,ay),(bx,by)=f['venstre'],f['hoyre']; ex,ey=bx-ax,by-ay
    for nx,ny in ((ey,-ex),(-ey,ex)):
        L=math.hypot(nx,ny); mx,my=(ax+bx)/2+nx/L*0.5,(ay+by)/2+ny/L*0.5
        from shapely.geometry import Point
        if not P.contains(Point(mx,my)): return math.degrees(math.atan2(nx,ny))%360  # x øst, y nord
    return None
res=[]
for u in U:
    a=json.load(open(f"kilder/husark/{u['id']}.json")); P=Polygon(D[u['id']]['p']).buffer(0) if u['id'] in D else None
    fa=[]
    for f in a.get('fasader') or []:
        if 'venstre' in f and P is not None:
            z=az_ut(f,P); fa.append((z,math.dist(f['venstre'],f['hoyre'])))
    gate=[(f['vender'],f['lengde']) for f in K[u['id']]['fasader']]
    mangler=[]
    for v,L in gate:
        dek=sum(l for z,l in fa if z is not None and abs((z-AZ[v]+180)%360-180)<=35)
        if dek < 0.6*L: mangler.append(f"{v} {L}")
    res.append((u['id'],len(gate),mangler,u['deler'],u['omriss']))
alle=[r for r in res if not r[2]]
print('alle gatefasader dekket av arkfasader:', len(alle))
for r in alle: print(r)
print('mangler:', sum(1 for r in res if r[2]))
json.dump(res, open(os.path.expanduser('~/sot-maskin/r52-verktoy/dekning.json'),'w'), ensure_ascii=False)
