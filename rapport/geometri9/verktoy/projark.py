# projark.py <id> <kam.json> <fasade> <ut.jpg> [sv-bilde]: arkets elementer i fasaden projisert med kamfit-kameraet inn i fotoet
import sys, json; sys.path.insert(0,'/Users/vegarbakken/sot-maskin/vinduer-2411'); sys.path.insert(0,'/Users/vegarbakken/sot-maskin/vinduer-2411/verktoy')
import datalag as dl; from kamfit import proj
from PIL import Image, ImageDraw
id_, kf, fn, ut = sys.argv[1:5]; K=json.load(open(kf)); c=[K['x'],K['y'],K['z_fot'],K['heading'],min(K['pitch'],88.5)]
a=json.load(open(f'/Users/vegarbakken/sot-maskin/vinduer-2411/kilder/husark/{id_}.json'))
sv=sys.argv[5] if len(sys.argv)>5 else f"/Users/vegarbakken/sot-maskin/vinduer-2411/rapport/geometri7-sv/sv/{id_}-{K['del']}.jpg"
A=Image.open(sv).convert('RGB').resize((1280,720)); d=ImageDraw.Draw(A)
F=next(f for f in a['fasader'] if f['navn']==fn); (ax,ay),(ex,ey),_,L=dl._fasade_ramme(F)
P=lambda u,z: proj(c, ax+ex*u, ay+ey*u, z, K['fov'])
for e in F['elementer']:
    if 'u' not in e or e.get('b') is None: continue
    u0,u1=e['u']-e['b']/2,e['u']+e['b']/2; z0=e.get('z',0); z1=z0+e.get('h',0)
    q=[P(u0,z0),P(u1,z0),P(u1,z1),P(u0,z1)]; d.polygon(q,outline=(255,0,0) if e['form']=='vindu' else (0,120,255))
for z in (0, a['hus']['takfot']): d.line([P(0,z),P(L,z)],fill=(255,255,0),width=2)
B=a['hus'].get('baand')
if B: d.line([P(0,B['z']),P(L,B['z'])],fill=(255,0,255),width=1); d.line([P(0,B['z']+B['h']),P(L,B['z']+B['h'])],fill=(255,0,255),width=1)
A.save(ut); print(ut)
