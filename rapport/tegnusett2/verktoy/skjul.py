import json,sys,math
i,d,fn=sys.argv[1:4]
k=json.load(open(f'/Users/vegarbakken/sot-maskin/vinduer-2411/rapport/tegnusett2-sv/modell/{i}-{d}.json'))['kamera']
a=json.load(open(f'/Users/vegarbakken/sot-maskin/vinduer-2411/kilder/husark/{i}.json')); f=[x for x in a['fasader'] if x['navn']==fn][0]
mx=(f['venstre'][0]+f['hoyre'][0])/2; my=(f['venstre'][1]+f['hoyre'][1])/2
for dx,dy in [(0,0),(f['venstre'][0]-mx,f['venstre'][1]-my),(f['hoyre'][0]-mx,f['hoyre'][1]-my)]:
    pass
pts=[]
for tx,ty in [(mx,my),tuple(f['venstre']),tuple(f['hoyre'])]:
    L=math.hypot(tx-k['x'],ty-k['y']); n=int(L/3)
    for j in range(n):
        t=j*3/L
        if L*(1-t)>2.5: pts.append([round(k['x']+(tx-k['x'])*t,1),round(k['y']+(ty-k['y'])*t,1)])
print(json.dumps(pts))
