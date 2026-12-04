# langs.py <id> <vegg> <maks dn> <ut>: alle panoramaer foran veggen innen dn, sikt vinkelrett på veggen (fov 90), fri linje til fotpunktet
import json,sys,math,glob
R='/Users/vegarbakken/sot-maskin/vinduer-2411'; sys.path[:0]=[R,R+'/verktoy']
import numpy as np, datalag
from shapely.geometry import Polygon, LineString, Point
T=json.load(open(R+'/kilder/gate/sv_tid.json'))['panoramaer']
for f in glob.glob(R+'/kilder/gate/sv_lager*.json'):
    for k,v in json.load(open(f))['panoramaer'].items(): T.setdefault(k,v)
borte=set(json.load(open(R+'/kilder/gate/sv_borte.json')).get('panoramaer',{}))
A=datalag.alle(); B={x['id']:x for x in A['bygg']}
id_=sys.argv[1]; i=int(sys.argv[2]); mx=float(sys.argv[3])
P=Polygon(B[id_]['p']).buffer(0); pts=list(P.exterior.coords)[:-1]
a=np.array(pts[i]); e=np.array(pts[(i+1)%len(pts)]); L=np.linalg.norm(e-a); t=(e-a)/L; n=np.array([t[1],-t[0]])
if P.contains(Point((a+e)/2+0.2*n)): n=-n
andre=[Polygon(x['p']).buffer(0) for x in A['bygg'] if x['id']!=id_ and x.get('p') and len(x['p'])>2 and not x.get('skjul')]
out=[]
for k,v in T.items():
    if k in borte or 'lat' not in v: continue
    pos=np.array(datalag.til_modell(v['lon'],v['lat'])); w=pos-a; dn=float(np.dot(w,n)); s=float(np.dot(w,t))
    if not(0.5<dn<mx and -3<s<L+3): continue
    sc=min(L-0.5,max(0.5,s)); m=a+sc*t
    if any(LineString([pos,m+0.3*n]).intersects(q) for q in andre): continue
    hd=(math.degrees(math.atan2(m[0]-pos[0],m[1]-pos[1]))+360)%360
    out.append(dict(id=id_,del_=f"L{i}_{len(out)}",pano=k,lat=v['lat'],lon=v['lon'],heading=round(hd,1),pitch=88.5,fov=90,aar=v.get('aar'),mnd=v.get('mnd'),vegg=i,dn=round(dn,1),s=round(s,1)))
out.sort(key=lambda r:r['s'])
for n_,r in enumerate(out): r['del_']=f"L{i}_{n_:02d}"; print(r['del_'],r['aar'],r['mnd'],'dn',r['dn'],'s',r['s'])
json.dump(out,open(sys.argv[4],'w'),indent=1)
