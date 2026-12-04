# pipe_ray.py: stråler fra kamfit-kameraet (sb) gjennom pikslene, første treff i DOM (modellhøyde) -> xy og høyde over husets fot
import sys, json, math, numpy as np
sys.path.insert(0,'/Users/vegarbakken/sot-maskin/geometri9-verktoy')
from hoyde import dom, dtm, gt, gt2, samp
K=json.load(open('/Users/vegarbakken/sot-maskin/vinduer-2411/rapport/geometri9/kam/bnr-13415897-sb.json'))
FOT=-0.98425   # husets fot i kartet (gatekamera: hus_fot)
x0,y0,z0=K['x'],K['y'],FOT+K['z_fot']; h=math.radians(K['heading']); p=math.radians(K['pitch']-90); f=360/math.tan(math.radians(K['fov']/2))
def ray(px,py):
    s=(px-640)/f; u=-(py-360)/f   # kamera: fram, høyre, opp
    fx,fy=math.sin(h),math.cos(h); rx,ry=math.cos(h),-math.sin(h)
    # fram-vektor med pitch, opp-vektor
    F=np.array([fx*math.cos(p),fy*math.cos(p),math.sin(p)]); U=np.array([-fx*math.sin(p),-fy*math.sin(p),math.cos(p)]); R=np.array([rx,ry,0])
    d=F+s*R+u*U; return d/np.linalg.norm(d)
for nm,(px,py) in json.loads(sys.argv[1]).items():
    d=ray(px,py); hit=None
    for t in np.arange(5,60,0.05):
        X,Y,Z=x0+d[0]*t,y0+d[1]*t,z0+d[2]*t
        D=float(samp(dom,gt2,X,Y)[0])
        if Z<=D: hit=(t,X,Y,Z,D); break
    print(nm, 'treff' if hit else 'ingen', [round(v,2) for v in hit] if hit else '', 'z over fot', round(hit[3]-FOT,2) if hit else '')
