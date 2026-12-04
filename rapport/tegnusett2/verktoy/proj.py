# proj.py <id> <retn> <punkter> [ut] : affin kameramodell (3D->2D, minste kvadrat) fra husets hjørner i skråfoto 2024,
# legger arkets fasadeelementer (u,z,b,h) inn i bildet. punkter: "navn=x,y;..." der navn er
#   t<i> = omrisspunkt i ved takfoten, g<i> = ved bakken, m<i> = mønepunkt over gavlmidten for fasade nr i (gavl)
#   f<fasadenr>:<u>:<z> = vilkårlig punkt på en fasade.
import sys, json, numpy as np
sys.path.insert(0,'/Users/vegarbakken/sot-maskin/tegnusett2-bygg'); import datalag as d
from PIL import Image, ImageDraw, ImageFont
id_,r,pkt=sys.argv[1],sys.argv[2],sys.argv[3]; ut=sys.argv[4] if len(sys.argv)>4 else f'/tmp/t2-proj-{id_}-{r}.jpg'
A=json.load(open(f'/Users/vegarbakken/sot-maskin/vinduer-2411/kilder/husark/{id_}.json'))
B={b['id']:b for b in d.alle()['bygg']}[id_]; P=B['p'][:-1] if B['p'][0]==B['p'][-1] else B['p']
TF=A['hus']['takfot']; MO=A['hus']['mone']; F=A['fasader']
def fpt(i,u,z):
    f=F[i]; v=np.array(f['venstre']); h=np.array(f['hoyre']); L=np.linalg.norm(h-v); p=v+(h-v)*u/L; return [p[0],p[1],z]
def p3(n):
    if n[0]=='t': x,y=P[int(n[1:])]; return [x,y,TF]
    if n[0]=='g': x,y=P[int(n[1:])]; return [x,y,0]
    if n[0]=='m':
        f=F[int(n[1:])]; v=np.array(f['venstre']); h=np.array(f['hoyre']); c=(v+h)/2; return [c[0],c[1],MO]
    if n[0]=='f': _,i,u,z=n.split(':'); return fpt(int(i),float(u),float(z))
X=[];Y=[]
for s in pkt.split(';'):
    n,xy=s.split('='); X.append(p3(n)+[1]); Y.append([float(v) for v in xy.split(',')])
X=np.array(X);Y=np.array(Y); M,res,_,_=np.linalg.lstsq(X,Y,rcond=None)
pr=lambda q: (np.array(list(q)+[1])@M)
rest=np.linalg.norm(X@M-Y,axis=1)
# px per meter langs hver fasade (u) og i høyden
im=Image.open(f'/Users/vegarbakken/sot-maskin/tegnusett2-verktoy/skraa/{id_}-2024-{r}.png').convert('RGB'); dr=ImageDraw.Draw(im)
print('restavvik px:',np.round(rest,1))
for i,f in enumerate(F):
    L=np.linalg.norm(np.array(f['hoyre'])-np.array(f['venstre']))
    pu=np.linalg.norm(pr(fpt(i,1,0))-pr(fpt(i,0,0))); pz=np.linalg.norm(pr(fpt(i,0,1))-pr(fpt(i,0,0)))
    print(i,f['navn'],f'L {L:.2f}  px/m u {pu:.1f} z {pz:.1f}  restavvik i m ca {rest.mean()/max(pu,1):.2f}')
    # veggkontur
    for a,b in [((0,0),(L,0)),((0,TF),(L,TF)),((0,0),(0,TF)),((L,0),(L,TF))]:
        dr.line([tuple(pr(fpt(i,*a))),tuple(pr(fpt(i,*b)))],fill=(255,255,0),width=1)
    for e in f.get('elementer',[]):
        u,z,b,h=e['u'],e['z'],e['b'],e['h']; c=[pr(fpt(i,u-b/2,z)),pr(fpt(i,u+b/2,z)),pr(fpt(i,u+b/2,z+h)),pr(fpt(i,u-b/2,z+h))]
        dr.polygon([tuple(q) for q in c],outline=(0,255,255)); 
for x,y in Y: dr.ellipse([x-3,y-3,x+3,y+3],outline=(255,0,0))
im.save(ut,quality=92); print(ut)
