# dorer.py: per hus og vegg alle panoramaer (sv_lager*+sv_tid, uten sv_borte) innen 40 m med fri siktlinje, gruppert på år
import json, math, sys, glob, collections
R='/Users/vegarbakken/sot-maskin/vinduer-2411'; sys.path[:0]=[R,R+'/verktoy']
import numpy as np, datalag
from shapely.geometry import Polygon, LineString, Point
T=json.load(open(R+'/kilder/gate/sv_tid.json'))['panoramaer']
for f in glob.glob(R+'/kilder/gate/sv_lager*.json'):
    for k,v in json.load(open(f))['panoramaer'].items(): T.setdefault(k,v)
borte=set(json.load(open(R+'/kilder/gate/sv_borte.json')).get('panoramaer',{}))
A=datalag.alle(); B={x['id']:x for x in A['bygg']}
alle_omr=[(x['id'],Polygon(x['p']).buffer(0)) for x in A['bygg'] if x.get('p') and len(x['p'])>2 and not x.get('skjul')]
ut={}
for id_ in sys.argv[1:]:
    b=B[id_]; P=Polygon(b['p']).buffer(0)
    andre=[(j,q) for j,q in alle_omr if j!=id_ and q.distance(P)<60]
    pts=list(P.exterior.coords)[:-1]; V=[]
    for i in range(len(pts)):
        a=np.array(pts[i]); e=np.array(pts[(i+1)%len(pts)]); L=float(np.linalg.norm(e-a))
        if L<2: continue
        t=(e-a)/L; n=np.array([t[1],-t[0]]); m=(a+e)/2
        if P.contains(Point(m+0.2*n)): n=-n
        az=(math.degrees(math.atan2(n[0],n[1]))+360)%360
        V.append((i,a,e,L,n,m,az))
    rad=collections.defaultdict(list); ant=collections.Counter()
    for k,v in T.items():
        if 'lat' not in v: continue
        pos=np.array(datalag.til_modell(v['lon'],v['lat'])); d=P.distance(Point(pos))
        if d>40 or P.contains(Point(pos)): continue
        ant[(v.get('aar'),k in borte)]+=1
        if k in borte: continue
        for i,a,e,L,n,m,az in V:
            w=pos-m; dn=float(np.dot(w,n))
            if dn<=0.3: continue
            ang=math.degrees(math.acos(max(-1,min(1,dn/np.linalg.norm(w)))))
            if ang>75: continue
            if any(LineString([pos,m+0.3*n]).intersects(q) for j,q in andre): continue
            rad[i].append((v.get('aar') or 0,v.get('mnd') or 0,round(dn,1),round(ang),k))
    print('==',id_, 'panoramaer innen 40 m per år (borte):',dict(sorted(((str(a),b),c) for (a,b),c in ant.items())))
    for i,a,e,L,n,m,az in V:
        r=sorted(rad[i],key=lambda x:(-x[0],x[3]))
        aar=sorted({x[0] for x in r})
        best=[x for x in r if x[3]<=50]
        print(f"  k{i} {az:.0f}° L={L:.1f}: fri {len(r)} år {aar}; beste ≤50°: {[(x[0],x[1],x[2],x[3],x[4][:10]) for x in best[:4]]}")
    ut[id_]={str(i):rad[i] for i in rad}
json.dump(ut,open('dorer.json','w'),indent=0)
