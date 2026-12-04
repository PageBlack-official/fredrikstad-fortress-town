# omfot.py <id> <del> <venstre x,y> <hoyre x,y>: punktene (arkets z over bakken foran fasaden) og kamerahøyden regnet om til kartets fot
# (hus_fot fra gatekamera-json), som src/07 tegner dem (fasOff: bakken foran fasaden − foten).
import sys, json
sys.path[:0]=['/Users/vegarbakken/sot-maskin/vinduer-2411','/Users/vegarbakken/sot-maskin/vinduer-2411/verktoy','/Users/vegarbakken/sot-maskin/geometri9-verktoy']
import numpy as np
from dtmlag import dtm
from kamfit import kart_modell
id_,d=sys.argv[1:3]; V=np.array(list(map(float,sys.argv[3].split(',')))); H=np.array(list(map(float,sys.argv[4].split(','))))
K='/Users/vegarbakken/sot-maskin/vinduer-2411/rapport/geometri9/kam'; M='/Users/vegarbakken/sot-maskin/vinduer-2411/rapport/geometri7-sv/modell'
fot=json.load(open(f'{M}/{id_}-{d}.json'))['kamera']['hus_fot']
L=np.linalg.norm(H-V); e=(H-V)/L; n=np.array([e[1],-e[0]])
g=np.median([float(dtm(V+e*L*t+n*0.3)[0]) for t in np.linspace(0,1,21)]); o=g-fot
J=json.load(open(f'{K}/{id_}-{d}-punkter.json')); st=J['start']
for p in J['punkter']:
    if 'Z_ark' not in p: p['Z_ark']=p['Z']
    p['Z']=round(p['Z_ark']+o,3)
J['fot']=dict(hus_fot=fot,bakke_foran=round(g,3),o=round(o,3),kilde='gatekamera-json hus_fot; DTM 1 m 0,3 m ut fra fasaden (median); Z = arkets z + o')
json.dump(J,open(f'{K}/{id_}-{d}-punkter.json','w'),ensure_ascii=False,indent=1)
x,y=kart_modell(st['lon'],st['lat']); zc=float(dtm([x,y])[0])+2.5-fot
print(id_,d,'fot',round(fot,2),'bakke foran',round(g,2),'o',round(o,2),'z_fot',round(zc,3))
