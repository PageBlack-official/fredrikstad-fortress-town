import json,statistics as st,sys,os
for n in sys.argv[1:]:
  if not os.path.exists(n+'/liv_maal.json'): print(n,'mangler'); continue
  D=json.load(open(n+'/liv_maal.json')); d=D['f2b']
  for p in ['maskin','telefon']:
    xs=[x['full'] for x in d[p+'/frys']+d[p+'/uten']]; lv=[x['liv']['ramme_ms'] for x in d[p+'/frys']]
    p3=[x['pass3d'] for x in D['f2a'][p+'/frys']]
    print(n,p,'3D %.1f blekk %.1f fullt %.1f liv %.1f andel %.3f pass3d_ro %s kall %s'%(st.median([x['pass3d_ms'] for x in xs]),st.median([x['blekk_ms'] for x in xs]),st.median([x['ramme_ms'] for x in xs]),st.median(lv),st.median(lv)/st.median([x['ramme_ms'] for x in xs]),p3,xs[0]['kall']))
