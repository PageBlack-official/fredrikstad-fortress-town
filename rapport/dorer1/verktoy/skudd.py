# skudd.py <id> [maks per vegg]: skudd fra dorer.json, nyeste først, vinkel ≤ 50, sikt mot nærmeste punkt på veggen (klemt 15 % inn)
import json,sys,math
R='/Users/vegarbakken/sot-maskin/vinduer-2411'; sys.path[:0]=[R,R+'/verktoy']
import numpy as np, datalag
from shapely.geometry import Polygon
D=json.load(open('dorer.json')); A=datalag.alle(); B={x['id']:x for x in A['bygg']}
T=json.load(open(R+'/kilder/gate/sv_tid.json'))['panoramaer']
import glob
for f in glob.glob(R+'/kilder/gate/sv_lager*.json'):
    for k,v in json.load(open(f))['panoramaer'].items(): T.setdefault(k,v)
out=[]
for id_ in sys.argv[1].split(','):
    mx=int(sys.argv[2]) if len(sys.argv)>2 else 3
    P=Polygon(B[id_]['p']).buffer(0); pts=list(P.exterior.coords)[:-1]
    for vk,rows in D[id_].items():
        i=int(vk); a=np.array(pts[i]); e=np.array(pts[(i+1)%len(pts)])
        rows=sorted([r for r in rows if r[3]<=55],key=lambda r:(-r[0],r[3]))
        seen=set(); n=0
        for aar,mnd,dn,ang,pano in rows:
            if (aar,round(dn/4)) in seen: continue
            seen.add((aar,round(dn/4)))
            v=T[pano]; pos=np.array(datalag.til_modell(v['lon'],v['lat']))
            t=np.dot(pos-a,e-a)/np.dot(e-a,e-a); t=min(.85,max(.15,t)) if dn<8 else .5
            m=a+t*(e-a); hd=(math.degrees(math.atan2(m[0]-pos[0],m[1]-pos[1]))+360)%360
            fov=90 if dn<8 else 60
            out.append(dict(id=id_,del_=f"d{i}{chr(97+n)}",pano=pano,lat=v['lat'],lon=v['lon'],heading=round(hd,1),pitch=88.5,fov=fov,aar=aar,mnd=mnd,vegg=i,dn=dn,ang=ang))
            n+=1
            if n>=mx: break
json.dump(out,open(sys.argv[3] if len(sys.argv)>3 else 'skudd.json','w'),indent=1)
for s in out: print(s['id'],s['del_'],s['aar'],s['mnd'],s['dn'],s['ang'],s['heading'])
