# S-gavlen Toldbodgt. 36 A i skråfoto 2024 N: affin (u, z) -> (px, py) fra tre punkter, vinduene tilbake. To varianter av toppunktet.
import numpy as np
L=10.1; tf=7.9; mo=12.1
V=[(281.5,465),(323,427),(356,492)]
def los(pts):
    A=[];b=[]
    for (u,z),(x,y) in pts: A+= [[u,z,1,0,0,0],[0,0,0,u,z,1]]; b+=[x,y]
    k=np.linalg.lstsq(np.array(A,float),np.array(b,float),rcond=None)[0]; M=np.array([[k[0],k[1]],[k[3],k[4]]]); t=np.array([k[2],k[5]])
    return [np.linalg.solve(M,np.array(v)-t) for v in V]
base=[((0,tf),(120,462)),((L,tf),(497,590))]
for navn,top in [('topp lest (330,383)',(330,383)),('topp fra loddlinja (298,383)',(298,383)),('topp lest, hjørne V +10 px',(330,383))]:
    pts=base+[((L/2,mo),top)]
    if 'hjørne' in navn: pts=[((0,tf),(130,462))]+base[1:]+[((L/2,mo),top)]
    print(navn,[ (round(float(u),2),round(float(z),2)) for u,z in los(pts)])
