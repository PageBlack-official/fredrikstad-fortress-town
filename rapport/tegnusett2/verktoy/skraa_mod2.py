# skraa_mod2.py <id> <utmappe> [d] [oye] [pitch]: som skraa_mod.py, men trær innen 15 m fra huset skjules (gatekamera2, SKJUL)
import sys, json, math, os, subprocess
sys.path.insert(0,'/Users/vegarbakken/sot-maskin/tegnusett2-bygg'); import datalag as d
from shapely.geometry import Polygon
def til_ll(x,y):
    mx=x/d._S+d._MX0; my=y/d._S+d._MY0
    return math.degrees(2*math.atan(math.exp(my/d._R))-math.pi/2), math.degrees(mx/d._R)
id_,ut=sys.argv[1],os.path.abspath(sys.argv[2]); D=float(sys.argv[3]); O=float(sys.argv[4]); PI=float(sys.argv[5])
B={b['id']:b for b in d.alle()['bygg']}; c=Polygon(B[id_]['p']).centroid
pk=[]
for r,h in (('N',0),('E',90),('S',180),('W',270)):
    a=math.radians(h); x=c.x-D*math.sin(a); y=c.y-D*math.cos(a); la,lo=til_ll(x,y)
    pk.append(dict(navn=f'{id_}-skraa{r}',lat=la,lon=lo,heading=h,pitch=PI,fov=40,oye=O))
os.makedirs(ut,exist_ok=True); pf=f'{ut}/st-{id_}.json'; json.dump(pk,open(pf,'w'),indent=1)
sk=[[round(c.x+dx,1),round(c.y+dy,1)] for dx in range(-16,17,3) for dy in range(-16,17,3)]
env=dict(os.environ,PW_GPU='1',PW_MODUL='/Users/vegarbakken/sot-maskin/repo/node_modules/playwright/index.js',BREDDE='1000',HOYDE='750',SKJUL=json.dumps(sk))
R='/Users/vegarbakken/sot-maskin/tegnusett2-bygg'
subprocess.run(['node','/Users/vegarbakken/sot-maskin/proviant-verktoy/gatekamera2.mjs',f'{R}/ut/enkel/index.html',pf,ut],env=env,cwd=R,check=True,stdout=subprocess.DEVNULL)
