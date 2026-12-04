# dtm.py: DTM (Kartverket 1 m) langs veggene i Tøihus-fløyene, 1,5 m ut fra veggen; og punkter fra argv (x,y)
import os, sys, json, importlib.util, math
import numpy as np
WT=os.path.expanduser('~/sot-maskin/toihus'); sys.path.insert(0, WT)
spec=importlib.util.spec_from_file_location('hent', os.path.join(WT,'rapport/hoyder/hent.py')); hent=importlib.util.module_from_spec(spec); spec.loader.exec_module(hent)
H=os.path.join(WT,'rapport/hoyder'); dtm,gt=hent.les(os.path.join(H,'kilder/dtm1_25832.tif'))
SH=np.array(json.load(open(os.path.join(H,'tall.json')))['forskyvning']); ex0,ny0,dx,dy=gt
def z(x,y):
    U=hent.til_utm(np.array([[x,y]]))+SH; c=int((U[0,0]-ex0)/dx); r=int((ny0-U[0,1])/dy); return float(np.median(dtm[r-1:r+2,c-1:c+2]))
if __name__=='__main__':
    V=json.load(open('vegger.json'))
    for i,W in V.items():
        for w in W:
            a,c=np.array(w['venstre']),np.array(w['hoyre']); e=(c-a)/w['L']; n=np.array([e[1],-e[0]])
            zs=[z(*(a+e*u+n*1.5)) for u in np.linspace(0.5,w['L']-0.5,7)]
            print(i,w['k'],'vender',w['vender'],'L',w['L'],'DTM 1,5 m ut:',' '.join('%.2f'%q for q in zs))
