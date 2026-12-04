# dorer7.py <id:retn:L ...> (PAG-1980: vollen som hinder, DTM langs siktlinja): for den uleste gatefasaden (kalkylens retning og lengde) alle panoramaer (alle år, sv_lager*+sv_tid, uten sv_borte) innen 60 m, ≤ 80°, fri eller sperret (med id som sperrer)
import json, math, sys, glob, collections
R='/Users/vegarbakken/sot-maskin/vinduer-2411'; sys.path[:0]=[R,R+'/verktoy']
import numpy as np, datalag
from shapely.geometry import Polygon, LineString, Point
# PAG-1980 kodehull 1: terrenget (DTM 1 m, Kartverket NHM) som hinder. Øyet = DTM under kameraet + OYE (2,5 m, Googles kamera),
# målet = DTM ved veggfoten (0,3 m ut) + MAAL_Z (1,5 m, nedre del av fasaden). Linja er sperret når DTM langs den (prøvd hver 0,5 m,
# 1 m fra hver ende) står mer enn TOL (0,2 m) over linja. Trær og hekker står ikke i DTM og er fortsatt ikke hindre.
import importlib.util, os as _os
_H=R+'/rapport/hoyder'; _sp=importlib.util.spec_from_file_location('hent',_H+'/hent.py'); _hent=importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_hent)
_SH=np.array(json.load(open(_H+'/tall.json'))['forskyvning']); _dtm,_gt=_hent.les(_H+'/kilder/dtm1_25832.tif')
def dtm(xy):
    xy=np.atleast_2d(xy); U=_hent.til_utm(xy)+_SH; g=_gt
    fc=(U[:,0]-g[0])/g[2]-0.5; fr=(g[1]-U[:,1])/g[3]-0.5; c=np.floor(fc).astype(int); r=np.floor(fr).astype(int); tx=fc-c; ty=fr-r; A=_dtm
    return (A[r,c]*(1-tx)+A[r,c+1]*tx)*(1-ty)+(A[r+1,c]*(1-tx)+A[r+1,c+1]*tx)*ty-7.0
OYE=float(_os.environ.get('OYE','2.5')); MAAL_Z=float(_os.environ.get('MAAL_Z','1.5')); TOL=float(_os.environ.get('TOL','0.2'))
def voll(pos,mal):
    "største høyde (m) DTM står over siktlinja fra kameraet til målpunktet; >TOL = sperret av terrenget"
    L=float(np.linalg.norm(mal-pos))
    if L<2.5: return -9.0
    z0=float(dtm(pos)[0])+OYE; z1=float(dtm(mal)[0])+MAAL_Z
    s=np.arange(1.0,L-1.0,0.5)/L
    if not len(s): return -9.0
    P=pos[None,:]+s[:,None]*(mal-pos)[None,:]
    return float(np.max(dtm(P)-(z0+s*(z1-z0))))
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
        d=abs((az-(RET[rt] if rt in RET else float(rt))+180)%360-180)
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
        fri_hus=[not any(LineString([pos,a+tt*(e-a)+0.3*n]).intersects(q) for j,q in andre) for tt in (.1,.3,.5,.7,.9)]
        vl=[voll(pos,a+tt*(e-a)+0.3*n) for tt in (.1,.3,.5,.7,.9)]
        fri_n=sum(1 for f,vv in zip(fri_hus,vl) if f and vv<=TOL)
        if max(vl)>TOL: sp=sp+['voll']
        rows.append(dict(pano=k,aar=v.get('aar') or 0,mnd=v.get('mnd') or 0,dist=round(dist,1),dn=round(dn,1),ang=round(ang),sperret=sp,fri_n=fri_n,fri_n_uten_voll=sum(fri_hus),voll_maks=round(max(vl),2),lat=v['lat'],lon=v['lon']))
    rows.sort(key=lambda r:(-r['fri_n'],-r['aar'],r['ang']))
    aar=collections.Counter(r['aar'] for r in rows)
    print(f"== {id_} {rt} {Lk}: kant k{i} {az:.0f}° L={L:.1f}; panoramaer ≤60 m ≤80°: {len(rows)}, per år {dict(sorted(aar.items()))}; med minst ett fritt punkt: {sum(1 for r in rows if r['fri_n'])} (uten voll-hinder: {sum(1 for r in rows if r['fri_n_uten_voll'])})")
    for r in rows[:6]: print('   ',r['aar'],r['mnd'],r['dist'],r['ang'],'fri',r['fri_n'],'voll',r['voll_maks'],'sperret',r['sperret'][:3],r['pano'][:12])
    ut[f"{id_}|{rt}|{Lk}"]=dict(id=id_,kant=i,a=list(a),e=list(e),L=L,az=az,rt=rt,rader=rows)
json.dump(ut,open(__import__('os').environ.get('UT','dorer7.json'),'w'),indent=0)
