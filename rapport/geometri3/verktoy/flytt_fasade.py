# flytt_fasade.py <hus-id> <pb-id> [--skriv]: hver fasade i husets ark legges på omrisset den ligger langs (lengden av fasadelinja
# innenfor 0,5 m fra omrisskanten, datalag.alle()). En fasade som ligger langs begge, deles der linja går fra det ene omrisset til
# det andre (u_kutt = midten av overgangen); elementene følger u. Ingen koordinater for hånd. (PAG-1976, løp D)
import json, sys, copy
R='/Users/vegarbakken/sot-maskin/vinduer-2411'; sys.path.insert(0,R)
import numpy as np, datalag
from shapely.geometry import Polygon, LineString, Point
hid,pb=sys.argv[1],sys.argv[2]; skriv='--skriv' in sys.argv
A=datalag.alle(); B={x['id']:x for x in A['bygg']}
P={i:Polygon(B[i]['p']).buffer(0) for i in (hid,pb)}
fa=f'{R}/kilder/husark/{hid}.json'; fp=f'{R}/kilder/husark/{pb}.json'
a=json.load(open(fa)); p=json.load(open(fp))
beh,flytt,logg=[],[],[]
for f in a['fasader']:
    v=np.array(f['venstre'],float); h=np.array(f['hoyre'],float); L=float(np.linalg.norm(h-v)); e=(h-v)/L
    us=np.arange(0.05,L,0.1)
    eier=[min(P,key=lambda i:P[i].exterior.distance(Point(*(v+e*u)))) for u in us]
    paa={i:sum(1 for q in eier if q==i)*0.1 for i in P}
    if paa[pb]<0.5: beh.append(f); logg.append(f"«{f['navn']}» L {L:.2f}: på {hid} ({paa[hid]:.1f} m), blir"); continue
    if paa[hid]<0.5:
        g=copy.deepcopy(f); g['flyttet_fra']=f'{hid} (PAG-1976: hele fasaden ligger langs omrisset til {pb}, {paa[pb]:.1f} m)'
        flytt.append(g); logg.append(f"«{f['navn']}» L {L:.2f}: hele på {pb}, flyttet"); continue
    # delt: overgangen
    sk=[k for k in range(1,len(eier)) if eier[k]!=eier[k-1]]
    uk=round(float(np.mean([us[k-1]+0.05 for k in sk])),2); forst=eier[0]
    logg.append(f"«{f['navn']}» L {L:.2f}: delt ved u {uk} ({forst} på u 0–{uk}); overganger {len(sk)}")
    def bit(u0,u1,til):
        g=copy.deepcopy(f); g['venstre']=[round(float(x),2) for x in v+e*u0]; g['hoyre']=[round(float(x),2) for x in v+e*u1]; g['lengde']=round(u1-u0,2)
        g['elementer']=[dict(el,u=round(el['u']-u0,2)) for el in f.get('elementer',[]) if u0-0.01<=el['u']<u1+0.01]
        if f.get('lest_u'): g['lest_u']=[round(max(f['lest_u'][0],u0)-u0,2),round(min(f['lest_u'][1],u1)-u0,2)]
        g['delt']=f"PAG-1976 flytt_fasade.py: u {u0:.2f}–{u1:.2f} av «{f['navn']}» i {hid}, på omrisset til {til}; u regnet fra den nye venstre"
        return g
    b0,b1=bit(0,uk,forst),bit(uk,L,hid if forst==pb else pb)
    for g,til in ((b0,forst),(b1,hid if forst==pb else pb)):
        (beh if til==hid else flytt).append(g)
a['fasader']=beh
p['fasader']=[q for q in p.get('fasader') or [] if 'flyttet_fra' not in q and 'delt' not in q]+flytt
for x in (a,p): x.setdefault('felt_kilder',{})['fasader_deling']=f'PAG-1976 geometri3-verktoy/D/flytt_fasade.py: fasadene lagt på omrisset de ligger langs ({hid} / {pb}, husdeling.json)'
print('\n'.join(logg))
for g in flytt: print('  ->',pb,g['navn'][:40],g.get('lest_u'),[ (el['form'],el['u']) for el in g['elementer']])
for g in beh: print('  ==',hid,g['navn'][:40],g.get('lest_u'),[ (el['form'],el['u']) for el in g['elementer']])
if skriv:
    for fn,x in ((fa,a),(fp,p)): open(fn,'w').write(json.dumps(x,ensure_ascii=False,indent=1))
