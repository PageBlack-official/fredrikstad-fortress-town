# dorer8.py <id:retn:L | id:k<N>:L ...> [--kanter id] (PAG-1981: kantindeks k<N> = kant N i omrisset, og gjerder/murer/teglmurer som hindre med høyde)
# dorer7.py (PAG-1980: vollen som hinder, DTM langs siktlinja): for den uleste gatefasaden (kalkylens retning og lengde) alle panoramaer (alle år, sv_lager*+sv_tid, uten sv_borte) innen 60 m, ≤ 80°, fri eller sperret (med id som sperrer)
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
from shapely.ops import unary_union as _uu
def husP(id_):
    "hele huset: hovedkroppen og delene (<id>~<n>, PAG-1981), slått sammen"
    D_=[Polygon(x['p']).buffer(0.02,join_style=2) for k,x in B.items() if (k==id_ or k.startswith(id_+'~')) and x.get('p') and len(x['p'])>2]
    U=_uu(D_).buffer(-0.02,join_style=2)
    if U.geom_type!='Polygon': U=max(U.geoms,key=lambda g:g.area)
    return Polygon([(round(q[0],2),round(q[1],2)) for q in U.simplify(0.05).exterior.coords])
alle_omr=[(x['id'],Polygon(x['p']).buffer(0)) for x in A['bygg'] if x.get('p') and len(x['p'])>2 and not x.get('skjul')]
RET={'N':0,'NØ':45,'Ø':90,'SØ':135,'S':180,'SV':225,'V':270,'NV':315}
# PAG-1981 kodehull 6: gjerder, murer og teglmurer i kartets data (data/gjerder.json uten skjul, data/teglmurer.json) er hindre med
# høyde: linja er sperret der den krysser et stykke og står lavere enn DTM + h (+ TOL). Uten h: 1,2 m (gjerde/stakitt), 1,0 m (mur).
# Vegetasjon (trær, frukthage) står fortsatt ikke i dataene og er ikke hinder.
_GJ=[]
for g in json.load(open(R+'/data/gjerder.json')):
    if g.get('skjul') or len(g.get('p') or [])<2: continue
    h=float(g.get('h') or (1.0 if g.get('typ')=='mur' else 1.2)); _GJ.append((g['id'],LineString(g['p']),h,g.get('art') or g.get('typ')))
for g in json.load(open(R+'/data/teglmurer.json')):
    _GJ.append((g['id'],LineString(g['p']),float(g.get('h') or 3.0),'teglmur'))
def gjerde_sperr(pos,mal):
    "gjerdene som sperrer linja (id, art, hvor mye toppen står over linja)"
    L=float(np.linalg.norm(mal-pos)); S=LineString([pos,mal]); ut=[]
    if L<1: return ut
    z0=float(dtm(pos)[0])+OYE; z1=float(dtm(mal)[0])+MAAL_Z
    for j,G,h,art in _GJ:
        if not S.intersects(G): continue
        X=S.intersection(G); pts=[X] if X.geom_type=='Point' else list(getattr(X,'geoms',[]))
        for q in pts:
            if q.geom_type!='Point': continue
            s=float(np.linalg.norm(np.array([q.x,q.y])-pos))/L
            over=float(dtm(np.array([q.x,q.y]))[0])+h-(z0+s*(z1-z0))
            if over>TOL: ut.append((j,art,round(over,2))); break
    return ut
KANTER=[a for a in sys.argv[1:] if a.startswith('--kanter')]
if KANTER:
    for id_ in sys.argv[sys.argv.index('--kanter')+1:]:
        P=husP(id_); pts=list(P.exterior.coords)[:-1]
        for i in range(len(pts)):
            a=np.array(pts[i]); e=np.array(pts[(i+1)%len(pts)]); L=float(np.linalg.norm(e-a))
            if L<1e-6: continue
            t=(e-a)/L; n=np.array([t[1],-t[0]]); m=(a+e)/2
            if P.contains(Point(m+0.2*n)): n=-n
            print(f"{id_} k{i}: {(math.degrees(math.atan2(n[0],n[1]))+360)%360:.0f}° L={L:.1f} fra {a.round(2).tolist()} til {e.round(2).tolist()}")
    sys.exit()
ut={}
for arg in sys.argv[1:]:
    id_,rt,Lk=arg.split(':'); Lk=float(Lk)
    b=B[id_]; P=husP(id_)
    andre=[(j,q) for j,q in alle_omr if j!=id_ and not j.startswith(id_+'~') and q.distance(P)<70]
    # PAG-1976: husets eget omriss (minus 0,3 m) er også et hinder, så en linje gjennom huset selv ikke telles som fri
    _selv=P.buffer(-0.3)
    if not _selv.is_empty: andre.append(("selv:"+id_,_selv))
    pts=list(P.exterior.coords)[:-1]; best=None
    kn=int(rt[1:]) if rt.startswith('k') and rt[1:].isdigit() else None   # PAG-1981 kodehull 5: kant valgt med indeks (k<N>, se --kanter)
    for i in range(len(pts)):
        if kn is not None and i!=kn: continue
        a=np.array(pts[i]); e=np.array(pts[(i+1)%len(pts)]); L=float(np.linalg.norm(e-a))
        if L<1 and kn is None: continue
        t=(e-a)/L; n=np.array([t[1],-t[0]]); m=(a+e)/2
        if P.contains(Point(m+0.2*n)): n=-n
        az=(math.degrees(math.atan2(n[0],n[1]))+360)%360
        d=0.0 if kn is not None else abs((az-(RET[rt] if rt in RET else float(rt))+180)%360-180)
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
        gs=[gjerde_sperr(pos,a+tt*(e-a)+0.3*n) for tt in (.1,.3,.5,.7,.9)]
        fri_n_uten_gjerde=sum(1 for f,vv in zip(fri_hus,vl) if f and vv<=TOL)
        fri_n=sum(1 for f,vv,g_ in zip(fri_hus,vl,gs) if f and vv<=TOL and not g_)
        if max(vl)>TOL: sp=sp+['voll']
        gj_ids=sorted({x_[0] for g_ in gs for x_ in g_})
        if gj_ids: sp=sp+['gjerde:'+','.join(gj_ids)]
        rows.append(dict(pano=k,aar=v.get('aar') or 0,mnd=v.get('mnd') or 0,dist=round(dist,1),dn=round(dn,1),ang=round(ang),sperret=sp,fri_n=fri_n,fri_n_uten_gjerde=fri_n_uten_gjerde,fri_n_uten_voll=sum(fri_hus),gjerder=[list(x_) for g_ in gs for x_ in g_][:6],voll_maks=round(max(vl),2),lat=v['lat'],lon=v['lon']))
    rows.sort(key=lambda r:(-r['fri_n'],-r['aar'],r['ang']))
    aar=collections.Counter(r['aar'] for r in rows)
    print(f"== {id_} {rt} {Lk}: kant k{i} {az:.0f}° L={L:.1f}; panoramaer ≤60 m ≤80°: {len(rows)}, per år {dict(sorted(aar.items()))}; med minst ett fritt punkt: {sum(1 for r in rows if r['fri_n'])} (uten gjerde-hinder: {sum(1 for r in rows if r['fri_n_uten_gjerde'])}, uten voll-hinder: {sum(1 for r in rows if r['fri_n_uten_voll'])})")
    for r in rows[:6]: print('   ',r['aar'],r['mnd'],r['dist'],r['ang'],'fri',r['fri_n'],'voll',r['voll_maks'],'sperret',r['sperret'][:3],r['pano'][:12])
    ut[f"{id_}|{rt}|{Lk}"]=dict(id=id_,kant=i,a=list(a),e=list(e),L=L,az=az,rt=rt,rader=rows)
json.dump(ut,open(__import__('os').environ.get('UT','dorer8.json'),'w'),indent=0)
