# DOM-DTM tvers over Torvgata 62 fra SØ-langsida (C->B) mot NV, per u
import sys, numpy as np
sys.path.insert(0,'/Users/vegarbakken/sot-maskin/godkj11-verktoy')
from hoyde import samp, dom, dtm, gt, gt2
C=np.array([83.13,23.27]); B=np.array([96.87,43.42]); e=(B-C)/np.linalg.norm(B-C); n=np.array([-e[1],e[0]])
if (n@(np.array([73.27,26.88])-C))<0: n=-n
print('e',e,'n (mot NV)',n)
for u in [2,5,8,11,14,17,20,22]:
    row=[]
    for v in np.arange(-1,13.01,0.5):
        p=C+e*u+n*v
        row.append(float(samp(dom,gt2,p[0],p[1])[0]-samp(dtm,gt,p[0],p[1])[0]))
    print(f'u{u:4.1f}',' '.join(f'{x:4.1f}' for x in row))
print('v:  ',' '.join(f'{x:4.1f}' for x in np.arange(-1,13.01,0.5)))
