# dorer6.py <id:retn:L ...>: for den uleste gatefasaden (kalkylens retning og lengde) alle panoramaer (alle år, sv_lager*+sv_tid, uten sv_borte) innen 60 m, ≤ 80°, fri eller sperret (med id som sperrer)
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
RET={'N':0,'NØ':45,'Ø':90,'SØ':135,'S':180,'SV':225,'V':270,'NV':315}
ut={}
for arg in sys.argv[1:]:
    id_,rt,Lk=arg.split(':'); Lk=float(Lk)
    b=B[id_]; P=Polygon(b['p']).buffer(0)
    andre=[(j,q) for j,q in alle_omr if j!=id_ and q.distance(P)<70]
    # PAG-1976: husets eget omriss (minus 0,3 m) er også et hinder, så en linje gjennom huset selv ikke telles som fri
    _selv=P.buffer(-0.3)
    if not _selv.is_empty: andre.append(("selv:"+id_,_selv))
    pts=list(P.exterior.coords)[:-1]; best=None
    for i in range(len(pts)):
        a=np.array(pts[i]); e=np.array(pts[(i+1)%len(pts)]); L=float(np.linalg.norm(e-a))
        if L<1: continue
        t=(e-a)/L; n=np.array([t[1],-t[0]]); m=(a+e)/2
        if P.contains(Point(m+0.2*n)): n=-n
        az=(math.degrees(math.atan2(n[0],n[1]))+360)%360
        d=abs((az-RET[rt]+180)%360-180)
        sc=d/45+abs(L-Lk)/max(Lk,1)
        if best is None or sc<best[0]: best=(sc,i,a,e,L,n,m,az)
    _,i,a,e,L,n,m,az=best
    rows=[]
    for k,v in T.items():
        if 'lat' not in v or k in borte: continue
        pos=np.array(datalag.til_modell(v['lon'],v['lat']))
        if P.contains(Point(pos)): continue
        w=pos-m; dn=float(np.dot(w,n)); dist=float(np.linalg.norm(w))
        if dn<=0.3 or dist>60: continue
        ang=math.degrees(math.acos(max(-1,min(1,dn/dist))))
        if ang>80: continue
        sp=[j for j,q in andre if LineString([pos,m+0.3*n]).intersects(q)]
        # fri linje til minst ett av fem punkter langs veggen
        fri_n=sum(1 for tt in (.1,.3,.5,.7,.9) if not any(LineString([pos,a+tt*(e-a)+0.3*n]).intersects(q) for j,q in andre))
        rows.append(dict(pano=k,aar=v.get('aar') or 0,mnd=v.get('mnd') or 0,dist=round(dist,1),dn=round(dn,1),ang=round(ang),sperret=sp,fri_n=fri_n,lat=v['lat'],lon=v['lon']))
    rows.sort(key=lambda r:(-r['fri_n'],-r['aar'],r['ang']))
    aar=collections.Counter(r['aar'] for r in rows)
    print(f"== {id_} {rt} {Lk}: kant k{i} {az:.0f}° L={L:.1f}; panoramaer ≤60 m ≤80°: {len(rows)}, per år {dict(sorted(aar.items()))}; med minst ett fritt punkt: {sum(1 for r in rows if r['fri_n'])}")
    for r in rows[:6]: print('   ',r['aar'],r['mnd'],r['dist'],r['ang'],'fri',r['fri_n'],'sperret',r['sperret'][:3],r['pano'][:12])
    ut[f"{id_}|{rt}|{Lk}"]=dict(id=id_,kant=i,a=list(a),e=list(e),L=L,az=az,rt=rt,rader=rows)
json.dump(ut,open('dorer6.json','w'),indent=0)
