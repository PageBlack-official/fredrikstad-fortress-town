import csv, json, os, sys
os.chdir(os.path.expanduser('~/sot-maskin/vinduer-2411')); sys.path.insert(0,'.')
import datalag
ALLE = datalag.husark_alle(); god = set(datalag.husark_ark())
rows = list(csv.DictReader(open('rapport/hus2/kalkyle.csv', encoding='utf8'), delimiter=';'))
ut = []
for r in rows:
    i = r['bnr']
    s = r['fasader sett i dag (2019+)']
    try: a_, n_ = s.split('/'); a_, n_ = int(a_), int(n_)
    except: continue
    if n_ == 0 or a_ != n_ or i in god: continue
    a = ALLE.get(i) or {}
    g = a.get('godkjent') or {}
    fas = a.get('fasader') or []
    deler = bool(a.get('deler'))
    grunn = (g.get('grunn') or '')
    omr = any(w in grunn.lower() for w in ('omriss', 'deles', 'slår sammen', 'deler[]'))
    ut.append(dict(id=i, navn=(r['navn'] or '')[:50], n=n_, forslag=g.get('forslag'), fasader=len(fas), lest=[f.get('navn') for f in fas], deler=deler, omriss=omr, usett=a.get('usett'), grunn=grunn[:300]))
print(len(ut), 'forslag false:', sum(1 for u in ut if u['forslag'] is False))
json.dump(ut, open(os.path.expanduser('~/sot-maskin/r52-verktoy/utvalg.json'), 'w'), ensure_ascii=False, indent=1)
for u in ut:
    print(u['id'], u['n'], 'fas', u['fasader'], 'F', u['forslag'], 'deler' if u['deler'] else '', 'OMR' if u['omriss'] else '', '|', u['navn'][:35], '|', u['grunn'][:150])
