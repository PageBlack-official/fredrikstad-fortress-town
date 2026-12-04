# kutt.py: SEFRAK-kroppen 9,6 m fra SØ-langsida (C->B), resten av omrisset = tilbygget mot gården
import numpy as np, json
from shapely.geometry import Polygon, LineString
from shapely.ops import split
p=[[87.78,48.23],[96.87,43.42],[83.13,23.27],[73.27,26.88],[73.34,29.46],[79.43,35.93],[78.22,36.58],[79.53,39.24],[80.86,38.59]]
P=Polygon(p)
C=np.array([83.13,23.27]); B=np.array([96.87,43.42]); e=(B-C)/np.linalg.norm(B-C); n=np.array([-e[1],e[0]])
W=9.6
a=C+n*W-e*10; b=C+n*W+e*40
H=Polygon([C-e*10-n*1, B+e*10-n*1, B+e*10+n*W, C-e*10+n*W]).intersection(P)
D=P.difference(H)
r=lambda g:[[round(x,2),round(y,2)] for x,y in list(g.exterior.coords)[:-1]]
print('hovedkropp', r(H), round(H.area,2))
print('del', D.geom_type, round(D.area,2))
if D.geom_type=='Polygon': print(r(D))
else:
    for g in D.geoms: print(round(g.area,2), r(g))
# lengder langs e for hovedkroppen
L=[ (np.array(q)-C)@e for q in r(H)]; V=[(np.array(q)-C)@n for q in r(H)]
print('u', [round(x,2) for x in L], 'v', [round(x,2) for x in V])
json.dump({'hoved':r(H),'del':r(D) if D.geom_type=='Polygon' else [r(g) for g in D.geoms]},open('kutt.json','w'))
