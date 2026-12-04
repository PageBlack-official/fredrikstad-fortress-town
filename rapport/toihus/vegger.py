# vegger.py: veggene i hver fløy (venstre/høyre sett utenfra, lengde, retning) og modellens elementer projisert på veggen (u, z-underkant, b, h, typ)
import json, sys, math
R='/Users/vegarbakken/sot-maskin/toihus'; sys.path[:0]=[R]; import datalag
from shapely.geometry import Polygon, Point
A=datalag.alle(); B={x['id']:x for x in A['bygg']}
ut={}
for i in sys.argv[1:]:
    x=B[i]; P=x['p']; poly=Polygon(P); ut[i]=[]
    for k in range(len(P)):
        a,c=P[k],P[(k+1)%len(P)]; L=math.hypot(c[0]-a[0],c[1]-a[1])
        if L<1: continue
        ex,ey=(c[0]-a[0])/L,(c[1]-a[1])/L; nx,ny=ey,-ex
        m=((a[0]+c[0])/2,(a[1]+c[1])/2)
        if poly.contains(Point(m[0]+nx*0.3,m[1]+ny*0.3)):  # normal skal peke ut: snu
            a,c=c,a; ex,ey=-ex,-ey; nx,ny=ey,-ex
        ret=(math.degrees(math.atan2(nx,ny))+360)%360   # kompass: retningen veggen vender
        el=[]
        for v in x.get('vind') or []:
            du=(v[0]-a[0])*ex+(v[1]-a[1])*ey; dn=(v[0]-a[0])*nx+(v[1]-a[1])*ny
            if -0.5<du<L+0.5 and abs(dn)<0.6: el.append([round(du,2),round(v[2]-v[8]/2,2),v[7],v[8],v[9],v[10],v[11]])
        el.sort()
        ut[i].append(dict(k=k,venstre=[round(a[0],2),round(a[1],2)],hoyre=[round(c[0],2),round(c[1],2)],L=round(L,2),vender=round(ret),el=el))
        print(i,k,'L %.1f vender %d'%(L,ret),'venstre',ut[i][-1]['venstre'],'hoyre',ut[i][-1]['hoyre'],'n el',len(el))
        for e in el: print('    ',e)
json.dump(ut,open('vegger.json','w'))
