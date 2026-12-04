# kopierer de 7 arkene fra rev4 til rev4-bygg og setter ja=true i KOPIEN for dem som går gjennom legg_paa_husark
# forbered_bygg.py [--av] [id ...]   --av: kopier, men la ja stå som i rev4 (før-bygging av arkene)
import json, sys, copy, shutil, os
G=os.path.expanduser('~/sot-maskin/vinduer-2411'); R=os.path.expanduser('~/sot-maskin/geometri9-bygg'); sys.path[:0]=[R]; os.chdir(R)
IDS=open(os.path.expanduser('~/sot-maskin/geometri9-verktoy/ider.txt')).read().split()
av='--av' in sys.argv; arg=[a for a in sys.argv[1:] if a!='--av']
alle = arg or ([] if os.environ.get('GODKJ')=='ingen' else (os.environ.get('GODKJ','').split() or IDS))
for i in IDS: shutil.copy2(f'{G}/kilder/husark/{i}.json', f'{R}/kilder/husark/{i}.json')
if av: print('kopiert, ikke godkjent'); sys.exit()
import datalag
D=datalag.alle(); ok=[]
for id_ in alle:
    a=json.load(open(f"{R}/kilder/husark/{id_}.json"))
    if not a.get('fasader'): print(id_, 'IKKE godkjent i kopien: ingen fasader'); continue
    a['godkjent']['ja']=True
    try:
        datalag.legg_paa_husark(copy.deepcopy(D), {id_: a}); ok.append(id_)
        json.dump(a, open(f'{R}/kilder/husark/{id_}.json','w'), ensure_ascii=False, indent=1)
    except SystemExit as e: print(id_, 'IKKE godkjent i kopien, STOPP:', e)
    except Exception as e: print(id_, 'IKKE godkjent i kopien, FEIL:', type(e).__name__, e)
print('godkjent i kopien:', len(ok), ' '.join(ok))
