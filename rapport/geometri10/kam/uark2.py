# u for arkfrontene på Voldgt. 11 SØ fra u0: 1D-projektiv tilpasning (u_fra_px) på 2. etg.-vinduene i arket (u 6,24–19,3, lest i v6b)
import sys, json; sys.path.insert(0,'/Users/vegarbakken/sot-maskin/geometri9-verktoy')
from u_fra_px import fit,u
import numpy as np
foto=[(836,857),(885,903),(914,930),(937,951),(963,975),(980,990),(995.6,1005),(1017,1025)]
ark=[(6.24,1.3),(9.11,1.3),(11.2,1.3),(13.03,1.29),(15.53,1.23),(17.42,1.3),(19.3,1.3)]
par=[]
for (a,b),(uu,bb) in zip(foto,ark): par+=[(a,uu-bb/2),(b,uu+bb/2)]
k=fit(par); print('rest', [round(u(k,x)-uu,2) for x,uu in par])
print('vindu 1031-1044 ->', round(u(k,1031),2), round(u(k,1044),2), ' (arket 22,32 b 1,3: 21,67-22,97)')
print('husets ende-kolonne 1047 ->', round(u(k,1047),2))
kanter=[(759.3,787.3),(787.3,815),(830,851.7),(877.7,895.7),(921,935),(935,948.3),(960,970),(970,980.7),(991.7,1000),(1012.5,1020.8),(1025.8,1031.7),(1031.7,1039.2)]
ut=[]
for a,b in kanter:
    u0,u1=u(k,a),u(k,b); ut.append(dict(px=[a,b],u0=round(u0,2),u1=round(u1,2),u=round((u0+u1)/2,2),b=round(u1-u0,2)))
    print(f'{a:7.1f}-{b:7.1f}  u {u0:6.2f}-{u1:6.2f} midt {(u0+u1)/2:6.2f} b {u1-u0:5.2f}')
json.dump(dict(k=list(map(float,k)),fronter=ut),open('uark2.json','w'),indent=1)
