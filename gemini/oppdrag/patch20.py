import json, os, sys, math, shutil
H = os.path.expanduser('~/sot-maskin/gemini-test')
G = os.path.expanduser('~/sot-maskin/gemini-ligner')
# A: velg.py – måling brukes ikke på småting (treplata pb-40 fikk vinduer og dører fra Provianthus-gavlen bak)
p = os.path.join(H, 'velg.py'); s = open(p).read()
if 'for lite hus for måling' not in s:
    shutil.copy(p, os.path.join(H, 'velg-v4-foer-smaating.py'))
    k = "        tr = [e for e in fa['elementer'] if e['form'] == 'trapp']\n"
    assert s.count(k) == 1
    ny = ("        _p = x.get('p') or []\n"
          "        _ar = abs(sum(_p[i][0] * _p[(i + 1) % len(_p)][1] - _p[(i + 1) % len(_p)][0] * _p[i][1] for i in range(len(_p)))) / 2 if len(_p) >= 3 else 0\n"
          "        if (x.get('h') or 0) < 2.0 or _ar < 20:\n"
          "            c['for lite hus for måling (takfot under 2 m eller under 20 m2)'] += 1   # Vegar 01.12: vinduer havnet på treplata pb-40 ved Provianthuset\n"
          "            continue\n")
    s = s.replace(k, ny + k)
    compile(s, p, 'exec'); open(p, 'w').write(s); print('A: velg.py rettet')
# B: Provianthuset – spissen i omrisset langs Sprøytehusets vegg tas bort
sys.path.insert(0, G); os.chdir(G)
import datalag
d = datalag.alle()
x = {b['id']: b for b in d['bygg']}['bnr-193870317']
P = [list(q) for q in x['p']]
n = len(P); ut = []; hopp = set()
for i in range(n):
    a, b, c = P[i - 1], P[i], P[(i + 1) % n]
    # spiss: veien går ut til b og rett tilbake (forrige og neste punkt ligger nesten oppå hverandre, og b ligger langt fra dem)
    if math.hypot(a[0] - c[0], a[1] - c[1]) < 0.6 and math.hypot(b[0] - a[0], b[1] - a[1]) > 2.0:
        hopp.add(i); hopp.add((i + 1) % n)
ny_p = [q for i, q in enumerate(P) if i not in hopp]
print('B: omriss', n, '->', len(ny_p), 'punkter; tatt bort:', [P[i] for i in sorted(hopp)])
if hopp:
    rf = os.path.join(G, 'data', 'rettelser.json')
    shutil.copy(rf, os.path.join(H, 'runder', 'rettelser-foer-patch20.json'))
    r = json.load(open(rf, encoding='utf-8'))
    grunn = ('Vegar 01.12.2026 (mobilbilde 12:18 fra /lest): «veggen fra det grundmurede dekker for sprøytehuset som er omgjort til offentlig toalett». '
             'Omrisset (Studio 22.11, FKB minus plattformen) hadde en spiss fra nordøsthjørnet ut langs Sprøytehusets (pb-2) sørøstvegg og tilbake, '
             'tegnet som 5,9 m steinvegg med vinduer foran Sprøytehuset. Street View mai 2024 (pb-2-v0) viser Sprøytehuset fritt ved gavlen. Spissen tatt bort.')
    r = [o for o in r if not (o.get('id') == 'bnr-193870317' and o.get('felt') == 'p' and str(o.get('grunn', '')).startswith('Vegar 01.12.2026'))]
    r.append({'emne': 'bygg', 'id': 'bnr-193870317', 'op': 'sett', 'felt': 'p', 'verdi': ny_p, 'hvem': 'Vegar', 'dato': '2026-12-01', 'grunn': grunn})
    open(rf, 'w', encoding='utf-8').write('[\n' + ',\n'.join(json.dumps(o, ensure_ascii=False, separators=(',', ':')) for o in r) + '\n]\n')
    print('B: rettelse skrevet,', len(r), 'rettelser')
