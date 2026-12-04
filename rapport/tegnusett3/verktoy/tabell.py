import json, csv, os
os.chdir(os.path.expanduser('~/sot-maskin/vinduer-2411'))
U = {u['id']: u for u in json.load(open(os.path.expanduser('~/sot-maskin/r52-verktoy/utvalg.json')))}
R = json.load(open(os.path.expanduser('~/sot-maskin/r52-verktoy/dekning.json')))
DOM = {'bnr-6276016', 'bnr-193867723', 'bnr-194006187'}
SAER = {'pb-31': 'servicetelt', 'pb-36': 'drivhus', 'pb-39': 'pergola', 'pb-49': 'drivhus', 'pb-50': 'glasspaviljong', 'pb-46': 'murport i kasernemuren', 'pb-51': 'murport i kasernemuren'}
MAN = {
 'bnr-193868347': 'alle gatefasader lest, men stopper på det leste: tre butikkvinduer og glassdør uten form, gesimsbånd, z målt over en fot DTM motsier (PAG-1791)',
 'bnr-193972373': 'alle gatefasader lest, men stopper på kontrollen: Smedjegata ca. 4 m, alle panoramaer 2010–2025 står 2–3 m fra veggen og nærplanet klipper modellen; SØ-gavlen er hvit mot arkets oker (REVISJON 7)',
 'bnr-193971369': 'alle gatefasader lest, men stopper på kontrollen og terrenget: ingen panorama ≥ 6 m fra veggen, kartets bakke stiger 0,75 m langs veggen mot ca. 0,4 i fotoet (REVISJON 7)',
 'bnr-193974686': 'alle gatefasader lest, men stopper på terrenget: kartets bakke ved NV-gavlen ligger 0,4–0,7 m for lavt, sokkelen tegnes ca. 2,1 m (REVISJON 7, PAG-1738)',
 'bnr-193867707': 'alle gatefasader lest, men stopper på kontrollen: langsida mot Kasernegata har ingen standpunkt ≥ 6 m under 47° i noe år; skråfoto 2024 stemmer, men kan ikke tegnes fra samme kamera (REVISJON 7)',
 'bnr-193867596': 'alle gatefasader lest, men stopper på kontrollen: Toldbodgata ligger 1,5–2 m under kartets nullplan, modellkameraet treffer ikke langsida (7+7 vinduer talt og målt)',
 'pb-73': 'eneste gatefasade lest bak trestamme/hekk, men huset er to kropper (DOM 8,8–9,5 og 6,0–7,2) og arket har én takfot: omriss-/deler-sak',
 'bnr-193972225': 'gatefasaden mot gården lest, men stopper på naboen: teglhuset i smuget (Kirkegata 30) tegnes høyere enn fotoet og dekker vindu og dør i modellen',
}
rad = []
for i, n, mangler, deler, omr in R:
    u = U[i]
    if i == 'bnr-193867529': k, g = 'unntatt', 'Kirka (bestillingen)'
    elif i in DOM: k, g = 'unntatt', 'Vegars dom (del_a_frys): godkjenning endrer ikke kartet'
    elif i in SAER: k, g = 'unntatt', 'særhus: ' + SAER[i]
    elif deler: k, g = 'unntatt', 'deler[]-sak (OMRISS-rundene): ' + u['grunn'][:160]
    elif mangler: k, g = 'gatefasade ikke lest', 'uleste gatefasader i kalkylens retning: ' + ', '.join(mangler) + (' (grunnen nevner også omrisset)' if omr else '') + ' | ' + u['grunn'][:140]
    elif omr and i not in MAN: k, g = 'unntatt', 'omriss-sak: ' + u['grunn'][:160]
    else: k, g = 'stopper ikke på usette vegger', MAN[i]
    rad.append(dict(id=i, navn=u['navn'], gatefasader=n, uleste_gatefasader='; '.join(mangler), kategori=k, grunn=g.replace('\n', ' ')))
with open('rapport/tegnusett3/utvalg.csv', 'w', encoding='utf8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rad[0]), delimiter=';'); w.writeheader(); w.writerows(rad)
from collections import Counter
print(len(rad), Counter(r['kategori'] for r in rad))
