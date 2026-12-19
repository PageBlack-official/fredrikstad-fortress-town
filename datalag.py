"""Datalaget: ett sted for hvordan kartets data leses, rettes og kobles sammen.
Brukes av bygg.py, regelsjekkene og verktøyene, så reglene for rettelser og ID-er bare finnes én gang.

ID-er (26.10.2026): hvert bygg har en fast nøkkel i feltet `id`.
  bnr-<bygningsnummer>  bygget finnes i Matrikkelen (Kartverket, CC BY 4.0). Statens nøkkel: samme nummer brukes av
                        kommunen, Forsvarsbygg, meglere og Riksantikvaren. Står det flere matrikkelbygg i samme fotavtrykk,
                        ligger alle i `matrikkel`, og det laveste nummeret er nøkkelen.
  pb-<løpenummer>       objekt uten matrikkelbygg (porter, murer, uthus OSM har og matrikkelen ikke). Løpenummeret deles
                        ut én gang og brukes aldri igjen.
Alle ID-er som noen gang er delt ut, står i kilder/id-register.txt (bare tillegg). En ID forsvinner aldri: et bygg som
ikke skal vises, skjules med grunn. Rettelser og koblinger (porter, legende) peker på ID, aldri på plass i lista.
"""
import json, math, os

ROT = os.path.dirname(os.path.abspath(__file__))
ORIGO = (10.952745, 59.202835)          # modellens (0,0): lon, lat (KILDER.md); x = øst, y = nord i meter
_R = 6378137.0


def _merc(lon, lat):
    return _R * math.radians(lon), _R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


_MX0, _MY0 = _merc(*ORIGO)
_S = math.cos(math.radians(ORIGO[1]))


def _ark_farger(t):
    """Fargene på en takark fra arket: [front] eller [front|None, takfarge] (PAG-1980: takarker med egen takfarge, kobber på Voldgt. 11).
    Uten takfarge er lista som før, så arker uten feltet tegnes og regnes likt."""
    if t.get('takfarge'):
        return [list(t['farge']) if t.get('farge') else None, list(t['takfarge'])]
    return [list(t['farge'])] if t.get('farge') else []


def til_modell(lon, lat):
    """Grader -> modellmeter. Samme projeksjon som src/00_oppsett.js (web-mercator skalert til meter ved origo)."""
    mx, my = _merc(lon, lat)
    return (mx - _MX0) * _S, (my - _MY0) * _S


# Hus med eget fasadeverktøy (02.11, avvik A1): vind, arker, piper og sokkel eies av verktøyet, og kjedens generelle
# fasadeverktøy (fasade_tegning.py legg_inn m.fl.) hopper over dem. Verktøyet står i bygg_kjede.py etter fasadeverktøyene,
# så det vinner også om en gammel linje skulle ligge igjen. Regel 37 sjekker at det effektive bygget er det verktøyet gir.
# 29.10 manglet dette: fasade_tegning.py la Kvartal11 (2015) og Street View 2010 over Kaserna etter ombyggingen, og
# veggen mot torget mistet 34 av 45 vinduer.
EGNE_FASADER = {'bnr-193867537': 'verktoy/kaserna.py'}


def les(navn):
    return json.load(open(os.path.join(ROT, 'data', navn + '.json'), encoding='utf8'))


def indeks(liste):
    """id -> plass i lista. Stopper hvis to objekter har samme id."""
    ut = {}
    for i, x in enumerate(liste):
        if 'id' not in x:
            continue
        if x['id'] in ut:
            raise SystemExit(f"id brukt to ganger: {x['id']} (plass {ut[x['id']]} og {i})")
        ut[x['id']] = i
    return ut


def legg_paa_rettelser(data, rettelser):
    """Rettelseslaget legges oppå grunndataene. Hver rettelse peker på id. Nyere linje vinner over eldre.
    Operasjoner:
      sett   felt = verdi på objektet med id
      skjul  objektet vises ikke (grunnen står i feltet skjul); id-en finnes fortsatt
      ny     et objekt grunndataene ikke har (verdi = hele objektet, med id). De nye legges bakerst i lista, i rekkefølgen
             de står i rettelsene, før noen sett/skjul legges på, så en rettelse kan peke på et nytt objekt uansett hvor den
             står. Står samme id i flere ny-linjer, vinner den nyeste. En ny-id kan ikke være en id grunndataene har.
             Plassene til objektene i grunndataene endres aldri (regel 02 og rapport/hoyder bruker plass i lista)."""
    oppslag = {emne: indeks(v) for emne, v in data.items() if isinstance(v, list)}
    nye = {}
    for r in rettelser:
        if r['op'] == 'ny':
            v = r.get('verdi') or {}
            if v.get('id') != r.get('id'):
                raise SystemExit(f"ny-rettelse: id i linja ({r.get('id')}) og i objektet ({v.get('id')}) er ulike")
            if r['id'] in oppslag.get(r['emne'], {}):
                raise SystemExit(f"ny-rettelse: {r['emne']} {r['id']} finnes i grunndataene (bruk sett)")
            nye.setdefault(r['emne'], {})[r['id']] = v
    for emne, obj in nye.items():
        liste = data.setdefault(emne, [])
        for id_, v in obj.items():
            oppslag.setdefault(emne, {})[id_] = len(liste)
            liste.append(json.loads(json.dumps(v)))
    for r in rettelser:
        emne, op = r['emne'], r['op']
        if op == 'ny':
            continue
        i = oppslag.get(emne, {}).get(r.get('id'))
        if i is None:
            raise SystemExit(f"rettelse peker på noe som ikke finnes: {r.get('emne')} {r.get('id')}")
        if op == 'sett':
            data[emne][i][r['felt']] = r['verdi']
        elif op == 'skjul':
            data[emne][i]['skjul'] = f"{r.get('hvem', '?')} {r.get('dato', '?')}: {r.get('grunn', '')}"
        else:
            raise SystemExit(f"ukjent rettelse-operasjon: {op}")
    return data


def nye_ider(rettelser, emne='bygg'):
    """Id-ene som rettelseslaget lager (op ny)."""
    return {r['id'] for r in rettelser if r['op'] == 'ny' and r['emne'] == emne}


def alle(raa=False):
    """Alle emnene i data/ som ett objekt, med rettelsene lagt oppå (raa=True gir grunndataene)."""
    data = {f[:-5]: les(f[:-5]) for f in sorted(os.listdir(os.path.join(ROT, 'data'))) if f.endswith('.json')}
    rettelser = data.pop('rettelser', [])
    if raa:
        return data
    grunn = [dict(x) for x in data['bygg']]
    data = gress_under_krone(tak_etter_kilde(legg_paa_husark(hoyden_styrer(legg_paa_rettelser(data, rettelser), grunn))))
    if REGISTER_STRENG:
        data = legg_paa_register(data, rettelser)
        if FRA_ARK:
            data = bygg_fra_arkene(data)
    if UTFYLLING:
        data = legg_paa_utfylling_ulest(data)
    # takaksen (Vegar 26.11 00:49): mønet og takfoten følger hovedfasaden, verktoy/takakse.py. Godkjente ark bygger taket selv
    import sys
    if os.path.join(ROT, 'verktoy') not in sys.path:
        sys.path.insert(0, os.path.join(ROT, 'verktoy'))
    import takakse
    data = takakse.rett_alle(legg_paa_dom(data), hopp_over=set(husark_ark()) | set(dom_hus()))  # Vegars dom (Del A) står fryst
    data.pop('_takakse', None)
    data = legg_paa_tak_dom(data)     # endene på taket målt i høydemodellen (tak-hele-byen-16122026, verktoy/tak_fra_dom.py)
    _vm_sti = os.path.join(ROT, 'kilder', 'vegg-materiale.json')
    if os.path.exists(_vm_sti):
        _vm_hus = (json.load(open(_vm_sti, encoding='utf-8')) or {}).get('hus') or {}
        for _x in data.get('bygg') or []:
            if _x.get('vegg_tegl'):
                continue
            _bid = str(_x.get('id') or '')
            _mat = _vm_hus.get(_bid)
            if _mat is None and '~' in _bid:
                _mat = _vm_hus.get(_bid.split('~', 1)[0])
            if _mat == 'panel':
                _x['vegg_panel'] = 1
            elif _mat == 'puss':
                _x['vegg_puss'] = 1
            elif _mat == 'tegl':
                _x['vegg_tegl_lest'] = 1
    data = legg_paa_logikk(data)      # trapp under dør og gesims for alle hus (fredag-3)
    return legg_paa_vegar(data)   # Vegars rettinger (kilder/vegar.json, verktoy/rett.py) står øverst: siste lag


# ---- endene på taket fra høydemodellen, hele byen (tak-hele-byen-16122026) ----
# kilder/tak-dom-ender.json skrives av verktoy/tak_fra_dom.py: per hus mønets retning (fra de målte endene i tak_dom.json) og formen
# per ende (gavl / halvvalm med inn og fall / valm). Taket bygges på nytt med tak_enkel over ett rektangel; mønehøyden og takfoten
# beholdes, halvvalmen går inn `inn` m fra gavlveggen (samme fall som langsidene). Piper og arker følger det nye taket.
# Laget ligger etter takakse og før Vegars lag (vegar.json vinner). TAK_DOM_ENDER=0 gir kartet uten (det tak_fra_dom.py leser).
TAK_DOM_FIL = os.path.join(ROT, 'kilder', 'tak-dom-ender.json')


def tak_dom_ender_bygg(x, R):
    """Bygger taket til x etter R = {th, ender: [{xy, form, inn}]}. Gir True når taket er bygd."""
    import sys
    if os.path.join(ROT, 'verktoy') not in sys.path:
        sys.path.insert(0, os.path.join(ROT, 'verktoy'))
    import numpy as np
    import tak_enkel as TE
    from shapely.geometry import Polygon
    if not x.get('tak2') or len(x.get('p') or []) < 3:
        return False
    gammel = max(q[2] for f in x['tak2'] for q in f) * (x.get('th') or 1.0)
    if gammel <= 0:
        return False
    P = Polygon(x['p']).buffer(0)
    th, K = TE.kropper(P, None, maks=1)     # mønet følger hovedfasaden (takakse); R['th'] (målt akse) velger bare hvilken vei
    k = dict(K[0])
    E = R['ender']
    a, b = TE.til_lokal(np.array([E[0]['xy'], E[1]['xy']], float), th)
    k['langs'] = abs(b[0] - a[0]) >= abs(b[1] - a[1])
    si = 0 if k['langs'] else 1
    s0, s1 = (k['u0'], k['u1']) if k['langs'] else (k['v0'], k['v1'])
    hm = ((k['v1'] - k['v0']) if k['langs'] else (k['u1'] - k['u0'])) / 2
    ef = ['sal', 'sal']; halv = []
    for e_, m in zip(E, (a, b)):
        i = 0 if abs(m[si] - s0) < abs(m[si] - s1) else 1
        f = {'gavl': 'sal'}.get(e_['form'], e_['form'])
        ef[i] = f
        if f == 'halvvalm':
            halv.append(max(0.0, min(1.0 - float(e_.get('inn', HALVVALM_INN)) / hm, 0.98)))
    if ef == ['sal', 'sal']:
        k['form'] = 'sal'
    else:
        k['form'] = 'halvvalm' if 'halvvalm' in ef else 'valm'
        k['ende_former'] = tuple(ef)
        if halv:
            k['halv'] = sum(halv) / len(halv)     # tak_enkel har én halv per kropp; to ulike halvvalmer tas som snittet
    k['ender'] = ('fri', 'fri')
    tak2, gavl2 = TE.tak_hus(P, dict(th=th, kropper=[k]))
    tmax = max((q[2] for f in tak2 for q in f), default=0) or 1.0
    # th (takets skala, målt i Kartverket for mange hus, regel 02) står; høydene i det nye taket skaleres så mønet står der det sto
    th0 = x.get('th') or 1.0
    sk = gammel / (tmax * th0)
    x['tak2'] = [[[q[0], q[1], round(q[2] * sk, 3)] + list(q[3:]) for q in f] for f in tak2]
    x['gavl2'] = [[[q[0], q[1], round(q[2] * sk, 3)] + list(q[3:]) for q in g] for g in gavl2]
    x['takform'] = R.get('takform') or x.get('takform')
    x.pop('takakse', None)        # sk står (src/07 tegner tak2 først), så bare takfeltene endres
    for felt in ('piper', 'arker'):
        if x.get(felt):
            x[felt] = [[q[0], q[1], round(x['h'] + (tak_t(x, q[0], q[1]) or 0) * x['th'], 2)] + list(q[3:]) for q in x[felt]]
    return True


def tak_floyer_spek(x, floyer, felt='form'):
    """Takspeken (verktoy/tak_enkel.py) for et sammensatt hus: hver fløy med mønet langs den målte aksen og formen per ende
    (floyer = [{u0, u1, v0, v1 som nøkkel (kropp-nummer), ender: [{xy, form, tegnet, fri, inn}]}], fredag-2). Kroppene er
    tak_enkel.kropper(maks=3), de samme verktoy/tak_dom.py målte."""
    import sys
    if os.path.join(ROT, 'verktoy') not in sys.path:
        sys.path.insert(0, os.path.join(ROT, 'verktoy'))
    import numpy as np
    import tak_enkel as TE
    from shapely.geometry import Polygon
    P = Polygon(x['p']).buffer(0)
    th, K = TE.kropper(P, None, maks=3)
    for R in floyer:
        k = K[R['kropp']]
        a, b = TE.til_lokal(np.array([R['ender'][0]['xy'], R['ender'][1]['xy']], float), th)
        k['langs'] = bool(abs(b[0] - a[0]) >= abs(b[1] - a[1]))
        si = 0 if k['langs'] else 1
        snu = a[si] > b[si]
        E = R['ender'][::-1] if snu else R['ender']
        s0, s1, q0, q1 = (k['u0'], k['u1'], k['v0'], k['v1']) if k['langs'] else (k['v0'], k['v1'], k['u0'], k['u1'])
        hm = (q1 - q0) / 2
        k['ender'] = tuple('fri' if e['fri'] else 'inne' for e in E)
        ef = tuple({'gavl': 'sal'}.get(e[felt], e[felt]) if e['fri'] else 'sal' for e in E)
        k['form'] = 'sal' if ef == ('sal', 'sal') else ('halvvalm' if 'halvvalm' in ef else 'valm')
        if k['form'] != 'sal':
            k['ende_former'] = ef
            halv = [max(0.0, min(1.0 - float(e.get('inn', HALVVALM_INN)) / hm, 0.98)) for e, f in zip(E, ef) if f == 'halvvalm']
            if halv:
                k['halv'] = sum(halv) / len(halv)
    return P, dict(th=th, kropper=K)


def tak_floyer_bygg(x, R):
    """Legger taket på et sammensatt hus etter de målte endene per fløy. Mønehøyden (th, det høyeste punktet) står."""
    import tak_enkel as TE
    gammel = max(q[2] for f in x['tak2'] for q in f)
    P, spek = tak_floyer_spek(x, R['floyer'])
    tak2, gavl2 = TE.tak_hus(P, spek)
    sk = gammel / (max((q[2] for f in tak2 for q in f), default=0) or 1.0)
    x['tak2'] = [[[q[0], q[1], round(q[2] * sk, 3)] + list(q[3:]) for q in f] for f in tak2]
    x['gavl2'] = [[[q[0], q[1], round(q[2] * sk, 3)] + list(q[3:]) for q in g] for g in gavl2]
    x['takform'] = R['takform']
    x.pop('takakse', None)
    for felt in ('piper', 'arker'):
        if x.get(felt):
            x[felt] = [[q[0], q[1], round(x['h'] + (tak_t(x, q[0], q[1]) or 0) * x['th'], 2)] + list(q[3:]) for q in x[felt]]


FLOY_DOM_FIL = os.path.join(ROT, 'kilder', 'husregister', 'floy_dom.json')


def floy_dom_bygg(x, R):
    """Fløy gjennom taket (del 2 fra deler-16122026) på et hus uten godkjent ark, fra floy_dom.json (verktoy/floy_dom.py): de klare
    fløyene (paa) blir frontispiser med gjennom. Høydene er målt over bakken i DOM; takfoten og spissen legges relativt til
    husets takfot (x['h']) med målt takfot som null, så fløyen står like høyt over taket som målt."""
    import numpy as np
    from shapely.geometry import LineString as _LS, Polygon as _Pg
    if not x.get('tak2') or not x.get('h'):
        return
    E0, E1 = np.array(R['ende_xy'], float)
    u = (E1 - E0) / np.linalg.norm(E1 - E0); w = np.array([-u[1], u[0]]); c = (E0 + E1) / 2
    P = _Pg(x['p']).buffer(0)
    gammel = max(q[2] for f in x['tak2'] for q in f) * (x.get('th') or 1.0)
    H = dict(takfot=float(x['h']), mone=float(x['h']) + gammel)
    front = []
    for f in R['floyer']:
        if not f.get('paa'):
            continue
        n = w * f['side']
        m = c + u * f['s']
        hit = _LS([m, m + n * 40]).intersection(P.exterior)
        pts = [np.array(g.coords[0]) for g in getattr(hit, 'geoms', [hit]) if not g.is_empty]
        if not pts:
            continue
        p = max(pts, key=lambda q: float((q - m) @ n))
        vh = round(max(0.0, f['takfot'] - R['takfot']), 3); rs = round(f['spiss'] - f['takfot'], 3)
        hb = f['b'] / 2
        e = np.array([-n[1], n[0]])         # mot høyre sett utenfra (som _fasade_ramme: n = (ey, −ex))
        a_, b_ = p - e * hb, p + e * hb
        front.append(dict(a=[round(float(a_[0]), 2), round(float(a_[1]), 2)], b=[round(float(b_[0]), 2), round(float(b_[1]), 2)],
                          n=[round(float(n[0]), 4), round(float(n[1]), 4)], z0=H['takfot'], vegg_h=vh, reis=rs,
                          dyp=_floy_dyp(x, H, (float(p[0]), float(p[1])), (float(n[0]), float(n[1])), H['takfot'] + vh + rs),
                          gjennom=1, gavl=None))
    if front:
        x['frontispiser'] = list(x.get('frontispiser') or []) + front
        x['tak2'] = _klipp_takfot_ved_floy(x['tak2'], front)


def legg_paa_tak_dom(data):
    if os.environ.get('TAK_DOM_ENDER', '1') == '0':
        return data
    ind = indeks(data['bygg'])
    if os.path.exists(TAK_DOM_FIL):
        H = (json.load(open(TAK_DOM_FIL, encoding='utf8')) or {}).get('hus') or {}
        for id_, R in H.items():
            if id_ in ind and not data['bygg'][ind[id_]].get('skjul'):
                (tak_floyer_bygg if R.get('floyer') else tak_dom_ender_bygg)(data['bygg'][ind[id_]], R)
    if os.path.exists(FLOY_DOM_FIL) and os.environ.get('FLOY_DOM', '1') != '0':
        H = (json.load(open(FLOY_DOM_FIL, encoding='utf8')) or {}).get('hus') or {}
        for id_, R in H.items():
            if id_ in ind and not data['bygg'][ind[id_]].get('skjul') and any(f.get('paa') for f in R['floyer']):
                floy_dom_bygg(data['bygg'][ind[id_]], R)
    return data


# ---- LOGIKKEN OVER HELE BYEN: trapp under dør og gesims (fredag-3, 18.12; HUSOPPSKRIFT 4) ----
# Ett lag for alle hus, rett før Vegars lag i alle() og på nytt etter målt-laget (bygg_maalt), så det ser de dørene kartet tegner.
# Det laget selv har lagt på (regel: 1), tas bort først, så det kan kjøres flere ganger. LOGIKK=0 gir kartet uten.
# Trapp: hver dør (typ 1, dør/overlysdør/rundbuet dør) med underkant over 0,12 m og uten trapp får en. Ikke porter, luker og
# balkongdører, og ikke der trappa ville stå foran en port eller inne i et annet bygg, eller (over 3 trinn) gå gjennom en mur. Vegars trapp=bort står (laget over).
# Gesims: teglhus med takfot (vegg_tegl / vegg-materiale.json) får den langs takfoten, i veggens fargetone. Ikke over gavler (veggen er
# én flate til spissen), ikke over en fløy gjennom taket, ikke der et nabobygg står inntil. src/07 tegner gesims.kanter stykke for stykke.
LOGIKK_DOR = (1, 9, 15)
LOGIKK_Z, LOGIKK_Z_MAKS, LOGIKK_LUKE, LOGIKK_PORT = 0.12, 2.5, 1.3, 2.4      # m: terskel fra/til, minste dørhøyde, bredde som er port
GESIMS_H, GESIMS_UT, GESIMS_MIN_HUS, GESIMS_TONE = 0.3, 0.06, 2.5, 0.85   # tone: veggens egen farge, litt mørkere, så kanten synes


def _logikk_ramme(x, y, n, b, d):
    """Rektangelet b bredt og d dypt ut fra veggpunktet (x, y) i retningen n."""
    from shapely.geometry import Polygon as _Pg
    ex, ey = n[1], -n[0]; h = b / 2
    return _Pg([(x - ex * h + n[0] * o, y - ey * h + n[1] * o) for o in (0.05, d)] +
               [(x + ex * h + n[0] * o, y + ey * h + n[1] * o) for o in (d, 0.05)])


def logikk_trapper(x, naboer=(), porter=(), murer=()):
    """(nye trapper, [(dør, grunn)] for dem som ikke fikk). naboer = [(id, polygon)], porter = [(id, v)] i hele byen."""
    ut, nei = [], []; so = x.get('sokkel') or {}; egen = x['id'].split('~')[0]
    for v in x.get('vind') or []:
        if len(v) < 12 or int(v[9]) != 1 or int(v[11]) not in LOGIKK_DOR:
            continue
        z = round(v[2] - v[8] / 2, 2); n = [round(v[5], 4), round(v[6], 4)]
        if z <= LOGIKK_Z:
            continue
        if any(abs((t['x'] - v[0]) * n[0] + (t['y'] - v[1]) * n[1]) < 1.0 and t['n'][0] * n[0] + t['n'][1] * n[1] > 0.7
               and abs((t['x'] - v[0]) * n[1] - (t['y'] - v[1]) * n[0]) <= max(t['b'], v[7]) / 2 + 0.1 for t in (x.get('trapper') or []) + ut):
            continue
        if z > LOGIKK_Z_MAKS:
            nei.append((v, f'balkongdør, terskel {z} m')); continue
        if v[8] < LOGIKK_LUKE:
            nei.append((v, f'luke, {v[8]} m høy')); continue
        if v[7] > LOGIKK_PORT:
            nei.append((v, f'port, {v[7]} m bred')); continue
        trinn = max(1, round(z / 0.17)); b, dyp = round(v[7] + 0.3, 2), round(0.3 * trinn, 2)
        R = _logikk_ramme(v[0], v[1], n, b, dyp)
        pv = next((i for i, w in porter if abs(w[0] - v[0]) + abs(w[1] - v[1]) < 20 and w is not v
                   and R.intersection(_logikk_ramme(w[0], w[1], (w[5], w[6]), w[7], 3.0)).area > 0.05), None)
        if pv:
            nei.append((v, f'trappa ville stått foran porten på {pv}')); continue
        nv = next((i for i, P in naboer if i.split('~')[0] != egen and P.intersects(R) and P.intersection(R).area > 0.1 * R.area), None)
        if nv:
            nei.append((v, f'trappa ville stått inne i {nv}')); continue
        if trinn > 3 and any(M.intersects(R) and M.intersection(R).area > 0.05 for M in murer):
            nei.append((v, f'trappa ({dyp} m) ville gått gjennom en mur eller et gjerde')); continue
        ut.append(dict(x=v[0], y=v[1], n=n, b=b, h=z, dyp=dyp, trinn=trinn, farge=so.get('farge', [150, 146, 140]), skygge=so.get('skygge'),
                       stein=so.get('type') == 'naturstein', rekkverk=None, regel=1))
    return ut, nei


def gesims_kanter(x, naboer=()):
    """[[ax, ay, bx, by, nx, ny]]: stykkene av omrisset der taket begynner i takfoten (ikke gavl), uten fløyene gjennom taket og
    uten strekninger med et like høyt bygg inntil. Går stykket til et utoverhjørne, forlenges det med utstikket, så hjørnet lukkes."""
    from shapely.geometry import Point as _Pt, Polygon as _Pg
    p = [q[:2] for q in x['p']]; sg = 1 if _Pg(p).exterior.is_ccw else -1; th = x.get('th') or 0.82; ut = []
    fl = [F for F in x.get('frontispiser') or [] if F.get('gjennom')]
    felt = []                                        # pussede eller malte felt som går opp til takfoten: ikke teglgesims foran dem
    for F in x.get('fasadefelt') or []:
        us = [q[0] for q in F['ytre']]
        if max(q[1] for q in F['ytre']) > x['h'] - GESIMS_H and max(us) - min(us) > 0.5:
            felt.append((F['a'][0], F['a'][1], min(us), max(us), F['n'][0], F['n'][1], F['e'][0], F['e'][1]))
    for S in x.get('fasadesegmenter') or []:         # flere fasader på samme vegg: bare segmentene i husets egen farge er teglveggen
        L = math.hypot(S['b'][0] - S['a'][0], S['b'][1] - S['a'][1]) or 1.0
        e = ((S['b'][0] - S['a'][0]) / L, (S['b'][1] - S['a'][1]) / L)
        for g in S.get('segmenter') or []:
            if g.get('vegg') and list(g['vegg']) != list(x.get('vegg') or []):
                felt += [(S['a'][0], S['a'][1], g['fra_m'], g['til_m'], t * e[1], -t * e[0], e[0], e[1]) for t in (1, -1)]
    kant = []
    for a, c in zip(p, p[1:] + p[:1]):
        L = math.hypot(c[0] - a[0], c[1] - a[1])
        if L >= 0.05:
            e = ((c[0] - a[0]) / L, (c[1] - a[1]) / L); kant.append((a, e, (e[1] * sg, -e[0] * sg), L))
    for i, (a, e, n, L) in enumerate(kant):
        N = max(1, round(L / 0.1)); st = L / N; fri = []
        for k in range(N):
            s = (k + 0.5) * st; q = (a[0] + e[0] * s, a[1] + e[1] * s)
            t = [(tak_t(x, q[0] - n[0] * 0.15 + e[0] * o, q[1] - n[1] * 0.15 + e[1] * o) or 0) * th for o in (-0.04, 0.04)]
            ok = max(t) < 0.35 and abs(t[1] - t[0]) < 0.02
            for F in fl:
                m = ((F['a'][0] + F['b'][0]) / 2, (F['a'][1] + F['b'][1]) / 2)
                b = math.hypot(F['b'][0] - F['a'][0], F['b'][1] - F['a'][1])
                if n[0] * F['n'][0] + n[1] * F['n'][1] > 0.9 and abs((q[0] - m[0]) * n[0] + (q[1] - m[1]) * n[1]) < 0.4 \
                        and abs((q[0] - m[0]) * e[0] + (q[1] - m[1]) * e[1]) < b / 2 + 0.05:
                    ok = False
            if ok and any(abs((q[0] - f[0]) * n[0] + (q[1] - f[1]) * n[1]) < 0.4 and n[0] * f[4] + n[1] * f[5] > 0.9
                          and f[2] <= (q[0] - f[0]) * f[6] + (q[1] - f[1]) * f[7] <= f[3] for f in felt):
                ok = False
            if ok and any(P.contains(_Pt(q[0] + n[0] * 0.2, q[1] + n[1] * 0.2)) for _, P in naboer):
                ok = False
            fri.append(ok)
        k = 0
        while k < N:
            if not fri[k]:
                k += 1; continue
            j = k
            while j < N and fri[j]:
                j += 1
            s0, s1 = k * st, j * st
            if s1 - s0 >= min(1.0, L * 0.9) and s1 - s0 >= 0.3:
                def utover(u, w):                    # hjørnet mellom kant u og neste w stikker ut
                    return (u[1][0] * w[1][1] - u[1][1] * w[1][0]) * sg > 0.1
                if k == 0 and utover(kant[i - 1], kant[i]):
                    s0 -= GESIMS_UT
                if j == N and utover(kant[i], kant[(i + 1) % len(kant)]):
                    s1 += GESIMS_UT
                ut.append([round(a[0] + e[0] * s0, 2), round(a[1] + e[1] * s0, 2), round(a[0] + e[0] * s1, 2), round(a[1] + e[1] * s1, 2),
                           round(n[0], 4), round(n[1], 4)])
            k = j
    return ut


def logikk_gesims(x, naboer=()):
    """(gesims eller None, grunn) for ett hus."""
    if not (x.get('vegg_tegl') or x.get('vegg_tegl_lest') or x.get('gesims_lest')):   # gesims_lest (19.12): husarket sier hus.gesims = true (pusset murhus med profilert gesims, sett i fotoet)
        return None, None
    if x.get('gesims'):
        return None, 'har gesims fra før'
    if any(B['z'] + (B.get('h') or 0.2) >= x['h'] - 0.3 for B in x.get('baand') or []):
        return None, 'arket har lest gesimsen (bånd under takfoten)'
    if not x.get('gml'):
        return None, 'tegnes lyst (utenfor Gamlebyen)'
    if x.get('flatt') or x.get('takform') == 'flatt' or not x.get('tak2') or x.get('kirke') or x.get('fort'):
        return None, 'ingen takfot'
    if x['h'] < GESIMS_MIN_HUS:
        return None, f"takfot {x['h']} m: mur, port eller skur"
    K = gesims_kanter(x, naboer)
    if not K:
        return None, 'ingen fri takfot'
    mork = lambda c: [int(round(v * GESIMS_TONE)) for v in c] if c else None
    return dict(h=GESIMS_H, farge=mork(x.get('vegg')), skygge=mork(x.get('veggs')), kanter=K, regel=1), None


def legg_paa_logikk(data, bare=None, logg=None):
    """Trapp under dør og gesims på alle hus. bare = {id}: bare disse (naboene leses fra hele data). logg = liste som fylles med
    (id, 'trapp' | 'gesims' | 'baand', 'på' | 'ikke', tekst)."""
    if os.environ.get('LOGIKK', '1') == '0':
        return data
    from shapely.geometry import LineString as _LS, Polygon as _Pg, box as _box
    from shapely.strtree import STRtree as _Tre
    logg = [] if logg is None else logg
    B = [x for x in data['bygg'] if x.get('id') and not x.get('skjul') and len(x.get('p') or []) > 2]
    POL = [_Pg([q[:2] for q in x['p']]).buffer(0) for x in B]; TRE = _Tre(POL)
    porter = [(x['id'], v) for x in B for v in x.get('vind') or [] if len(v) > 11 and (int(v[9]) == 2 or (int(v[9]) == 1 and (
        int(v[11]) == 19 or (int(v[11]) in LOGIKK_DOR and v[7] > LOGIKK_PORT))))]
    murer = []
    for g in (data.get('murer') or []) + (data.get('gjerder') or []) + (data.get('teglmurer') or []):
        q = g.get('p') if isinstance(g, dict) else g
        if q and len(q) > 1:
            murer.append(_LS([w[:2] for w in q]).buffer((g.get('tykk') or 0.2) / 2 if isinstance(g, dict) else 0.1))
    for k, x in enumerate(B):
        if bare is not None and x['id'] not in bare:
            continue
        if any(t.get('regel') for t in x.get('trapper') or []):
            x['trapper'] = [t for t in x['trapper'] if not t.get('regel')]
        if (x.get('gesims') or {}).get('regel'):
            x.pop('gesims')
        nb = [j for j in TRE.query(_box(*POL[k].bounds).buffer(6)) if j != k]
        nye, nei = logikk_trapper(x, [(B[j]['id'], POL[j]) for j in nb], porter, murer)
        if nye:
            x['trapper'] = list(x.get('trapper') or []) + nye
        logg += [(x['id'], 'trapp', 'på', f"terskel {t['h']} m, {t['trinn']} trinn") for t in nye] + [(x['id'], 'trapp', 'ikke', g) for _, g in nei]
        tegl = x.get('vegg_tegl') or x.get('vegg_tegl_lest')
        if tegl and x.get('baand'):              # teglhus: aldri bånd mellom etasjene, bare under takfoten
            B_ = [b for b in x['baand'] if b['z'] + (b.get('h') or 0.2) >= x['h'] - 0.3]
            if len(B_) < len(x['baand']):
                logg.append((x['id'], 'baand', 'ikke', f"{len(x['baand']) - len(B_)} etasjebånd på tegl tatt bort")); x['baand'] = B_
        hoye = [(B[j]['id'], POL[j]) for j in nb if B[j].get('h', 0) >= x.get('h', 0) - 0.3]
        G, grunn = logikk_gesims(x, hoye)
        if G:
            x['gesims'] = G
            logg.append((x['id'], 'gesims', 'på', f"{len(G['kanter'])} stykker, {sum(math.hypot(q[2] - q[0], q[3] - q[1]) for q in G['kanter']):.0f} m"))
        elif grunn:
            logg.append((x['id'], 'gesims', 'ikke', grunn))
        elif any(F.get('gjennom') for F in x.get('frontispiser') or []):
            logg.append((x['id'], 'gesims', 'ikke', 'fløy gjennom taket, men ikke lest som tegl: ' +
                         ('panel' if x.get('vegg_panel') else 'puss' if x.get('vegg_puss') else 'materialet er ikke lest')))
    return data


# ---- Vegars rettinger: øverste lag (03.12, KILDERANG.md: Vegar > målt/tegning > lest > regel) ----
# kilder/vegar.json er én linje per retting, skrevet av verktoy/rett.py fra vanlige ord («Artillerismien vegg=rød tegl»).
# Laget kjøres sist i alle() og igjen sist i bygg_maalt._anvend_maalinger, så ingen kilde under kan skrive over det.
# Fargene kommer fra paletten (kilder/palett.json) per materiale, ikke fra foto-piksler: et teglhus kan ikke bli bleket av sola.
# Nyeste linje per (id, felt) vinner. Å angre er å fjerne linja (rett.py angre).
VEGAR_FIL = os.path.join(ROT, 'kilder', 'vegar.json')
PALETT_FIL = os.path.join(ROT, 'kilder', 'palett.json')
MATERIAL_FLAGG = {'tegl': 'vegg_tegl_lest', 'panel': 'vegg_panel', 'puss': 'vegg_puss'}
TAKFORM_ORD = {'sal': 'sal', 'saltak': 'sal', 'valm': 'valm', 'helvalm': 'valm', 'halvvalm': 'halvvalm', 'knekk': 'knekk',
               'mansard': 'knekk', 'knekktak': 'knekk', 'flatt': 'flatt', 'pult': 'pult'}


def vegar_linjer():
    return json.load(open(VEGAR_FIL, encoding='utf8')) if os.path.exists(VEGAR_FIL) else []


def palett():
    return json.load(open(PALETT_FIL, encoding='utf8')) if os.path.exists(PALETT_FIL) else {'vegg': {}, 'tak': {}}


def vegar_farge(felt, verdi, P=None):
    """(rgb, materiale) for et palettord eller «r,g,b»."""
    P = palett() if P is None else P
    v = str(verdi).strip().lower()
    if v in (P.get(felt) or {}):
        e = P[felt][v]
        return list(e['rgb']), e.get('materiale')
    deler = [d for d in v.replace(' ', ',').split(',') if d]
    if len(deler) == 3 and all(d.isdigit() for d in deler):
        return [int(d) for d in deler], None
    raise SystemExit(f"vegar.json: ukjent {felt}farge «{verdi}» (palettord i kilder/palett.json eller r,g,b)")


def vegar_takform(x, form):
    """Bygger taket på nytt fra omrisset med formen Vegar har sagt; mønehøyden beholdes."""
    import sys
    if os.path.join(ROT, 'verktoy') not in sys.path:
        sys.path.insert(0, os.path.join(ROT, 'verktoy'))
    import tak_enkel as TE
    from shapely.geometry import Polygon
    th0 = x.get('th') or 0.82
    mone = max((q[2] for f in x.get('tak2') or [] for q in f), default=0) * th0 or None
    P = Polygon(x['p']).buffer(0)
    th, K = TE.kropper(P, None, maks=3)
    for k in K:
        k['form'] = 'sal' if form == 'knekk' else form
        k['langs'] = (k['u1'] - k['u0']) >= (k['v1'] - k['v0']); k['ender'] = ('fri', 'fri')
    tak2, gavl2 = TE.tak_hus(P, dict(th=th, kropper=K))
    tmax = max((q[2] for f in tak2 for q in f), default=0) or 1.0
    x['th'] = round(mone / tmax, 3) if mone else th
    x.pop('_knekk', None)
    if form == 'knekk':
        tak2 = knekktak(tak2, x['th']); x['_knekk'] = True
    x['tak2'], x['gavl2'], x['takform'], x['sk'] = tak2, gavl2, form, None
    x.pop('takakse', None)


def legg_paa_vegar(data):
    L = vegar_linjer()
    if not L:
        return data
    P, ind = palett(), indeks(data['bygg'])
    siste = {}
    for r in L:                       # nyeste per (id, felt) vinner; rekkefølgen i fila er tidsrekkefølgen
        siste[(r['id'], r['felt'])] = r
    for (id_, felt), r in siste.items():
        if id_ not in ind:
            continue
        x = data['bygg'][ind[id_]]
        merke = f"Vegar {r.get('dato', '')}: {r.get('tekst') or r['verdi']}"
        if felt in ('vegg', 'tak'):
            rgb, mat = vegar_farge(felt, r['verdi'], P)
            x[felt] = rgb
            x[felt + '_kilde'] = merke
            if felt == 'vegg':
                x['farge_kilde'] = merke
                if mat in MATERIAL_FLAGG:
                    for f in MATERIAL_FLAGG.values():
                        x.pop(f, None)
                    x.pop('vegg_tegl', None)
                    x[MATERIAL_FLAGG[mat]] = 1
        elif felt == 'takform':
            vegar_takform(x, TAKFORM_ORD[str(r['verdi']).lower()])
            x['takform_kilde'] = merke
        elif felt == 'trapp':
            if str(r['verdi']).lower() in ('bort', 'ingen'):
                x['trapper'] = []
        else:
            raise SystemExit(f"vegar.json: ukjent felt «{felt}» ({id_})")
        x.setdefault('vegar_rettet', [])
        if merke not in x['vegar_rettet']:
            x['vegar_rettet'].append(merke)
    return data


# ---- kartet bygges bare fra arkene (PAG-1738 ferdig-kriteriet, CEO 22.11 02:55 pkt. 3) ----
# Hvert hus i registeret uten godkjent husark tegnes fra arkets «tegning» (kilder/husark/<id>.json), ikke fra modellen og
# rettelsene. Tegningen skrives av verktoy/husregister_ark.py --tegning: kjeden over (modell, rettelser, kildene, utfyllingen
# tatt ut) er da bare råmateriale som leses inn i arket én gang, med klasse og kilde per felt fra registeret, og felt uten kilde
# merket «ukjent». En endring i modellen eller rettelsene slår ikke ut i kartet før huset er lest inn i arket på nytt.
# Godkjente ark (legg_paa_husark) og husene i Vegars dom (legg_paa_dom) har sin egen vei. Et registerhus uten tegning i arket
# stopper byggingen. FRA_ARK = False gir kjeden uten arkene (det --tegning leser fra, og måling før/etter).
FRA_ARK = os.environ.get('HUSREGISTER_FRA_ARK', '1') != '0'


def bygg_fra_arkene(data):
    import husregister as HR
    alle_ark, god, dom = husark_alle(), husark_ark(), dom_hus()
    U = utfylling_v39() if UTFYLLING else {}
    LIG = ligner()
    ind = indeks(data['bygg'])
    mangler = []
    inn = husark_inn()    # omriss lagt inn i et godkjent ark (deler[].type inn): skjult, tegnes ikke fra sitt eget ark
    for x in HR.registerhus(data):
        id_ = x['id']
        if id_ in god or id_ in dom:
            continue
        if id_ in inn:
            data['bygg'][ind[id_]].update(skjul=1, innlagt_i=inn[id_], vind=[], piper=[])
            continue
        T = (alle_ark.get(id_) or {}).get('tegning') or {}
        if not T.get('bygg'):
            mangler.append(id_)
            continue
        data['bygg'][ind[id_]] = json.loads(json.dumps(T['bygg']))
        legg_paa_tillegg(data['bygg'][ind[id_]], alle_ark.get(id_) or {})
        legg_paa_utfylling(data['bygg'][ind[id_]], U.get(id_))
        LA = ligner_fordel(data['bygg'][ind[id_]], T.get('deler'), alle_ark[id_]) if id_ in LIG else {}
        if id_ in LIG:
            legg_paa_ligner(data['bygg'][ind[id_]], LA[id_])
        # delene i tegningen (PAG-1970, omriss_dom fra DOM/DTM skrevet inn med husregister_ark.py --tegning): egne bygg «<id>~<n>»
        UD = utfylling_deler(T['bygg'], T.get('deler'), U.get(id_))     # PAG-1976: utfyllingen følger veggen inn i delen
        for y in T.get('deler') or []:
            y = json.loads(json.dumps(y))
            if UD.get(y['id']):
                y['vind'] = list(y.get('vind') or []) + UD[y['id']]
            if (LA.get(y['id']) or {}).get('fasader'):
                legg_paa_ligner(y, LA[y['id']])
            data['bygg'].append(y)
    if mangler:
        raise SystemExit(f"{len(mangler)} hus i registeret har ingen tegning i arket ({', '.join(mangler[:6])}"
                         f"{' …' if len(mangler) > 6 else ''}). Kartet tegnes bare fra arkene: "
                         "python3 verktoy/husregister_ark.py --tegning <id …>")
    return data


# Tillegg i et ark som ikke er godkjent (PAG-1789, Krutthuset): ting Vegar har sagt finnes ved huset, som kartet ikke har fra
# tegningen. «tillegg» i arket: {ramper: [{x, y, n, b, z, lengde, farge}] (samme form som husarkets rampe, src/07), geiter: tekst til
# kortet, kilde}. Tegningen røres ikke (den skrives på nytt av husregister_ark.py --tegning); tillegget legges oppå når kartet bygges.
TILLEGG_FELT = ('ramper', 'geiter', 'vind', 'vegg', 'farge_kilde',   # vind/vegg/farge_kilde: geitehuset pb-30 (Vegars rettelse 23.11 00:42)
                'tak')            # tak (PAG-1977): takfargen lest i foto/skråfoto på et hus som ikke er godkjent (Marketenteriet)


# ---- utfylling-v39 (midlertidig) (PAG-1831, Vegar 24.11 06:27, valg A) ----
# Hus uten godkjent husark får vinduene, dørene og portene v39 (d6cd102, /prove 19.11) tegnet, der dagens tegning ikke har dem:
# blanke_vegger.py, vindusrytmen fra kvartaltegningene, SV-auto og rettelsene slik de sto i v39, festet til dagens vegger. Det
# er gjettet, og det står slik: kilder/husregister/utfylling-v39.json (laget av verktoy/utfylling_v39.py), klasse utfylling og
# kilde «utfylling-v39 (midlertidig)» per element i registeret. Laget legges bare på hus som tegnes fra arkets tegning
# (bygg_fra_arkene). Et godkjent husark eller Vegars dom går en annen vei, så utfyllingen forsvinner for huset den dagen arket
# godkjennes, uten kodeendring. Regel 52 er rød hvis et godkjent hus tegner utfylling. HUSREGISTER_UTFYLLING=0 gir kartet uten.
UTFYLLING = os.environ.get('HUSREGISTER_UTFYLLING', '1') != '0'
UTFYLLING_KILDE = 'utfylling-v39 (midlertidig)'


def utfylling_v39():
    """{id: {vind: [...], opphav: [...]}} fra kilder/husregister/utfylling-v39.json (tom når fila mangler)."""
    sti = os.path.join(ROT, 'kilder', 'husregister', 'utfylling-v39.json')
    return json.load(open(sti, encoding='utf8')).get('hus', {}) if os.path.exists(sti) else {}


# ---- utfylling-v39 på godkjente hus, vegg for vegg (PAG-1831, Fable-mottak 24.11 07:20, regel 44) ----
# Et godkjent husark sier at fasadene som ble lest er riktige, ikke at vegger ingen har lest er blanke. En fri vegg (≥ 3 m) som
# arket ikke har en lesning for (ingen fasade i arket ligger langs den), får utfylling-v39 på den veggen, merket «utfylling-v39
# (midlertidig, vegg uten lesning)» (kilder/husregister/utfylling-v39.json, nøkkelen godkjent_ulest; verktoy/utfylling_v39.py).
# Vegger arket leser røres ikke. Hvert element sjekkes mot arket ved hver bygging, med samme mål som behold_ulest: det tegnes
# bare når det står mer enn 0,6 m fra alle fasadene arket leser (lest_u). Leser arket veggen senere, forsvinner utfyllingen der
# uten kodeendring.
UTFYLLING_KILDE_ULEST = 'utfylling-v39 (midlertidig, vegg uten lesning)'


def utfylling_ulest():
    """{id: {vind, opphav, vegger}} for godkjente hus (vegger uten lesning), fra kilder/husregister/utfylling-v39.json."""
    sti = os.path.join(ROT, 'kilder', 'husregister', 'utfylling-v39.json')
    return json.load(open(sti, encoding='utf8')).get('godkjent_ulest', {}) if os.path.exists(sti) else {}


def _ikke_maalt(F):
    """lest_u: [] på en fasade = sett, ikke målt (PAG-1987, GEOMETRI 10 kodehull 4: Salamandergården N er sett hvitpusset i
    skråfoto, men åpningene kan ikke måles). Fasaden kan ha farge (vegg, listverk, bånd), men ingen del av veggen er lest, så
    modellens elementer der står (behold_ulest), og fasaden gir ingen fot-grunn. Uten feltet (eller lest_u = [u0, u1]) som før."""
    return isinstance(F.get('lest_u'), list) and len(F['lest_u']) == 0


def lest_linjer(a):
    """Strekningene arket leser: [((x0, y0), (x1, y1), (nx, ny), fasadenavn)] (lest_u, ellers hele fasaden)."""
    ut = []
    for F in a.get('fasader') or []:
        if _ikke_maalt(F):
            continue
        (ax, ay), (ex, ey), (nx, ny), L_ = _fasade_ramme(F)
        u0, u1 = F.get('lest_u') or (0.0, L_)
        ut.append(((ax + ex * u0, ay + ey * u0), (ax + ex * u1, ay + ey * u1), (nx, ny), F.get('navn')))
    return ut


def ulest(v, LL, grense=0.6):
    """True når elementet står mer enn grense m fra alle strekningene arket leser (samme mål som behold_ulest)."""
    for (x0, y0), (x1, y1), _, _ in LL:
        dx, dy = x1 - x0, y1 - y0; L2 = dx * dx + dy * dy
        t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((v[0] - x0) * dx + (v[1] - y0) * dy) / L2))
        if math.hypot(v[0] - x0 - t * dx, v[1] - y0 - t * dy) <= grense:
            return False
    return True


def utfylling_ulest_for(id_, a, U=None):
    """(vind, opphav) av utfyllingen som tegnes på et godkjent hus nå: bare elementene som står på vegger arket ikke leser."""
    u = (utfylling_ulest() if U is None else U).get(id_) or {}
    LL = lest_linjer(a)
    par = [(v, o) for v, o in zip(u.get('vind') or [], u.get('opphav') or []) if ulest(v, LL)]
    return [json.loads(json.dumps(v)) for v, _ in par], [o for _, o in par]


def legg_paa_utfylling_ulest(data):
    U = utfylling_ulest()
    if not U:
        return data
    god, dom, ind = husark_ark(), dom_hus(), indeks(data['bygg'])
    for id_ in U:
        if id_ not in god or id_ in dom or id_ not in ind:
            continue
        vs, _ = utfylling_ulest_for(id_, god[id_], U)
        if vs:
            x = data['bygg'][ind[id_]]
            x['vind'] = list(x.get('vind') or []) + vs
    return data


def legg_paa_utfylling(x, u):
    if u and u.get('vind'):
        v = json.loads(json.dumps(u['vind']))
        G = x.get('geometri_dom')
        if G:
            # omrisset er tegnet etter DOM/DTM (PAG-1970): utfyllingen følger flyttingen, og bare det som står på en vegg i
            # hovedkroppen tegnes (veggene som er flyttet eller nye, er «ikke sett» i tegningen; ingen vinduer gjettes der)
            from shapely.geometry import Polygon, Point
            dx, dy = G.get('flytt') or (0.0, 0.0)
            v = [[round(w[0] + dx, 2), round(w[1] + dy, 2)] + w[2:] for w in v]
            E = Polygon(x['p']).buffer(0).exterior
            v = [w for w in v if E.distance(Point(w[0], w[1])) <= 0.3]
        if x.get('hoyde_kilde'):
            # høyden er lest (tillegg.hoyde, PAG-1892): utfyllingsvinduer med midten over takfoten har ingen vegg å stå i
            v = [w for w in v if w[9] != 0 or w[2] <= x['h'] - 0.1]
        x['vind'] = list(x.get('vind') or []) + v
    return x


def utfylling_deler(x, deler, u):
    """utfylling-v39 som står på en vegg som nå er en del av huset (PAG-1976 GEOMETRI 3). Bare når tegningen er skrevet med
    geometri_kutt (x.geometri_dom.utfylling_deler): elementene som ikke står ≤ 0,3 m fra hovedkroppens vegger (legg_paa_utfylling),
    men ≤ 0,3 m fra en dels vegg og med toppen minst 0,1 m under delens takfot, tegnes på delen. Ellers mister en lest, men ikke
    godkjent vegg som er blitt en del, alle elementene sine. {del-id: [vind, …]}."""
    G = x.get('geometri_dom') or {}
    if not (u and u.get('vind') and deler and G.get('utfylling_deler')):
        return {}
    from shapely.geometry import Polygon, Point
    dx, dy = G.get('flytt') or (0.0, 0.0)
    E0 = Polygon(x['p']).buffer(0).exterior
    ED = [(y, Polygon(y['p']).buffer(0).exterior) for y in deler if y.get('p')]
    ut = {}
    for w in json.loads(json.dumps(u['vind'])):
        w = [round(w[0] + dx, 2), round(w[1] + dy, 2)] + w[2:]
        pt = Point(w[0], w[1])
        if E0.distance(pt) <= 0.3:
            continue
        best = min(((E.distance(pt), y) for y, E in ED), key=lambda q: q[0], default=None)
        if best and best[0] <= 0.3 and w[2] + w[8] / 2 <= float(best[1]['h']) - 0.1:
            ut.setdefault(best[1]['id'], []).append(w)
    return ut


# ---- LIGNER (ligner-16122026, Vegar 16.12: «Det holder med at folk kjenner igjen huset», regel A6) ----
# Et ark som ikke er godkjent, men har leste fasader mot gate/plass og ingen hard stopp, tegnes på `ligner` (kilder/husark-ligner.json,
# skrevet av verktoy/ligner.py; godkjent.ja i arket røres ikke). Bare de LESTE fasadene hentes fra arket: vinduer, dører, porter og
# trapper (+ trapp under dør over 0,12 m, HUSOPPSKRIFT 4). Geometrien (omriss, høyde, tak, takendene) er kartets. Hver lest fasade
# legges på kartets vegg med samme normal; u skaleres til kartets vegglengde (avviket er under 1,5 m og 15 %, ellers holdes huset).
# Kartets elementer på en lest strekning (≤ 0,6 m, som behold_ulest) tas ut; usette vegger beholder tegning + utfylling-v39.
LIGNER_FIL = os.path.join(ROT, 'kilder', 'husark-ligner.json')
LIGNER = os.environ.get('LIGNER', '1') != '0'
LIGNER_VINKEL = 20.0      # grader mellom fasadens og veggens normal
LIGNER_AVSTAND = 1.5      # m fra fasadens midtpunkt til veggens linje


def ligner():
    """{id: {ja, regel, grunn, dato}} for husene som tegnes på ligner (bare ja)."""
    if not (LIGNER and os.path.exists(LIGNER_FIL)):
        return {}
    return {k: v for k, v in (json.load(open(LIGNER_FIL, encoding='utf8')).get('hus') or {}).items() if v.get('ja')}


def _vegger(p, grense=5.0):
    """Kartets vegger: omrissets kanter med nabokanter som står under `grense` grader på hverandre slått sammen. [(A, B)]."""
    n = len(p)
    if n < 3:
        return []
    kanter = [(tuple(p[i]), tuple(p[(i + 1) % n])) for i in range(n)]
    kanter = [k for k in kanter if math.hypot(k[1][0] - k[0][0], k[1][1] - k[0][1]) > 0.05]
    retn = lambda k: math.atan2(k[1][1] - k[0][1], k[1][0] - k[0][0])
    def samme(k1, k2):
        d = abs((retn(k1) - retn(k2) + math.pi) % (2 * math.pi) - math.pi)
        return math.degrees(d) < grense
    # start på en kant som ikke fortsetter den forrige
    s = next((i for i in range(len(kanter)) if not samme(kanter[i - 1], kanter[i])), 0)
    kanter = kanter[s:] + kanter[:s]
    ut = []
    for k in kanter:
        if ut and samme((ut[-1][0], ut[-1][1]), k):
            ut[-1] = (ut[-1][0], k[1])
        else:
            ut.append(k)
    return ut


def _flytt_F(F, dx, dy):
    if not (dx or dy):
        return F
    F = dict(F)
    F['venstre'] = [F['venstre'][0] + dx, F['venstre'][1] + dy]; F['hoyre'] = [F['hoyre'][0] + dx, F['hoyre'][1] + dy]
    return F


def ligner_fasader(xb, a):
    """Arkets leste fasader lagt på kartets vegger: [{F (arkets), M (fasaden på kartets vegg), s (skala), L_ark, L_kart, avvik}]
    og [(fasadenavn, grunn)] for fasader uten vegg. xb = bygget slik tegningen gir det (omriss etter geometri_dom)."""
    G = xb.get('geometri_dom')
    dx, dy = (G.get('flytt') if isinstance(G, dict) else None) or (0.0, 0.0)
    V = _vegger(xb.get('p') or [])
    ok, feil = [], []
    for F0 in a.get('fasader') or []:
        if _ikke_maalt(F0) or not F0.get('venstre') or not F0.get('hoyre'):
            continue
        F = _flytt_F(F0, dx, dy)
        if F0.get('_paa'):                  # fasaden er alt lagt på sin vegg (ligner_fordel)
            avvik, L_ark, L_kart = F0['_paa']
            ok.append(dict(F=F0, M=F, s=1.0, L_ark=L_ark, L_kart=L_kart, avvik=avvik))
            continue
        (ax, ay), (ex, ey), (nx, ny), L = _fasade_ramme(F)
        mx, my = ax + ex * L / 2, ay + ey * L / 2
        best = None
        for A, B in V:
            wx, wy = B[0] - A[0], B[1] - A[1]; Lw = math.hypot(wx, wy)
            if Lw < 0.5:
                continue
            wex, wey = wx / Lw, wy / Lw
            # veggens utover-normal: omrisset kan gå begge veier rundt, så normalen tas mot fasadens og retningen snus etter den
            if wex * ex + wey * ey < 0:
                A, B = B, A; wex, wey = -wex, -wey
            if math.degrees(math.acos(max(-1.0, min(1.0, wex * ex + wey * ey)))) > LIGNER_VINKEL:
                continue
            d = abs((mx - A[0]) * wey - (my - A[1]) * wex)
            t = (mx - A[0]) * wex + (my - A[1]) * wey
            if d > LIGNER_AVSTAND or t < -0.5 or t > Lw + 0.5:
                continue
            if best is None or d < best[0]:
                best = (d, A, B, Lw)
        if best is None:
            feil.append((F0.get('navn'), 'ingen vegg i kartet langs fasaden'))
            continue
        _, A, B, Lw = best
        M = dict(F0, venstre=[round(A[0], 3), round(A[1], 3)], hoyre=[round(B[0], 3), round(B[1], 3)])
        s = Lw / L
        if F0.get('lest_u'):
            M['lest_u'] = [round(u * s, 3) for u in F0['lest_u']]
        M['elementer'] = [dict(e, u=round(e['u'] * s, 3)) if 'u' in e else e for e in F0.get('elementer') or []]
        ok.append(dict(F=F0, M=M, s=s, L_ark=round(L, 2), L_kart=round(Lw, 2), avvik=round(abs(Lw - L), 2)))
    return ok, feil


# ---- sammensatte hus (fredag-2, 18.12): fasaden står på den kroppen veggen hører til ----
# Et hus med deler i tegningen er flere bygg (hovedkroppen og «<id>~<n>»). En lest fasade kan stå på en del, eller gå over flere
# kropper i samme liv. Den deles da der kroppene møtes, og hvert element følger veggen det står på.
def _frie_vegger(xb, andre):
    """Veggene i xb som ikke står inne i en annen kropp i huset: [(A, B, n)], n = normalen ut."""
    from shapely.geometry import LineString, Point, Polygon
    from shapely.ops import unary_union
    P = Polygon(xb['p']).buffer(0); O = unary_union([Polygon(y['p']).buffer(0.02) for y in andre]) if andre else Polygon()
    ut = []
    for A, B in _vegger(xb.get('p') or []):
        L = math.hypot(B[0] - A[0], B[1] - A[1])
        if L < 0.5:
            continue
        n = ((B[1] - A[1]) / L, -(B[0] - A[0]) / L)
        if P.contains(Point((A[0] + B[0]) / 2 + n[0] * 0.1, (A[1] + B[1]) / 2 + n[1] * 0.1)):
            n = (-n[0], -n[1])
        S = LineString([(q[0] + n[0] * 0.15, q[1] + n[1] * 0.15) for q in (A, B)]).difference(O)
        for s in getattr(S, 'geoms', [S]):
            if s.length >= 0.5:
                a, b = s.coords[0], s.coords[-1]
                ut.append(((a[0] - n[0] * 0.15, a[1] - n[1] * 0.15), (b[0] - n[0] * 0.15, b[1] - n[1] * 0.15), n))
    return ut


def ligner_fordel(x, deler, a):
    """{bygg-id: arket med fasadene som hører til den kroppen}. Uten deler: arket som det er. En fasade blir på hovedkroppen når
    veggen der passer like godt (avstand + lengdeavvik) som veggene på delene."""
    if not deler:
        return {x['id']: a}
    G = x.get('geometri_dom'); dx, dy = (G.get('flytt') if isinstance(G, dict) else None) or (0.0, 0.0)
    kropper = [x] + list(deler)
    V = [(k['id'], A, B, n) for k in kropper for A, B, n in _frie_vegger(k, [y for y in kropper if y is not k])]
    ut = {k['id']: [] for k in kropper}
    for F0 in a.get('fasader') or []:
        if _ikke_maalt(F0) or not F0.get('venstre') or not F0.get('hoyre'):
            ut[x['id']].append(F0); continue
        F = _flytt_F(F0, dx, dy)
        (ax, ay), (ex, ey), (nx, ny), L = _fasade_ramme(F)
        u_ = lambda q: (q[0] - ax) * ex + (q[1] - ay) * ey
        kand = []
        for id_, A, B, n in V:
            if math.degrees(math.acos(max(-1.0, min(1.0, n[0] * nx + n[1] * ny)))) > LIGNER_VINKEL:
                continue
            A, B = sorted((A, B), key=u_); u0, u1 = u_(A), u_(B)
            d = abs(((A[0] + B[0]) / 2 - ax) * nx + ((A[1] + B[1]) / 2 - ay) * ny)
            if d <= LIGNER_AVSTAND and min(u1, L) - max(u0, 0.0) >= 0.5 * min(u1 - u0, L):
                kand.append((d, u0, u1, id_, A, B))
        valgt = []
        for k in sorted(kand, key=lambda k: k[0] - 0.01 * (k[2] - k[1])):
            if all(min(k[2], v[2]) - max(k[1], v[1]) <= 0.3 for v in valgt):
                valgt.append(k)
        if not valgt:
            ut[x['id']].append(F0); continue
        valgt.sort(key=lambda k: k[1])
        t0, t1 = valgt[0][1], valgt[-1][2]
        if len(valgt) > 1:        # veggen går videre forbi fasadens ende (et omriss lagt inn på hjørnet): fasaden strekkes ikke
            t0, t1 = (0.0 if t0 < -LIGNER_AVSTAND else t0), (L if t1 > L + LIGNER_AVSTAND else t1)
        hull = sum(max(0.0, w[1] - v[2]) for v, w in zip(valgt, valgt[1:]))
        avvik = round(abs(t1 - t0 - L) + hull, 2)
        gml, _ = ligner_fasader(x, {'fasader': [F0]})
        if gml:
            (gx, gy), _, _, _ = _fasade_ramme(gml[0]['M'])
            if abs((gx - ax) * nx + (gy - ay) * ny) + gml[0]['avvik'] <= valgt[0][0] + avvik + 0.3:
                ut[x['id']].append(F0); continue
        s = (t1 - t0) / L
        for j, (d, u0, u1, id_, A, B) in enumerate(valgt):
            lo = -1e9 if j == 0 else (valgt[j - 1][2] + u0) / 2
            hi = 1e9 if j == len(valgt) - 1 else (u1 + valgt[j + 1][1]) / 2
            sx, sy = (dx, dy) if id_ == x['id'] else (0.0, 0.0)          # ligner_fasader flytter hovedkroppens fasader selv
            F1 = dict(F0, venstre=[round(A[0] - sx, 3), round(A[1] - sy, 3)], hoyre=[round(B[0] - sx, 3), round(B[1] - sy, 3)],
                      _paa=[avvik, round(L, 2), round(t1 - t0, 2)])
            F1['elementer'] = [dict(e, u=round(t0 + e['u'] * s - u0, 3)) for e in F0.get('elementer') or []
                               if 'u' in e and lo <= t0 + e['u'] * s < hi]
            if F0.get('lest_u'):
                l0, l1 = (min(max(t0 + q * s - u0, 0.0), u1 - u0) for q in F0['lest_u'])
                if l1 - l0 < 0.1:
                    continue
                F1['lest_u'] = [round(l0, 3), round(l1, 3)]
            ut[id_].append(F1)
    return {i: dict(a, fasader=Fs) for i, Fs in ut.items()}


LIGNER_FORMER_UT = ('ark', 'felt', 'rampe', 'markise', 'kafebord')   # geometri og tilbehør: ikke del av ligner


def ligner_elementer(xb, a):
    """(vind, trapper, fasade_grunn, LL) for et ligner-hus: arkets elementer på kartets vegger, rettet (_ligner_rett), og strekningene."""
    vind, trapper, fg, LL = ligner_raa(xb, a)
    vind, trapper, _ = _ligner_rett(xb, vind, trapper, LL)
    return vind, trapper, fg, LL


def ligner_raa(xb, a):
    """Som ligner_elementer, men slik arket leser dem (før rettingene per element)."""
    ok, _ = ligner_fasader(xb, a)
    H = a.get('hus') or {}
    vind, trapper, fg, LL = [], [], [], []
    for r in ok:
        M = r['M']
        (ax, ay), (ex, ey), (nx, ny), L_ = _fasade_ramme(M)
        u0, u1 = M.get('lest_u') or (0.0, L_)
        LL.append(((ax + ex * u0, ay + ey * u0), (ax + ex * u1, ay + ey * u1), (nx, ny), M.get('navn')))
        if (M.get('z_over') or ('fot' if H.get('fot') is not None else 'bakken')) == 'bakken':
            fg.append([round(ax + ex * u0, 2), round(ay + ey * u0, 2), round(ax + ex * u1, 2), round(ay + ey * u1, 2), round(nx, 4), round(ny, 4)])
        for e in M['elementer']:
            if e.get('form') in LIGNER_FORMER_UT or er_fasadefelt(e) or (e.get('form') in ('lykt', 'skodde') and e.get('ut')):
                continue
            px, py = ax + ex * e['u'], ay + ey * e['u']
            if e['form'] == 'trapp':
                so = H.get('sokkel') or {}
                sf = so.get('farge', [150, 146, 140]) if e.get('farge') == 'sokkel' else e.get('farge', [150, 146, 140])
                th_ = e.get('z') or 0
                if th_ <= 0:
                    dorer = [d for d in M['elementer'] if d.get('form') in ('dor', 'port') and d.get('z', 0) > 0
                             and abs(d['u'] - e['u']) <= max(d.get('b', 0), e['b']) / 2]
                    if not dorer:
                        continue
                    th_ = min(dorer, key=lambda d: abs(d['u'] - e['u']))['z']
                trapper.append(dict(x=round(px, 2), y=round(py, 2), n=[round(nx, 4), round(ny, 4)], b=e['b'], h=th_, dyp=e.get('dyp', 0.3),
                                    trinn=e.get('trinn'), farge=sf, skygge=so.get('skygge') if e.get('farge') == 'sokkel' else None,
                                    stein=e.get('farge') == 'sokkel' and so.get('type') == 'naturstein', rekkverk=e.get('rekkverk')))
                continue
            try:
                v = husark_element_vektor(M, e)
            except (KeyError, SystemExit):
                v = None
            if v:
                if e.get('ut'):
                    v[0], v[1] = round(v[0] + nx * float(e['ut']), 2), round(v[1] + ny * float(e['ut']), 2)
                vind.append(v)
    # trapp under dør (HUSOPPSKRIFT 4): alltid på ligner-hus
    trapper += _trapp_under_dor({'fasader': [r['M'] for r in ok]}, H, trapper)
    return vind, trapper, fg, LL


# ---- RETTINGER PER ELEMENT (fredag-1, 18.12): kontrollen retter elementet, den holder ikke huset ----
# 1. Over kartets vegg (takfoten; i gavl: takflaten; i en fløyfront: spissen): under 0,3 m for høyt -> overkanten senkes (kildene
#    uenige under 0,3 m, HUSOPPSKRIFT 4). I en gavl flyttes åpningen først inn under takflaten. Ellers tas åpningen ut.
# 2. For nær et hjørne (regel 04: halv bredde + 0,3 m) eller oppå et annet lest element (regel 48, over 5 %): elementet flyttes til
#    nærmeste ledige plass på veggen. Får et vindu ikke plass innen 1,5 m, tas vinduet ut. En dør eller port tas aldri ut av den
#    grunn: får den ikke plass, står den der den er lest (en garasjeport fyller veggen).
# Trappa følger døra si. Hvert element får en linje i loggen: (elementet, hva, grunn).
LIGNER_KUTT, LIGNER_FLYTT = 0.3, 1.5


def _ligner_tak(x):
    """Huset med taket slik kartet tegner det til slutt (takakse og takendene fra høydemodellen kommer etter arkene i alle())."""
    import sys
    if os.path.join(ROT, 'verktoy') not in sys.path:
        sys.path.insert(0, os.path.join(ROT, 'verktoy'))
    import takakse
    return legg_paa_tak_dom(takakse.rett_alle({'bygg': [json.loads(json.dumps(x))]}))['bygg'][0]


def _ligner_topp(y, px, py, nx, ny):
    """Høyeste overkant en åpning kan ha i punktet på veggen: takfoten, takflaten over en gavl, eller spissen i en fløyfront."""
    t = tak_t(y, px - nx * 0.15, py - ny * 0.15) or 0.0
    topp = y['h'] + t * (y.get('th') or 0.82)
    for F in y.get('frontispiser') or []:
        (x0, y0), (x1, y1), n = F['a'], F['b'], F['n']
        L = math.hypot(x1 - x0, y1 - y0) or 1.0
        s = ((px - x0) * (x1 - x0) + (py - y0) * (y1 - y0)) / L
        if 0 <= s <= L and abs((px - x0) * n[0] + (py - y0) * n[1]) < 0.3 and nx * n[0] + ny * n[1] > 0.9:
            topp = max(topp, F['z0'] + F['vegg_h'] + F['reis'] * (1 - abs(2 * s / L - 1)))
    return topp + 0.05


def _hjorne_ok(p, px, py, b):
    """Regel 04: halv bredde + 0,3 m til enden av nærmeste kant i omrisset."""
    best = None
    for i in range(len(p)):
        (x0, y0), (x1, y1) = p[i][:2], p[(i + 1) % len(p)][:2]
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 1e-6:
            continue
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        t = (px - x0) * ux + (py - y0) * uy; d = abs((px - x0) * uy - (py - y0) * ux)
        if 0 <= t <= L and (best is None or d < best[0]):
            best = (d, t, L)
    return not best or best[0] >= 1.0 or min(best[1], best[2] - best[1]) >= b / 2 + 0.3


def _oppaa(v, w):
    """Overlapp mellom to elementer på samme vegg som andel av det minste (samme mål som regel 48)."""
    if v[5] * w[5] + v[6] * w[6] < 0.9:
        return 0.0
    dx, dy = w[0] - v[0], w[1] - v[1]
    if abs(dx * v[5] + dy * v[6]) > 0.6:
        return 0.0
    la = dx * v[3] + dy * v[4]
    ox = min(v[7] / 2, la + w[7] / 2) - max(-v[7] / 2, la - w[7] / 2)
    oz = min(v[2] + v[8] / 2, w[2] + w[8] / 2) - max(v[2] - v[8] / 2, w[2] - w[8] / 2)
    return 0.0 if ox <= 0 or oz <= 0 else ox * oz / max(1e-6, min(v[7] * v[8], w[7] * w[8]))


def _ligner_rett(xb, vind, trapper, LL):
    """(vind, trapper, logg) etter rettingene over. logg = [(element slik arket leser det, 'tatt ut'|'flyttet'|'senket'|'står', grunn)]."""
    y = _ligner_tak(xb)
    eier = []                                         # trappa hører til nærmeste dør/port foran seg
    for t in trapper:
        k = [(math.hypot(v[0] - t['x'], v[1] - t['y']), i) for i, v in enumerate(vind) if er_inngang(v)]
        k = min(k, default=None)
        eier.append(k[1] if k and k[0] <= max(vind[k[1]][7], t['b']) / 2 + 0.1 else None)
    ut = [list(v) for v in vind]; logg = []
    flytt = lambda v, d: [round(v[0] + v[3] * d, 2), round(v[1] + v[4] * d, 2)] + list(v[2:])
    topp = lambda v: _ligner_topp(y, v[0], v[1], v[5], v[6])
    steg = [s * k * 0.05 for k in range(1, 400) for s in (1, -1)]
    def paa(v, i):
        (x0, y0), (x1, y1), _, _ = LL[i]
        L2 = (x1 - x0) ** 2 + (y1 - y0) ** 2 or 1.0
        return 0 <= ((v[0] - x0) * (x1 - x0) + (v[1] - y0) * (y1 - y0)) / L2 <= 1
    for i, v in enumerate(vind):
        if v[9] == 3:
            continue
        over = v[2] + v[8] / 2 - topp(v)
        if over <= 0.0:
            continue
        s = _ligner_strekning(v, LL)
        hel = lambda w: all(w[2] + w[8] / 2 <= topp(flytt(w, d)) for d in (-w[7] / 2, w[7] / 2))
        ny = None
        if topp(v) > y['h'] + 0.3:                    # gavl
            ny = next((flytt(v, d) for d in steg if abs(d) <= LIGNER_FLYTT and paa(flytt(v, d), s) and hel(flytt(v, d))
                       and _hjorne_ok(xb['p'], *flytt(v, d)[:2], v[7])
                       and not any(q and j != i and _oppaa(flytt(v, d), q) for j, q in enumerate(ut))), None)
        if ny:
            ut[i] = ny; logg.append((v, 'flyttet', 'inn under taket i gavlen'))
        elif over <= LIGNER_KUTT:
            h = round(v[8] - over, 2)
            ut[i] = list(v[:2]) + [round(v[2] - v[8] / 2 + h / 2, 2)] + list(v[3:8]) + [h] + list(v[9:])
            logg.append((v, 'senket', f"overkanten {over:.2f} m over kartets vegg"))
        else:
            ut[i] = None; logg.append((v, 'tatt ut', f"overkant {v[2] + v[8] / 2:.2f} m, kartets vegg slutter på {topp(v) - 0.05:.2f} m"))
    # dører og porter først, så viker vinduene
    for i in sorted(range(len(ut)), key=lambda i: (not er_inngang(ut[i] or vind[i]), i)):
        v = ut[i]
        if v is None:
            continue
        inn = er_inngang(v); s = _ligner_strekning(v, LL)
        hj = not _hjorne_ok(xb['p'], v[0], v[1], v[7])
        opp = not inn and any(q and j != i and _oppaa(v, q) > 0.05 for j, q in enumerate(ut))
        if not hj and not opp:
            continue
        grunn = 'for nær hjørnet' if hj else 'oppå et annet lest element'
        def ledig(w, alle):
            return (paa(w, s) and _hjorne_ok(xb['p'], w[0], w[1], w[7]) and (w[9] == 3 or w[2] + w[8] / 2 <= topp(w) + 1e-6)
                    and not any(q and j != i and (alle or er_inngang(q)) and _oppaa(w, q) for j, q in enumerate(ut)))
        ny = next((flytt(v, d) for alle in ((True, False) if inn else (True,)) for d in steg
                   if (inn or abs(d) <= LIGNER_FLYTT) and ledig(flytt(v, d), alle)), None)
        if ny:
            ut[i] = ny; logg.append((vind[i], 'flyttet', grunn))
        elif inn:
            logg.append((vind[i], 'står', grunn + ', ingen ledig plass på veggen'))
        else:
            ut[i] = None; logg.append((vind[i], 'tatt ut', grunn + ', ingen ledig plass på veggen'))
    tr = []
    for t, e in zip(trapper, eier):
        if e is None:
            tr.append(t)
        elif ut[e] is not None:
            dx, dy = ut[e][0] - vind[e][0], ut[e][1] - vind[e][1]
            tr.append(dict(t, x=round(t['x'] + dx, 2), y=round(t['y'] + dy, 2)) if dx or dy else t)
        else:
            logg.append((t, 'tatt ut', 'trappa til en dør som er tatt ut'))
    return [v for v in ut if v is not None], tr, logg


def ligner_logg(xb, a):
    """Loggen fra rettingene på huset (verktoy/ligner.py skriver den i lista, regel 52 teller etter den)."""
    vind, trapper, _, LL = ligner_raa(xb, a)
    return _ligner_rett(xb, vind, trapper, LL)[2]


def _ligner_behold_rad(gamle_v, nye_v, logg, LL):
    """Kartets egne vinduer på en lest vegg i høyden der en lest rad ble tatt ut (over takfoten): de står, ellers ble etasjen blank."""
    ut = []
    for v in gamle_v:
        i = _ligner_strekning(v, LL)
        if i is None or v[9] != 0:
            continue
        tatt = [w for w, hva, grunn in logg if hva == 'tatt ut' and isinstance(w, list) and _ligner_strekning(w, LL) == i
                and 'kartets vegg slutter' in grunn]
        her = [w for w in nye_v if _ligner_strekning(w, LL) == i]
        if tatt and v[2] > min(w[2] - w[8] / 2 for w in tatt) - 1.5 and \
                all(min(v[2] + v[8] / 2, w[2] + w[8] / 2) - max(v[2] - v[8] / 2, w[2] - w[8] / 2) <= 0.1 or w[9] != 0 for w in her) and \
                not any(_oppaa(v, w) > 0.05 for w in her):
            ut.append(v)
    return ut


def legg_paa_ligner(x, a):
    """Legger arkets leste fasader på et hus som tegnes fra tegningen (bygg_fra_arkene). Se LIGNER over."""
    vind, trapper, fg, LL = ligner_raa(x, a)
    vind, trapper, logg = _ligner_rett(x, vind, trapper, LL)
    if not LL:
        return x
    gamle_v = list(x.get('vind') or [])
    gamle_t = list(x.get('trapper') or []) if isinstance(x.get('trapper'), list) else []
    rad = _ligner_behold_rad(gamle_v, vind, logg, LL)
    x['vind'] = [w for w in gamle_v if ulest(w, LL)] + vind + rad
    tr = [t for t in gamle_t if ulest((t['x'], t['y']), LL)]
    # ligner-2 regel 2: en lest fasade tar aldri bort husets inngang (kartets dør/port med trapp står der arket ingen har)
    inn_v, inn_t = _ligner_behold_inngang(gamle_v, gamle_t, vind + rad, LL)
    x['vind'] += inn_v
    x['trapper'] = tr + trapper + inn_t
    if fg:
        x['fasade_grunn'] = [g for g in (x.get('fasade_grunn') or [])] + fg
    # ligner-2 regel 1: kartets veggfarge og takfarge står (arkets hus.vegg er lest i sol/skygge og treffer dårlig)
    x['ligner'] = dict(fil=f"kilder/husark/{a['id']}.json", vegger=[l[3] for l in LL], vind=len(vind), trapper=len(trapper))
    if inn_v:
        x['ligner']['inngang_beholdt'] = len(inn_v)
    if logg:
        x['ligner']['rettet'] = len(logg)
    if rad:
        x['ligner']['rad_beholdt'] = len(rad)
    return x


def er_inngang(v):
    """Dør eller port i elementvektoren (typ 2 = port; typ 1 med dør-/åpnings-/portmønster, ikke beslag, skodde, tettet)."""
    return len(v) > 11 and (int(v[9]) == 2 or (int(v[9]) == 1 and int(v[11]) in (1, 7, 8, 9, 15, 19)))


def _ligner_strekning(p, LL, grense=0.6):
    """Indeksen til den leste strekningen et punkt står på (≤ grense m), ellers None."""
    best = None
    for i, ((x0, y0), (x1, y1), _, _) in enumerate(LL):
        dx, dy = x1 - x0, y1 - y0; L2 = dx * dx + dy * dy
        t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((p[0] - x0) * dx + (p[1] - y0) * dy) / L2))
        d = math.hypot(p[0] - x0 - t * dx, p[1] - y0 - t * dy)
        if d <= grense and (best is None or d < best[0]):
            best = (d, i)
    return None if best is None else best[1]


def _ligner_behold_inngang(gamle_v, gamle_t, nye_v, LL):
    """Kartets dører/porter på en lest strekning der arket ingen dør/port har, med trappene sine. Kolliderer en med et lest
    element, flyttes den (med trappa) til nærmeste ledige plass på strekningen. Huset går aldri fra ≥ 1 dør til 0."""
    tatt = [v for v in gamle_v if er_inngang(v) and not ulest(v, LL)]
    if not tatt:
        return [], []
    har = {_ligner_strekning(v, LL) for v in nye_v if er_inngang(v)}
    har.discard(None)
    behold = [v for v in tatt if _ligner_strekning(v, LL) not in har]
    if not behold and not any(er_inngang(v) for v in nye_v) and not any(er_inngang(v) and ulest(v, LL) for v in gamle_v):
        behold = tatt
    ut_v, ut_t = [], []
    for v in behold:
        i = _ligner_strekning(v, LL)
        (x0, y0), (x1, y1), _, _ = LL[i]
        L = math.hypot(x1 - x0, y1 - y0) or 1.0
        ex, ey = (x1 - x0) / L, (y1 - y0) / L
        u = (v[0] - x0) * ex + (v[1] - y0) * ey
        b, h, zm = float(v[7]), float(v[8]), float(v[2])
        andre = [(((w[0] - x0) * ex + (w[1] - y0) * ey), float(w[7]), float(w[2]), float(w[8]))
                 for w in nye_v + ut_v if _ligner_strekning(w, LL) == i]
        def fri(uu):
            return all(abs(uu - wu) >= (b + wb) / 2 + 0.1 or abs(zm - wz) >= (h + wh) / 2 for wu, wb, wz, wh in andre)
        lo, hi = b / 2 + 0.3, L - b / 2 - 0.3          # regel 04: halv bredde + 0,3 m til hjørnet
        kand = [u] + [u + s * k * 0.05 for k in range(1, int(L / 0.05) + 2) for s in (1, -1)]
        nu = next((c for c in kand if lo <= c <= hi and fri(c)), None)
        if nu is None:
            # ingen ledig plass på veggen: har huset en annen dør/port, står den gamle ikke; ellers står den der den sto
            if any(er_inngang(q) for q in nye_v + ut_v) or any(er_inngang(q) and ulest(q, LL) for q in gamle_v):
                continue
            nu = u
        du = nu - u
        w = json.loads(json.dumps(v))
        w[0], w[1] = round(v[0] + ex * du, 2), round(v[1] + ey * du, 2)
        ut_v.append(w)
        for t in gamle_t:
            if math.hypot(t['x'] - v[0], t['y'] - v[1]) <= b / 2 + 0.6 and not ulest((t['x'], t['y']), LL):
                t2 = dict(t, x=round(t['x'] + ex * du, 2), y=round(t['y'] + ey * du, 2))
                if t2 not in ut_t:
                    ut_t.append(t2)
    return ut_v, ut_t


def legg_paa_tillegg(x, ark):
    T = ark.get('tillegg') or {}
    for k in TILLEGG_FELT:
        if T.get(k):
            x[k] = json.loads(json.dumps(T[k]))
    # listverk (PAG-1977): karm- og listverkfargen lest i foto ([r, g, b], som hus.listverk i et godkjent ark)
    if T.get('listverk'):
        x['karm_farge'] = _hex(T['listverk'])
    # sokkel (PAG-1977, Rådhusgt. 16): 1. etasje eller sokkel i annen farge enn veggen, {h (m over foten), farge, type, kilde};
    # samme felt som hus.sokkel i et godkjent ark (src/07 tegner den 3 cm ut fra veggen, fra bakken til h)
    if T.get('sokkel'):
        S = T['sokkel']
        if not (S.get('h') and S.get('farge')):
            raise SystemExit(f"tillegg.sokkel i {x.get('id')} krever h og farge")
        x['sokkel'] = {k: v for k, v in S.items() if k in ('h', 'type', 'farge', 'skygge')}
    Hd = T.get('hoyde')
    if Hd and Hd.get('takfot'):
        # høyden lest i foto/DOM på et hus som ikke er godkjent (PAG-1892, rev6: garasjen bnr-13418292 tegnes i én etasje som
        # fotoet, ikke med standardhøyden 6,0). tillegg.hoyde = {takfot, mone, kilde}: takfoten blir h, mønet skalerer tegningens
        # tak (th), pipene følger taket. Vinduer over den nye takfoten tas ut (de har ingen vegg å stå i)
        x['h'] = float(Hd['takfot'])
        if Hd.get('mone') and x.get('tak2'):
            tmax = max(q[2] for f in x['tak2'] for q in f) or 1.0
            x['th'] = round((float(Hd['mone']) - x['h']) / tmax, 3)
        if x.get('vind'):
            x['vind'] = [w for w in x['vind'] if w[9] != 0 or w[2] <= x['h'] + (tak_t(x, w[0] - w[5] * 0.4, w[1] - w[6] * 0.4) or 0) * (x.get('th') or 0.82) - 0.3]
        if x.get('piper'):
            x['piper'] = [[q[0], q[1], round(x['h'] + (tak_t(x, q[0], q[1]) or 0) * (x.get('th') or 0.82), 2)] + list(q[3:]) for q in x['piper']]
        x['hoyde_kilde'] = Hd.get('kilde') or 'arkets tillegg'
    return x


def legg_paa_dom(data):
    """Husene Vegar har godkjent i en dom står slik han godkjente dem (OPPGAVE4, Vegar 09.11: nr 2, 9, 12 og 13 er «Korrekt»
    og skal ikke røres; verktoy/rett/del_a_frys.json, kontrollert av verktoy/rett/dom_sjekk.py). Overgangen til husregisteret
    (PAG-1738 steg 2, 0d51fe0) tok ut elementer kjeden hadde fylt inn på dem, og endret dermed hus Vegar hadde godkjent.
    Dommen er kilden: huset legges inn slik det sto, byte for byte, som et godkjent husark."""
    ind = indeks(data['bygg'])
    for id_, ref in dom_hus().items():
        if id_ in ind:
            data['bygg'][ind[id_]] = json.loads(json.dumps(ref))
    return data


DOM_KILDE = 'Vegars dom 09.11 (OPPGAVE4 Del A: «Korrekt», skal ikke røres; verktoy/rett/del_a_frys.json)'


def dom_hus():
    """{id: huset slik Vegar godkjente det} for husene i en dom (Del A). Registeret og regel 52 leser dem som kildet (klasse dom)."""
    sti = os.path.join(ROT, 'verktoy', 'rett', 'del_a_frys.json')
    return json.load(open(sti, encoding='utf8')) if os.path.exists(sti) else {}


# ---- husregisteret (PAG-1738, Vegar 21.11: «ingen gjetting»): det en regel fylte inn, tegnes ikke som om det var lest ----
# husregister.py leser opphavet til hvert felt og hvert vindu av rettelseslaget. For husene i registeret (Gamlebyen) uten
# godkjent husark tas det ut som er utfylling: vinduer, dører og porter en regel satte (vinduer_regler, blanke_vegger, regnet
# uten forelder), og veggfarge/takfarge fra nabohuset eller den nøytrale standarden står som den nøytrale fargen byen har fra
# før (ingen nytt materiale). Høyden uten kilde står (et hus må ha en høyde) og er merket ukjent i registeret.
# Godkjente husark røres ikke. REGISTER_STRENG = False gir kartet slik det var før overgangen (til måling før/etter).
REGISTER_STRENG = os.environ.get('HUSREGISTER_STRENG', '1') != '0'
NOKTERN = dict(vegg=[226, 222, 212], tak=[150, 144, 138])   # grunnmur.py: nye hus fra kommunekartet, «farge ikke valgt»


def legg_paa_register(data, rettelser):
    import husregister as HR
    hus = {x['id'] for x in HR.registerhus(data)}
    fk, vo, ark = HR.felt_kilder(rettelser), HR.vind_opphav(rettelser), husark_ark()
    for x in data['bygg']:
        id_ = x.get('id')
        if id_ not in hus or id_ in ark:
            continue
        ukjent = []
        if x.get('vind'):
            spor = vo.get(id_, []); eksakt = {json.dumps(o['v']): o for o in spor}; behold = []
            for v in x['vind']:
                o = eksakt.get(json.dumps(v)) or HR._naer(v, spor, 0.3)
                if o is None or o['klasse'] in HR.KILDET:
                    behold.append(v)
            if len(behold) < len(x['vind']):
                ukjent.append(f"vinduer ({len(x['vind']) - len(behold)} fylt inn av regel, ikke tegnet)")
            x['vind'] = behold
        for f in ('vegg', 'tak'):
            k = fk.get((id_, f))
            if k and k['klasse'] == 'utfylling':
                # PAG-1738 (Fable 22.11 09:29): fargen huset har, tegnes videre. «Ukjent» tegnes ikke som nøytral grå over en
                # farge huset allerede hadde; den byttes bare ut av en ny kilde med høyere rang (husark, dom). Registeret
                # merker feltet ukjent, så det står som ulest.
                ukjent.append(f'{f}farge (arvet, ikke lest: {k["kilde"][:60]})')
        k = fk.get((id_, 'hoyde'))
        if k and k['klasse'] == 'utfylling':
            ukjent.append(f'høyde ({k["kilde"][:60]})')
        if ukjent:
            x['register_ukjent'] = ukjent
    return data


def _krone_maske(omraade, bygg=None):
    """Rutene (1 m) der Kartverkets DOM − DTM er over 1 m innenfor området: kroner (og tak), målt. None når høydedataene mangler."""
    import numpy as np
    from shapely.geometry import box
    from shapely.ops import unary_union
    hd = os.path.join(ROT, 'rapport', 'hoyder')
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location('hent', os.path.join(hd, 'hent.py')); h = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(h)
        dom, gt = h.les(os.path.join(hd, 'kilder', 'dom1_25832.tif')); dtm, _ = h.les(os.path.join(hd, 'kilder', 'dtm1_25832.tif'))
        SH = np.array(json.load(open(os.path.join(hd, 'tall.json')))['forskyvning'], float)
    except Exception:
        return None
    x0, y0, x1, y1 = omraade.bounds
    xs, ys = np.meshgrid(np.arange(x0, x1 + 1, 1.0), np.arange(y0, y1 + 1, 1.0))
    U = h.til_utm(np.c_[xs.ravel(), ys.ravel()]) + SH
    c = ((U[:, 0] - gt[0]) / gt[2]).astype(int); r = ((gt[1] - U[:, 1]) / gt[3]).astype(int)
    ok = (c >= 0) & (c < dom.shape[1]) & (r >= 0) & (r < dom.shape[0])
    v = np.full(len(c), np.nan); v[ok] = dom[r[ok], c[ok]] - dtm[r[ok], c[ok]]
    hoy = v > 1.0
    if bygg is not None and not bygg.is_empty:          # tak er ikke kroner: rutene inne i husene (+0,7 m for takutstikket) tas ut
        import shapely
        hoy &= ~shapely.contains_xy(bygg.buffer(0.7), xs.ravel(), ys.ravel())
    # + 1,5 m: ortofotoet er ikke sant ortofoto for trær; en krone på 10 m lener ut til siden i bildet (opptil ca. 15 %)
    return unary_union([box(a - 0.5, b - 0.5, a + 0.5, b + 0.5) for a, b in zip(xs.ravel()[hoy], ys.ravel()[hoy])]).buffer(1.5)


def tak_etter_kilde(data):
    """Takformen etter kilden når kartet tegner gavler og en kilde i husarket (felt.takform: RA, SEFRAK) sier valm eller pyramide,
    også når arket ikke er godkjent ennå (PAG-1738 22.11, de fire røde: Binggården, Ingeniørgården, Offisersvakten, Kruttårnet).
    Dokumentasjonen vinner på konstruksjon. Høydemodellen er kontrollen: står det en fri gavl i DOM − DTM (kilder/husregister/
    tak_dom.json, form «saltak»), tegnes ikke noe om, og huset står rødt. Kan taket ikke måles (for lite, under trekroner), tegnes
    formen etter kilden og merkes «ikke målt» i x['takform_kilde']. Mønehøyden og takfoten beholdes."""
    sti = os.path.join(ROT, 'kilder', 'husregister', 'tak_dom.json')
    TD = json.load(open(sti))['hus'] if os.path.exists(sti) else {}
    alle_ark, god = husark_alle(), husark_ark()
    import sys
    if os.path.join(ROT, 'verktoy') not in sys.path:
        sys.path.insert(0, os.path.join(ROT, 'verktoy'))
    import tak_enkel as TE
    from shapely.geometry import Polygon
    ind = indeks(data['bygg'])
    for id_, a in alle_ark.items():
        if id_ in god or id_ not in ind:
            continue
        x = data['bygg'][ind[id_]]
        T = (a.get('felt') or {}).get('takform') or {}
        kilde = takform_ord(T.get('verdi'))
        if kilde not in ('valm', 'pyramide') or not x.get('tak2') or tegnet_takform(x)[0] != 'gavler':
            continue
        td = TD.get(id_) or {}
        if td.get('status') == 'målt' and td.get('form') == 'saltak':
            continue
        gammel = max(q[2] for f in x['tak2'] for q in f) * (x.get('th') or 1.0)
        P = Polygon(x['p']).buffer(0)
        th, K = TE.kropper(P, None, maks=3)
        for k in K:
            k['form'] = 'valm'; k['langs'] = (k['u1'] - k['u0']) >= (k['v1'] - k['v0']); k['ender'] = ('fri', 'fri')
        tak2, gavl2 = TE.tak_hus(P, dict(th=th, kropper=K))
        tmax = max(q[2] for f in tak2 for q in f) or 1.0
        x['tak2'], x['gavl2'], x['th'] = tak2, gavl2, round(gammel / tmax, 3)
        x['takform'] = kilde; x['sk'] = None
        maalt = (f"DOM − DTM: {td['form']}, ingen fri gavl" if td.get('status') == 'målt' else f"ikke målt i DOM − DTM ({td.get('grunn', 'mangler')})")
        x['takform_kilde'] = f"{T.get('kilde', '')[:120]} | {maalt}"
    return data


# Gårdsplassene der et foto viser bakken under kronen (gress_under_krone gjelder bare her): bygg-id -> (radius m, kilden).
GRESS_UNDER_KRONE_LEST = {
    'bnr-193868495': (15, 'Fable 22.11 01:43 og Street View mai 2024: foran Uthus II ved Torvet er det brostein, ikke plen'),
    'bnr-193867545': (15, 'samme gårdsplass ved Torvet, mot Arnesgården (Fable 22.11 01:43)'),
}


def gress_under_krone(data):
    """Gresset i gårdsrommene og gressflatene fra ortofotoet er lest som grønt i ortofoto 2024 (verktoy/flater.py, verktoy/bakke.py).
    Under en trekrone ser ortofotoet kronen, ikke bakken, så gress der er ikke lest (PAG-1738 22.11, Ved Torvet: bjørkekronen ble
    tegnet som en grønn flate der fotoet viser brostein). Kronen er målt: der Kartverkets DOM − DTM er over 1 m (rapport/hoyder),
    ellers modellens trekroner (data/traer.json). Den delen tas ut og tegnes som dekket under (gårdsrommets «belagt», brostein, grunnen).

    BARE der et foto har vist bakken under kronen (GRESS_UNDER_KRONE_LEST), ikke i hele byen. Kontrollen etter /rask f6f154b
    (PAG-1738 22.11): ortofoto 2024 er tatt uten løv, og under de nakne kronene i parkene (ga-1, ga-2, fl-15, fl-684, fl-7, fl-25)
    ser fotoet plen. DOM 2015 har løv og tok ut 8 862 m² gress som fotoet viser. Ny plass inn i lista krever et foto av bakken."""
    from shapely.geometry import Point, Polygon, MultiPolygon
    from shapely.ops import unary_union
    from shapely.strtree import STRtree
    mål = []
    for g in data.get('gardsrom') or []:
        mål += [('g', g, i, p) for i, p in enumerate(g.get('gress') or [])]
    for f in data.get('flater') or []:
        # dekke-flatene (verktoy/dekke.py, PAG-1775) ligger utenfor de leste plassene; med i målingen ville de flyttet
        # rutenettet i _krone_maske og endret gresset ved Torvet (248 -> 240 m²) uten at noe der var endret
        if f.get('typ') == 'gress' and 'ortofoto' in str(f.get('kilde', '')) and 'verktoy/dekke.py' not in str(f.get('kilde', '')) and f.get('p'):
            mål.append(('f', f, None, f['p']))
    if not mål:
        return data
    polys = [Polygon(p).buffer(0) for *_, p in mål]
    hus = unary_union([Polygon(b['p']).buffer(0) for b in data.get('bygg') or [] if b.get('p') and len(b['p']) > 2 and not b.get('skjul')])
    maske = _krone_maske(unary_union(polys), hus)
    if maske is None:
        kr = [Point(t[0], t[1]).buffer(max(1.0, t[2]), 12) for t in data.get('traer') or []]
        maske = unary_union(kr) if kr else None
    ind = indeks(data.get('bygg') or [])
    lest = [Polygon(data['bygg'][ind[h]]['p']).buffer(r) for h, (r, _) in GRESS_UNDER_KRONE_LEST.items() if h in ind]
    maske = maske.intersection(unary_union(lest)) if (maske is not None and lest) else None
    if maske is None or maske.is_empty:
        return data
    fjernet = 0.0
    nye = {}
    for (art, obj, i, p), P in zip(mål, polys):
        R = P.difference(maske) if P.intersects(maske) else P
        fjernet += P.area - R.area
        deler = [q for q in (R.geoms if isinstance(R, MultiPolygon) else [R]) if q.geom_type == 'Polygon' and q.area >= 2.0]
        ringer = [[[round(a, 1), round(b, 1)] for a, b in list(q.simplify(0.3).exterior.coords)[:-1]] for q in deler]
        nye.setdefault(id(obj), (art, obj, []))[2].extend(ringer)
    for art, obj, ringer in nye.values():
        if art == 'g':
            obj['gress'] = ringer
        elif not ringer:
            obj['skjul'] = True
        else:
            obj['p'] = ringer[0]
            for k, r in enumerate(ringer[1:]):
                data['flater'].append(dict(obj, id=f"{obj['id']}-{k + 2}", p=r))
    data['register_gress_under_krone_m2'] = round(fjernet)
    return data


# ---- husark (PAG-1724, Vegar 20.11): ett ark per bygg, lest fasade for fasade fra ett bilde, vinner over felt-for-felt-kildene ----
# kilder/husark/<id>.json (format: LESMEG «Husark»). Bare godkjente ark (godkjent.ja) legges på. Laget ligger etter rettelsene og
# høyden, så det vinner over alt i data/rettelser.json for det bygget; bygg uten husark tegnes som før. Kjedeverktøyene som skriver
# rettelser (verktoy/bygg_kjede.py) leser grunndata + rettelser selv, så husarket havner aldri i data/rettelser.json.
HUSARK_DIR = os.path.join(ROT, 'kilder', 'husark')
# vindustypene i husarket -> elementvektorens typ, bue og ant (src/07 tegner dem; kodene 6–9 er nye i PAG-1724)
VINDU_TYPE = {'krysspost': (0, 0, 6), 'tredelt': (0, 0, 7), 'liggende': (0, 0, 3), 'oval_gitter': (3, 0, 44), 'sprosser': (0, 0, 1),
              'sprosser_hvit_ramme': (0, 4, 1),   # tofløyet, tre ruter per fløy, hvite rammer i karm/foring i karmfargen (bue 4, PAG-1749)
              'rundbue_straaler': (0, 5, 44)}     # rundbuevindu: rutenett nede (ant 10*kolonner+rader), sprosser som stråler ut i buen (bue 5, PAG-1756 Tøihuset)
# beslag og flater på veggen i samme instanserte nett som vinduene (typ 1, ant 11–13; PAG-1749): ingen nye tegnekall
BESLAG = {'tettet': 11, 'lykt': 12, 'nedlop': 13}
# rundbuede innganger og flater i samme nett (PAG-1756, Tøihuset etter Vegars foto 22.11): (typ, bue, ant)
RUNDBUE = {'port_rund': (2, 1, 14),        # tofløyet plankeport med rundbue, i elementets farge
           'dor_rund': (1, 1, 15),         # tofløyet glassdør med sprosser og rundbuet overlys med strålende sprosser (hvit)
           'tettet_rund': (1, 1, 16),      # tettet rundbuevindu: murt igjen, buen synes i murverket (elementets farge = teglen)
           'skodde': (1, 0, 17),           # treskodde (planker) som står åpen ut fra veggen
           'luke_rund': (1, 1, 18)}        # lasteluke med rundbue, glasset: sprosser i buen og over, hvit panelfylling nede


def husark_alle():
    """{id: husarket} for alle husark, godkjent eller ikke (registeret leser kildene i arkene som ikke er godkjent ennå)."""
    ut = {}
    if not os.path.isdir(HUSARK_DIR):
        return ut
    for f in sorted(os.listdir(HUSARK_DIR)):
        if f.endswith('.json'):
            a = json.load(open(os.path.join(HUSARK_DIR, f), encoding='utf8'))
            ut[a['id']] = a
    return ut


_PROEVE = set(os.environ.get('HUSARK_PROEVE', '').split())   # 114 Mormors (02.12): proevebygg, ingen fil endres


def husark_ark():
    """{id: husarket} for alle godkjente husark. Mottakskontroll (PAG-1738 22.11): et godkjent ark må ha minst én lest fasade.
    Et ark uten fasader (USETT: huset ses ikke, eller bare kildesøk) er ikke noe som kan tegnes, og stopper byggingen."""
    ut = {}
    for id_, a in husark_alle().items():
        if (a.get('godkjent') or {}).get('ja') or id_ in _PROEVE:
            if not a.get('fasader'):
                raise SystemExit(f"husark {id_} er godkjent, men har ingen lest fasade (usett eller bare kilder). "
                                 "Et slikt ark tegnes ikke: sett godkjent.ja = false")
            ut[id_] = _flytt_fasader(a)
    return ut


def _flytt_fasader(a):
    """omriss_dom_flytt = {dx, dy, kilde} (PAG-1970 GEOMETRI 1, verktoy/omriss_dom.py): hele huset står forskjøvet mot DOM-kanten.
    Fasadene er lest mot omrisset, så de flyttes med det (venstre/hoyre); legg_paa_husark flytter omrisset og modellens elementer."""
    F = a.get('omriss_dom_flytt')
    if not F:
        return a
    import copy
    a = copy.deepcopy(a); dx, dy = float(F['dx']), float(F['dy'])
    for f in a.get('fasader') or []:
        for k in ('venstre', 'hoyre'):
            if f.get(k):
                f[k] = [round(f[k][0] + dx, 3), round(f[k][1] + dy, 3)]
    return a


# ---- takform: det kildene sier mot det modellen tegner (PAG-1738 22.11, HUS 6: saltak der RA/SEFRAK sier helvalm/pyramide) ----
_FORM_ORD = [(r'pyramide', 'pyramide'), (r'halvvalm', 'halvvalm'), (r'helvalm|\bvalm', 'valm'), (r'mansard|knekktak', 'mansard'),
             (r'pulttak|\bpult', 'pult'), (r'flatt? tak|\bflatt', 'flatt'), (r'saltak|\bsal\b', 'sal')]


def takform_ord(tekst):
    """Takformen i en kildetekst («Helvalmtak», «pyramidetak», «saltak med arker») som modellens ord, eller None."""
    import re
    t = (tekst or '').lower()
    for m, f in _FORM_ORD:
        if re.search(m, t):
            return f
    return None


def tegnet_takform(x):
    """Formen kartet faktisk tegner, lest fra takflatene og gavlene (tak2/gavl2), ikke fra ordet i takform (Binggården heter valm,
    men tegnes med gavler). Gir (form, gavlhøyde i meter): «gavler» når en gavl er over 0,4 m, «pyramide» når taket er fire
    trekanter, «valm» ellers; None når huset ikke har takflater."""
    tak = x.get('tak2') or []
    if not tak:
        return None, 0.0
    th = x.get('th') or 1.0
    if x.get('takform_kilde'):
        # taket er tegnet om etter kilden (tak_etter_kilde: valm over hver kropp). De små vertikale flatene som står igjen, er
        # veggstykker der omrisset har hakk under takflaten, ikke gavler
        return ('pyramide' if x.get('takform') == 'pyramide' and all(len(f) == 3 for f in tak) else 'valm'), 0.0   # n trekanter mot én topp (PAG-1894: tårnet i Cicignongata 9 er en femkant)
    gh = max([(max(q[2] for q in f) - min(q[2] for q in f)) * th for f in x.get('gavl2') or [] if f] or [0.0])
    if gh > 0.4:
        return 'gavler', round(float(gh), 2)
    if len(tak) == 4 and all(len(f) == 3 for f in tak):
        return 'pyramide', 0.0
    return 'valm', 0.0


def takform_motsagt(a, x):
    """Teksten når arkets kilde for takformen (felt.takform.verdi) sier en annen form enn den kartet tegner, ellers None.
    Valm og pyramide har ingen gavler; saltak har gavler. De andre formene sammenlignes med ordet i modellen."""
    T = (a.get('felt') or {}).get('takform') or {}
    kilde = takform_ord(T.get('verdi'))
    if not kilde:
        return None
    tegnet, gh = tegnet_takform(x)
    hvor = f"(kilde: {T.get('kilde', '')[:90]})"
    if kilde in ('valm', 'pyramide') and tegnet == 'gavler':
        return f"kilden sier {kilde} {hvor}, kartet tegner gavler (opptil {gh} m)"
    if kilde == 'pyramide' and tegnet == 'valm':
        return f"kilden sier pyramide {hvor}, kartet tegner valm med møne"
    if kilde == 'sal' and tegnet in ('valm', 'pyramide'):
        return f"kilden sier saltak {hvor}, kartet tegner {tegnet} uten gavler"
    if kilde in ('valm', 'pyramide', 'sal') or tegnet is None:
        return None
    modell = x.get('takform') or ''
    deler = set(modell.split(':', 1)[-1].split('+')) if modell else set()
    if deler and kilde not in deler:
        return f"kilden sier {kilde} {hvor}, modellen tegner {modell}"
    return None


def _hex(rgb):
    return '#%02x%02x%02x' % tuple(int(c) for c in rgb)


def _fasade_ramme(F):
    """Venstre hjørne (sett utenfra), enhetsvektor mot høyre og utover-normalen for en fasade i husarket."""
    a, c = F['venstre'], F['hoyre']; L = math.hypot(c[0] - a[0], c[1] - a[1])
    ex, ey = (c[0] - a[0]) / L, (c[1] - a[1]) / L
    return a, (ex, ey), (ey, -ex), L               # den som står ute og ser inn (blikk −n), har høyre hånd mot (−ny, nx) = e, altså n = (ey, −ex)


def husark_element_vektor(F, e):
    """Ett husark-element (vindu, dør, åpning, port) -> elementvektoren src/07 tegner: [x, y, z(midt), tx, ty, nx, ny, b, h, typ, bue, ant, farge]."""
    a, (ex, ey), (nx, ny), _ = _fasade_ramme(F)
    px, py = a[0] + ex * e['u'], a[1] + ey * e['u']
    farge = e.get('farge')
    if e['form'] == 'vindu':
        # listverk per fasade (PAG-1978, verktøyhull 5b): fasader[].listverk gir karmfargen for vinduene i fasaden (husets listverk
        # ellers). Merket 'karm' på 14. plass: bare karmfargen byttes, ikke foringen (src/07)
        typ, bue, ant = VINDU_TYPE[e['type']]; farge = F.get('listverk')
        if farge and not F.get('listverk_kilde'):
            raise SystemExit(f"husark: fasaden «{F.get('navn')}» har listverk uten listverk_kilde")
    elif e['form'] == 'dor':
        typ, bue, ant = 1, 0, {'tofloyet_overlys': 9, 'portal': 21}.get(e.get('type'), 1)   # portal (19.12): søyler, bjelkelag og vifte; u = midten, z = under soklene, b × h = hele portalen (2,8 × 3,8 i grunnmål)
    elif e['form'] == 'aapning':                     # buet åpning i vegg/sokkel: dør, luke eller port; omramming tegl -> ant 8, ellers 7
        typ, bue, ant = (2 if e.get('type') == 'port' else 1), (1 if e.get('bue') == 'rund' else 0), 8 if e.get('omramming') == 'tegl' else 7
    elif e['form'] == 'port':                        # rett overkant, planker, gangdør i høyre fløy -> ant 9
        typ, bue, ant = 2, 0, 9
    elif e['form'] in BESLAG:                        # tettet åpning (plate i ramme), lykt på arm, nedløp: elementets farge
        typ, bue, ant = 1, 0, BESLAG[e['form']]
    elif e['form'] in RUNDBUE:
        typ, bue, ant = RUNDBUE[e['form']]
    elif e['form'] == 'fyllingsport':                # tofløyet port med fire fyllinger per fløy (PAG-1898, Raadhusgt. 17): ramme, rigler og
        typ, bue, ant = 1, 0, 19                     # midtfals i elementets farge, fyllingene i felt_farge (14. plass), lys list rundt hver fylling
        if not farge or not e.get('felt_farge'):
            raise SystemExit(f"husark: fyllingsport krever farge (rammen) og felt_farge (fyllingene) ({e.get('merknad', '')[:60]})")
    else:
        return None
    v = [round(px, 2), round(py, 2), round(e['z'] + e['h'] / 2, 2), round(ny, 4), round(-nx, 4), round(nx, 4), round(ny, 4),
         e['b'], e['h'], typ, bue, ant]
    if farge:
        v.append(_hex(farge))
        if e['form'] == 'vindu':
            v.append('karm')
        if e['form'] == 'fyllingsport' or (e['form'] == 'tettet' and e.get('felt_farge')):   # tettet: platen i felt_farge (PAG-1973, pb-3)
            v.append(_hex(e['felt_farge']))
    return v


ENDEPLAN_LOGG = []   # (id, ende, skjev, dybde, fall) per endeplan som er lagt langs veggen eller med dybde; bare til prøving
SKJEV_ENDE = 1.5     # grader: en endevegg som står mer enn dette skjevt mot mønet, får endeplanet langs veggen (PAG-1987)
# HALVVALM som del (deler-16122026, Marketenteriet): takform.ender[].inn = m fra gavlveggen til der mønet starter, .fall = m fra
# mønet ned til toppen av gavlveggen (gavlen kuttes vannrett der). Står bare ett av dem, tas standarden for det andre
HALVVALM_INN, HALVVALM_FALL = 1.6, 1.1


def _husark_endeplan(P, th, k, T, TE, x, H=None):
    """Endeplanene til en valm/halvvalm i husarkveien (PAG-1987, GEOMETRI 10 kodehull 1 og 2). Gir (plan0, plan1) i lokal ramme
    (t = a*u + b*v + c) eller None per ende (da standardplanet i tak_enkel.plan_kropp: vinkelrett på mønet i rektangelets ende).

    2. Skjev endevegg (Prestegården: femkant der kortveggen står 9° på mønet): standardplanet ligger vinkelrett på mønet gjennom
       det ytterste hjørnet, så resten av veggen fikk et takpunkt over takfoten (en gavl på 1,2 m). Med takform.skjev_ende = true
       og en endevegg mer enn SKJEV_ENDE skjevt legges planet langs veggen: t = løft + d, d = avstanden inn fra veggens linje.
       Takfoten følger da veggen. Feltet er valgfritt, så de godkjente arkene (13 har skjeve valmender) tegnes som før.
    1. Valmdybde (Raadhusgt. 18): takform.ender[].dybde (eller takform.dybde for enden i takform.ende) = meter langs mønet fra
       endeveggen til valmtoppen (der valmen møter mønet), målt i DOM − DTM. Planet får da fallet (mønet − løftet) / dybden i
       stedet for samme fall som langsidene. Krever felt_kilder.valm_dybde i arket (sjekkes i legg_paa_husark).
    Uten skjev vegg og uten dybde: None, og taket er som før."""
    import numpy as np
    langs = k['langs']; si = 0 if langs else 1
    s0, s1 = (k['u0'], k['u1']) if langs else (k['v0'], k['v1'])
    q0, q1 = (k['v0'], k['v1']) if langs else (k['u0'], k['u1'])
    hm = (q1 - q0) / 2
    dyb = [None, None]; fal = [None, None]
    if T.get('ender'):
        for E in T['ender']:
            nye = E.get('inn') is not None or E.get('fall') is not None
            if E.get('dybde') is None and not nye:
                continue
            m = TE.til_lokal(np.array([E['xy']], float), th)[0]
            e_ = 0 if abs(m[si] - s0) < abs(m[si] - s1) else 1
            if E.get('dybde') is not None:
                dyb[e_] = float(E['dybde'])
            if nye:
                # del HALVVALM (deler-16122026): inn og fall per ende; fall gir gavlens topp (mønet − fall) som andel av takhøyden
                if E.get('dybde') is None:
                    dyb[e_] = float(E.get('inn', HALVVALM_INN))
                if H and H.get('mone') is not None and H['mone'] > H['takfot']:
                    zg = H['mone'] - float(E.get('fall', HALVVALM_FALL))
                    fal[e_] = max(0.0, min((zg - H['takfot']) / (H['mone'] - H['takfot']), 0.98))
    elif T.get('dybde') is not None:
        e = 0 if k['ende_former'][0] == T['form'] else 1
        dyb[e] = float(T['dybde'])
    R = TE.til_lokal(np.array(P.exterior.coords), th)
    ut = [None, None]
    for e in (0, 1):
        fe = k['ende_former'][e]
        if fe not in ('valm', 'halvvalm'):
            continue
        send = s0 if e == 0 else s1
        best = None
        for a_, b_ in zip(R[:-1], R[1:]):
            d_ = b_ - a_; L_ = math.hypot(*d_)
            if L_ < 1.5:
                continue
            mid = (a_ + b_) / 2
            if abs(mid[si] - send) > 2.5:
                continue
            if abs(d_[si]) / L_ > math.sin(math.radians(30)):     # veggen skal stå på tvers av mønet (innen 30°)
                continue
            if best is None or L_ > best[2]:
                best = (a_, d_ / L_, L_)
        if best is None:
            continue
        w, dd, _ = best
        n = np.array([-dd[1], dd[0]])
        if (n[si] > 0) != (e == 0):       # normalen inn i kroppen: +s fra ende 0, −s fra ende 1
            n = -n
        skj = math.degrees(math.acos(min(1.0, abs(n[si]))))
        if (skj <= SKJEV_ENDE or not T.get('skjev_ende')) and dyb[e] is None:
            continue
        if not T.get('skjev_ende'):
            skj = 0.0                      # uten takform.skjev_ende: planet vinkelrett på mønet som før, bare fallet etter dybden
        if skj <= SKJEV_ENDE:
            n = np.array([1.0, 0.0] if si == 0 else [0.0, 1.0]) * (1 if e == 0 else -1)
            w = np.array([send, 0.0] if si == 0 else [0.0, send])
        løft = (fal[e] if fal[e] is not None else k.get('halv', TE.HALV)) * hm if fe == 'halvvalm' else 0.0
        kk = 1.0
        if dyb[e] is not None:
            kk = (hm - løft) / max(dyb[e] * abs(n[si]), 0.3)
        ut[e] = (kk * n[0], kk * n[1], løft - kk * float(n @ w))
        ENDEPLAN_LOGG.append(dict(id=x.get('id'), ende=e, skjev=round(skj, 1), dybde=dyb[e], fall=round(kk, 3)))
    return tuple(ut)


def _husark_tak(x, a):
    """Takform fra husarket: kroppen og planene fra verktoy/tak_enkel.py (samme tak som kjeden lager), med målt takfot, møne og
    halvvalm per ende. Gir (tak2, gavl2, th)."""
    import sys
    if os.path.join(ROT, 'verktoy') not in sys.path:
        sys.path.insert(0, os.path.join(ROT, 'verktoy'))
    import numpy as np
    import tak_enkel as TE
    from shapely.geometry import Polygon, Point
    H = a['hus']; T = H['takform']
    P = Polygon(x['p']).buffer(0)
    if T['form'] == 'valm' and not T.get('ender') and not T.get('ende'):
        # helvalm uten målt endefasade (PAG-1738 22.11, CEO etter HUS 8b: Ove Ramms gate 10, Skolebygningen): helvalm er lik i
        # begge ender, så ingen ende trengs. Valm over hver kropp, som datalag.tak_etter_kilde. Faller aldri tilbake til saltak.
        # Et sammensatt omriss får valm per kropp; det kildene sier utover det (flatt tak mellom fløyene) står i ikke_uttrykt
        th, K = TE.kropper(P, None, maks=3)
        for k in K:
            k['form'] = 'valm'; k['langs'] = (k['u1'] - k['u0']) >= (k['v1'] - k['v0']); k['ender'] = ('fri', 'fri')
        tak2, gavl2 = TE.tak_hus(P, dict(th=th, kropper=K))
        tmax = max(q[2] for f in tak2 for q in f) or 1.0
        x['takform_kilde'] = 'helvalm fra husarket, endene ikke målt hver for seg' + (f' ({len(K)} kropper)' if len(K) > 1 else '')
        return tak2, gavl2, round((H['mone'] - H['takfot']) / tmax, 3)
    if T['form'] == 'pyramide':
        # pyramide/tårntak (PAG-1894 OMRISS 3, kodehinder 2: Cicignongata 9, tårnet): én trekant fra hver kant i omrisset til
        # toppen (takform.topp = [x, y], ellers midtpunktet). t er avstanden fra toppen til kanten (m), så takfot + t·th er høyden;
        # mønet er toppen. Ingen gavler. tak_enkel har ikke formen: valm over et lite, nesten kvadratisk omriss ga flatt tak
        c = T.get('topp') or [P.centroid.x, P.centroid.y]
        R_ = list(P.exterior.coords)[:-1]
        if P.exterior.is_ccw is False:
            R_ = R_[::-1]
        tt = min(P.exterior.distance(Point(*c)), 50.0) or 1.0
        tak2 = [[[round(a_[0], 2), round(a_[1], 2), 0.0], [round(b_[0], 2), round(b_[1], 2), 0.0], [round(c[0], 2), round(c[1], 2), round(tt, 3)]]
                for a_, b_ in zip(R_, R_[1:] + R_[:1]) if math.hypot(b_[0] - a_[0], b_[1] - a_[1]) > 0.05]
        x['takform_kilde'] = 'pyramide fra husarket'
        return tak2, [], round((H['mone'] - H['takfot']) / tt, 3)
    th, K = TE.kropper(P, None, maks=1)
    k = dict(K[0]); k['langs'] = (k['u1'] - k['u0']) >= (k['v1'] - k['v0']); k['ender'] = ('fri', 'fri')
    if T.get('mone_langs_xy') or T.get('mone_langs'):
        # mønet parallelt med en navngitt fasade (PAG-1737, Ved Torvet: mønet går langs den korte veggen mot gata), eller med en
        # linje [[x, y], [x, y]] i modellmeter (PAG-1892: deler[] i arket har ingen fasader å peke på)
        if T.get('mone_langs_xy'):
            q = TE.til_lokal(np.array(T['mone_langs_xy'], float), th)
        else:
            F = next(f for f in a['fasader'] if f['navn'] == T['mone_langs'])
            q = TE.til_lokal(np.array([F['venstre'], F['hoyre']], float), th)
        k['langs'] = abs(q[1][0] - q[0][0]) >= abs(q[1][1] - q[0][1])
    k['form'] = T['form'] if T['form'] in TE.FORMER else 'sal'
    if T['form'] == 'pult':
        # den høye siden står mot veggen i takform.hoy_side = {a: [x, y], b: [x, y]} (modellmeter), aldri valgt av tak_enkel
        # (PAG-1738 22.11, HUS 8b: pb-5 og uthuset i Voldportgata 70 ble tegnet feil vei). Veggen bestemmer også fallretningen:
        # taket faller på tvers av den
        q = TE.til_lokal(np.array([T['hoy_side']['a'], T['hoy_side']['b']], float), th)
        k['langs'] = abs(q[1][0] - q[0][0]) >= abs(q[1][1] - q[0][1])
        m = (q[0][1] + q[1][1]) / 2 if k['langs'] else (q[0][0] + q[1][0]) / 2
        q0, q1 = (k['v0'], k['v1']) if k['langs'] else (k['u0'], k['u1'])
        k['form'] = 'pult' if abs(m - q1) < abs(m - q0) else 'pult-'     # 'pult': høy ved q1, 'pult-': høy ved q0
    if T['form'] in ('halvvalm', 'valm') and T.get('ender'):
        # formen per ende målt i høydemodellen (verktoy/tak_til_ark.py, PAG-1738 22.11): ender = [{xy, form}, {xy, form}], xy er
        # midten av endeveggen i modellmeter. Endeveggen trenger ikke være en lest fasade i arket
        s0, s1 = (k['u0'], k['u1']) if k['langs'] else (k['v0'], k['v1'])
        ef = [None, None]
        for E in T['ender']:
            m = TE.til_lokal(np.array([E['xy']], float), th)[0]; s = m[0] if k['langs'] else m[1]
            ef[0 if abs(s - s0) < abs(s - s1) else 1] = E['form']
        k['ende_former'] = tuple(f or T['form'] for f in ef)
        if T.get('gavl_til') is not None:
            k['halv'] = (T['gavl_til'] - H['takfot']) / (H['mone'] - H['takfot'])
    elif T['form'] in ('halvvalm', 'valm'):
        F = next(f for f in a['fasader'] if f['navn'] == T.get('ende'))
        m = TE.til_lokal(np.array([[(F['venstre'][0] + F['hoyre'][0]) / 2, (F['venstre'][1] + F['hoyre'][1]) / 2]]), th)[0]
        s = m[0] if k['langs'] else m[1]; s0, s1 = (k['u0'], k['u1']) if k['langs'] else (k['v0'], k['v1'])
        andre = T.get('andre_ende', T['form'])
        k['ende_former'] = (T['form'], andre) if abs(s - s0) < abs(s - s1) else (andre, T['form'])
        if T.get('gavl_til') is not None:
            k['halv'] = (T['gavl_til'] - H['takfot']) / (H['mone'] - H['takfot'])
    mansard = bool(T.get('mansard')) and T['form'] in ('halvvalm', 'valm', 'sal') and bool(H.get('knekk'))
    if mansard and k.get('halv') is not None:
        # mansard med halvvalm (PAG-1981, GEOMETRI 7 kodehull 3: Raadhusgt. 18 vestgavl): takform.mansard = true sammen med hus.knekk
        # {d, z}. gavl_til er en høyde (m over bakken); med knekk er høyden ikke lineær i t, så den regnes om til t langs samme
        # profil som knekken (bratt til knekken, rett linje derfra til mønet). Valmtrekanten starter da i riktig høyde
        hm_t = ((k['v1'] - k['v0']) if k['langs'] else (k['u1'] - k['u0'])) / 2
        Kn = H['knekk']; d_ = min(float(Kn['d']), 0.8 * hm_t); hk = float(Kn['z']) - H['takfot']; hm = H['mone'] - H['takfot']
        g = float(T['gavl_til']) - H['takfot']
        tg = d_ * g / hk if g <= hk else d_ + (g - hk) / max(hm - hk, 1e-6) * (hm_t - d_)
        k['halv'] = max(0.0, min(tg / hm_t, 0.98))
    if T['form'] in ('halvvalm', 'valm') and k.get('ende_former'):
        k['ende_plan'] = _husark_endeplan(P, th, k, T, TE, x, H)
    tak2, gavl2 = TE.tak_hus(P, dict(th=th, kropper=[k]))
    tmax = max(q[2] for f in tak2 for q in f) or 1.0
    thn = round((H['mone'] - H['takfot']) / tmax, 3)
    if T['form'] == 'knekk' or mansard:
        # mansard i husarkveien (PAG-1738 22.11, HUS 8b: Smedjegata 91, Voldportgata 71): knekken er målt i hus.knekk = {d, z}
        # (d m inn fra takfoten, z m over bakken, DOM). Bratt fra takfoten til knekken, rett linje derfra til mønet
        Kn = H['knekk']; d_ = min(float(Kn['d']), 0.8 * tmax); hk = float(Kn['z']) - H['takfot']; hm = H['mone'] - H['takfot']
        zf = lambda t: (hk * t / d_ if t <= d_ else hk + (hm - hk) * (t - d_) / max(tmax - d_, 1e-6)) / thn
        tak2 = knekktak(tak2, thn, tb=d_, zf=zf); x['_knekk'] = True
        # gavlene (toppkantene, t langs kanten) følger samme profil: kanten deles der den krysser knekken
        ny = []
        for g in gavl2:
            pts = [list(g[0])]
            for p_, q_ in zip(g[:-1], g[1:]):
                if (p_[2] - d_) * (q_[2] - d_) < 0:
                    r = (d_ - p_[2]) / (q_[2] - p_[2]); pts.append([p_[i] + (q_[i] - p_[i]) * r for i in range(3)])
                pts.append(list(q_))
            ny += [[[round(a_[0], 3), round(a_[1], 3), round(zf(a_[2]), 3)], [round(b_[0], 3), round(b_[1], 3), round(zf(b_[2]), 3)]]
                   for a_, b_ in zip(pts[:-1], pts[1:])]
        gavl2 = ny
    return tak2, gavl2, thn


def _floy_dyp(x, H, p, n, spiss):
    """Dybden (m inn fra fasadelivet) til en fløy gjennom taket: der fløyens møne møter hovedtakets flate. Står spissen over
    hovedmønet, går fløyen til mønelinja (midt i huset); src/07 lukker den bak med en gavltrekant (deler-16122026)."""
    from shapely.geometry import Polygon as _Pg, LineString as _LS
    P = _Pg(x['p'])
    inn = _LS([(p[0] - n[0] * 0.05, p[1] - n[1] * 0.05), (p[0] - n[0] * 60, p[1] - n[1] * 60)]).intersection(P)
    W = inn.length + 0.05 if not inn.is_empty else 8.0
    hm = W / 2; mone = H.get('mone') or (H['takfot'] + hm)
    fall = (mone - H['takfot']) / hm
    d = (spiss - H['takfot']) / fall if fall > 0 else hm
    return round(min(d, hm), 2)


def _klipp_takfot_ved_floy(tak2, front):
    """Hovedtakets takfot tas bort der en fløy gjennom taket står (deler-16122026): en stripe fra fasadelivet 0,12 m inn, over
    fløyens bredde. Uten den stikker takfoten (utvidet 6 cm i src/07) ut foran fløyveggen som en vannrett kant. Resten av
    hovedtaket inne i fløyen ligger under fløytaket og mellom vangene, og synes ikke."""
    import numpy as np
    from shapely.geometry import Polygon as _Pg
    kutt = []
    for F in front:
        (ax, ay), (bx, by), (nx, ny) = F['a'], F['b'], F['n']
        kutt.append(_Pg([(ax + nx * 1.0, ay + ny * 1.0), (bx + nx * 1.0, by + ny * 1.0), (bx - nx * 0.12, by - ny * 0.12),
                         (ax - nx * 0.12, ay - ny * 0.12)]))
    ny_ = []
    for f in tak2:
        A = np.array([[q[0], q[1], 1.0] for q in f]); t = np.array([q[2] for q in f])
        pl = np.linalg.lstsq(A, t, rcond=None)[0]
        G = _Pg([(q[0], q[1]) for q in f]).buffer(0)
        if not any(G.intersects(K) for K in kutt):
            ny_.append(f)
            continue
        for K in kutt:
            G = G.difference(K)
        for g in (list(G.geoms) if hasattr(G, 'geoms') else [G]):
            if g.is_empty or g.geom_type != 'Polygon' or g.area < 0.01:
                continue
            g = g.simplify(0.005)
            ny_.append([[round(c[0], 3), round(c[1], 3), round(float(pl[0] * c[0] + pl[1] * c[1] + pl[2]), 3)]
                        for c in list(g.exterior.coords)[:-1]])
    return ny_


def _trapp_under_dor(a, H, har):
    """TRAPP UNDER DØR (deler-16122026, HUSOPPSKRIFT 4: dør over bakken -> trapp, alltid, også bak et gjerde; A4: bare under dør).
    Slås på per hus med hus.trapp_under_dor = true. Hver dør med underkant over 0,12 m og uten egen trapp i arket får en trapp:
    trinn fra døra (dor.trinn) eller z/0,17, 0,3 m per trinn, 0,3 m bredere enn døra, i sokkelens stein."""
    ut = []
    for F in a['fasader']:
        (ax, ay), (ex, ey), (nx, ny), _ = _fasade_ramme(F)
        eget = [e for e in F['elementer'] if e.get('form') == 'trapp']
        for d in F['elementer']:
            if d.get('form') != 'dor' or not (d.get('z') or 0) > 0.12:
                continue
            if any(abs(t['u'] - d['u']) <= max(t['b'], d['b']) / 2 for t in eget):
                continue
            n_ = int(d.get('trinn') or max(1, round(d['z'] / 0.17)))
            so = H.get('sokkel') or {}
            ut.append(dict(x=round(ax + ex * d['u'], 2), y=round(ay + ey * d['u'], 2), n=[round(nx, 4), round(ny, 4)], b=round(d['b'] + 0.3, 2),
                           h=d['z'], dyp=round(0.3 * n_, 2), trinn=n_, farge=so.get('farge', [150, 146, 140]), skygge=so.get('skygge'),
                           stein=so.get('type') == 'naturstein', rekkverk=None))
    return ut


def legg_paa_husark(data, ark=None):
    """Godkjente husark legges oppå (etter rettelser og høyde). Arket eier for bygget: farger, takfot, takform, sokkel, bånd,
    alle vinduer/dører/åpninger/porter (vind), arker (frontispiser), trapper. Merkelappene (fasade_kilde, vegg_kilde ...) sier husark.

    Høydene i arket (PAG-1778): z på et element er over bakken foran fasaden det står i (bakken ved veggens fot, slik den leses i
    fotoet). Takfot, møne, bånd og sokkel er over husets fot. To unntak: fasaden har «z_over»: «fot» (målt mot kartets tegnede fot),
    eller huset har hus.fot (da er z over hus.fot, med mindre fasaden sier «z_over»: «bakken»). En trapp har z = dørterskelen og
    valgfritt «trinn» (talt i fotoet): stigningen er z/trinn, ellers 0,17 m, og trinnene teller fra bakken foran døra."""
    ark = husark_ark() if ark is None else ark
    if not ark:
        return data
    ind = indeks(data['bygg']); nye_deler = []
    for id_, a in ark.items():
        if id_ not in ind:
            raise SystemExit(f"husark for bygg som ikke finnes: {id_}")
        if not a.get('fasader') or not a.get('hus'):
            # usett ark (bare kilder og funn): ingenting å tegne. husark_ark stopper godkjente slike ark; her hoppes de over, så et
            # kall med et eget utvalg (kontroll, prøving) ikke krasjer (PAG-1746: min() på tom liste, bnr-193868312 og HUS 4)
            continue
        x = data['bygg'][ind[id_]]; H = a['hus']
        if a.get('omriss_dom_flytt'):    # PAG-1970: omrisset og modellens elementer flyttes med huset (fasadene i husark_ark)
            dx, dy = float(a['omriss_dom_flytt']['dx']), float(a['omriss_dom_flytt']['dy'])
            x['p'] = [[round(q[0] + dx, 2), round(q[1] + dy, 2)] for q in x['p']]
            for k in ('vind', 'piper'):
                x[k] = [[round(w[0] + dx, 2), round(w[1] + dy, 2)] + list(w[2:]) for w in x.get(k) or []]
            if x.get('r'):
                x['r'] = [round(x['r'][0] + dx, 2), round(x['r'][1] + dy, 2)] + list(x['r'][2:])
        mangler = [k for k in ('vegg', 'tak', 'takfot') if H.get(k) is None]
        T_ = H.get('takform') or {}
        if T_:
            mangler += ['mone'] if H.get('mone') is None else []
            if T_.get('form') == 'halvvalm' and not T_.get('ender') and not any(f['navn'] == T_.get('ende') for f in a['fasader']):
                mangler.append('takform.ende (en fasade i arket) eller takform.ender (verktoy/tak_til_ark.py)')
            if T_.get('form') == 'valm' and T_.get('ende') and not any(f['navn'] == T_.get('ende') for f in a['fasader']):
                mangler.append(f"takform.ende «{T_['ende']}» (ingen fasade med det navnet i arket)")
            if T_.get('form') == 'pult' and not (T_.get('hoy_side') or {}).get('b'):
                mangler.append('takform.hoy_side ({a: [x, y], b: [x, y]}: veggen den høye siden står mot)')
            if (T_.get('form') == 'knekk' or T_.get('mansard')) and not all(k in (H.get('knekk') or {}) for k in ('d', 'z')):
                mangler.append('knekk ({d, z}: knekken m inn fra takfoten og m over bakken, DOM)')
            if (T_.get('dybde') is not None or any(E.get('dybde') is not None for E in T_.get('ender') or [])) and \
                    not (a.get('felt_kilder') or {}).get('valm_dybde'):
                mangler.append('felt_kilder.valm_dybde (kilden til takform.dybde / ender[].dybde, PAG-1987)')
        if mangler:
            raise SystemExit(f"husark {id_}: mangler {', '.join(mangler)}. Mål feltene inn, eller sett modellens verdi med kilden "
                             "«modellens, ikke lest» i felt_kilder")
        kilde = 'husark kilder/husark/%s.json (%s, godkjent %s %s)' % (
            id_, ', '.join(f"{k.get('del') or k.get('dokument') or k.get('kilde', '')} {k.get('dato') or k.get('hentet', '')}".strip() for k in a.get('kilder', [])), a['godkjent'].get('av'), a['godkjent'].get('dato'))
        x['vegg'] = list(H['vegg']); x['tak'] = list(H['tak']); x['karm_farge'] = _hex(H.get('listverk') or [242, 243, 240])
        x['veggs'] = None; x['taks'] = None; x['gml'] = 1
        x['h'] = H['takfot']
        if any(d.get('type') == 'inn' for d in a.get('deler') or []):
            husark_legg_inn(data, ind, x, a, id_)
        p_hele = x.get('p')
        if a.get('deler'):
            if not H.get('takform'):
                raise SystemExit(f"husark {id_}: deler[] krever hus.takform for hovedkroppen (taket regnes på nytt over omrisset uten delene)")
            x['p'] = husark_hovedkropp(x, a)
        if H.get('fot') is not None:    # husfoten (bakken arkets z regnes fra), når kartets gatefot står feil (PAG-1749: 69 A)
            x['fot'] = H['fot']
        if H.get('takform'):
            # en hjørnebit med bunn under hovedtaket (PAG-1977, deler[].under_hovedtaket: åpent hjørne under 2. etasje): hovedtaket
            # regnes over hovedkroppen ∪ biten, så taket er helt; biten er veggene fra bunn til takfoten, flat topp under taket
            ut_tak = [d for d in a.get('deler') or [] if d.get('under_hovedtaket')]
            if ut_tak:
                from shapely.geometry import Polygon as _Pg
                from shapely.ops import unary_union as _uu
                U_ = _uu([_Pg(x['p']).buffer(0.02, join_style=2)] + [_Pg(d['omriss']).buffer(0.02, join_style=2) for d in ut_tak]).buffer(-0.02, join_style=2)
                if U_.geom_type != 'Polygon':
                    raise SystemExit(f"husark {id_}: hovedkroppen og delen under hovedtaket henger ikke sammen")
                xt = dict(x, p=[[round(q[0], 2), round(q[1], 2)] for q in list(U_.simplify(0.02).exterior.coords)[:-1]])
                x['tak2'], x['gavl2'], x['th'] = _husark_tak(xt, a)
            else:
                x['tak2'], x['gavl2'], x['th'] = _husark_tak(x, a)
            x['sk'] = None; x['takform'] = H['takform']['form']; x['takform_lest'] = H['takform']['form']
            _vegg_topp(x, H.get('vegg_topp'), id_, 'hus')
        elif H.get('mone') and x.get('tak2'):
            # mønet målt (DOM−DTM) uten at formen er lest: modellens takflater står, høyden skaleres til mønet (PAG-1738, Provianthuset)
            tmax = max(q[2] for f in x['tak2'] for q in f) or 1.0
            x['th'] = round((H['mone'] - H['takfot']) / tmax, 3)
        if H.get('sokkel'):
            x['sokkel'] = {k: v for k, v in H['sokkel'].items() if k in ('h', 'type', 'farge', 'skygge')}
        x['baand'] = [dict(H['baand'])] if isinstance(H.get('baand'), dict) else H.get('baand')
        if any('baand' in F for F in a['fasader']):
            x['baand'] = husark_baand_kanter(x, a, id_)
        vind, front, trapper, felt, ramper, markiser, mobler = [], [], [], [], [], [], []
        for F in a['fasader']:
            (ax, ay), (ex, ey), (nx, ny), _ = _fasade_ramme(F)
            for e in F['elementer']:
                if er_fasadefelt(e):     # flater og tegn på veggen: husark_veggfelt (PAG-1758)
                    continue
                px, py = ax + ex * e['u'], ay + ey * e['u']
                if e['form'] == 'ark':
                    hb = e['b'] / 2
                    vh_, rs_, dp_ = e.get('vegg_h'), e.get('reis'), e.get('dyp')
                    if e.get('takfot') is not None:
                        # FLØY GJENNOM TAKET (deler-16122026): takfot og spiss over bakken i stedet for vegg_h/reis over hovedtakfoten
                        vh_ = round(float(e['takfot']) - H['takfot'], 3); rs_ = round(float(e['spiss']) - float(e['takfot']), 3)
                    if e.get('gjennom'):
                        dp_ = _floy_dyp(x, H, (px, py), (nx, ny), H['takfot'] + vh_ + rs_) if dp_ is None else dp_
                    front.append(dict(a=[round(px - ex * hb, 2), round(py - ey * hb, 2)], b=[round(px + ex * hb, 2), round(py + ey * hb, 2)],
                                      n=[round(nx, 4), round(ny, 4)], z0=H['takfot'], vegg_h=vh_, reis=rs_, dyp=dp_,
                                      **({'gjennom': 1} if e.get('gjennom') else {}),
                                      gavl=e.get('gavl', H.get('listverk')),
                                      # egen takfarge og frontfarge på arken (PAG-1986, GEOMETRI 9 kodehull 3: kobberarkene på Voldgt. 11 SØ)
                                      **({'tak': [int(c) for c in e['takfarge']]} if e.get('takfarge') else {}),
                                      **({'vegg': [int(c) for c in e['farge']]} if e.get('farge') else {})))
                elif e['form'] == 'trapp':
                    sf = H['sokkel']['farge'] if e.get('farge') == 'sokkel' else e.get('farge', [150, 146, 140])
                    th_ = e['z']
                    if not th_ or th_ <= 0:
                        # trappas z er toppen (dørterskelen over foten). Står den på 0, tas terskelen fra døra/porten
                        # over trappa på samme fasade (PAG-1769, Voldgaten 2: trapp z 0,0 under døra på 0,28).
                        dorer = [d for d in F['elementer'] if d.get('form') in ('dor', 'port') and d.get('z', 0) > 0
                                 and abs(d['u'] - e['u']) <= max(d.get('b', 0), e['b']) / 2]
                        if not dorer:
                            raise SystemExit(f"husark {id_}: trapp ved u={e['u']} har z={e['z']} (z er toppen av trappa) og ingen dør over seg")
                        th_ = min(dorer, key=lambda d: abs(d['u'] - e['u']))['z']
                    trapper.append(dict(x=round(px, 2), y=round(py, 2), n=[round(nx, 4), round(ny, 4)], b=e['b'], h=th_, dyp=e['dyp'],
                                        trinn=e.get('trinn'), farge=sf, skygge=H['sokkel'].get('skygge') if e.get('farge') == 'sokkel' else None,
                                        stein=e.get('farge') == 'sokkel' and H['sokkel'].get('type') == 'naturstein', rekkverk=e.get('rekkverk')))
                elif e['form'] == 'felt':
                    # pusset felt rundt en åpning (PAG-1756): flate i egen farge fra u0 til u1, z0 til z1 (src/07 veggfelt, 3 cm ut)
                    u0, u1 = e['u'] - e['b'] / 2, e['u'] + e['b'] / 2
                    felt.append([round(ax + ex * u0, 2), round(ay + ey * u0, 2), round(ax + ex * u1, 2), round(ay + ey * u1, 2)]
                                + [int(c) for c in e['farge']] + [e['z'], round(e['z'] + e['h'], 2), 0.04])
                elif e['form'] == 'rampe':
                    # rampe fra en åpning ned til bakken (PAG-1756, vestgavlen på Tøihuset): plankedekke med tverrlister på stolper
                    ramper.append(dict(x=round(px, 2), y=round(py, 2), n=[round(nx, 4), round(ny, 4)], b=e['b'], z=e['z'], lengde=e['lengde'],
                                       farge=e.get('farge', [118, 110, 100])))
                elif e['form'] == 'markise':
                    markiser.append(dict(x=round(px, 2), y=round(py, 2), n=[round(nx, 4), round(ny, 4)],
                                       z=float(e.get('z', 3.3)), b=float(e.get('b', 1.8)),
                                       ut=float(e.get('ut', 0.9)), fall=float(e.get('fall', 0.8)),
                                       farge=list(e.get('farge') or [72, 74, 78])))
                elif e['form'] == 'kafebord':
                    mobler.append(dict(x=round(px, 2), y=round(py, 2), n=[round(nx, 4), round(ny, 4)],
                                     ut=float(e.get('ut', 1.0)), stoler=int(e.get('stoler', 2)),
                                     farge=list(e.get('farge') or [128, 132, 134])))
                elif e['form'] == 'skodde' and e.get('ut'):
                    # skodder som står åpne ut fra veggen (PAG-1756): én plate på tvers av veggen per side, rygg mot rygg (som lykta)
                    v = husark_element_vektor(F, e)
                    for s_, bue in ((1, 1), (-1, 0)):
                        Nx, Ny = -ex * s_, -ey * s_
                        w = list(v)
                        ut_ = e['b'] / 2 + 0.03
                        w[0] = round(px + nx * ut_ - Nx * 0.05 + Nx * 0.005, 2); w[1] = round(py + ny * ut_ - Ny * 0.05 + Ny * 0.005, 2)
                        w[3], w[4], w[5], w[6] = round(Ny, 4), round(-Nx, 4), round(Nx, 4), round(Ny, 4)
                        w[10] = bue
                        vind.append(w)
                elif e['form'] == 'lykt' and e.get('ut'):
                    # lykt på arm som står ut fra veggen (PAG-1749): to plater på tvers av veggen, rygg mot rygg, så lykta
                    # ses fra begge retninger langs gata (i det instanserte nettet: ingen nye tegnekall). bue 1 speiler formen,
                    # så festet står mot veggen i begge
                    v = husark_element_vektor(F, e)
                    ut_ = e['b'] / 2 + 0.03
                    for s_, bue in ((1, 1), (-1, 0)):
                        Nx, Ny = -ex * s_, -ey * s_
                        w = list(v)
                        w[0] = round(px + nx * ut_ - Nx * 0.05 + Nx * 0.005, 2); w[1] = round(py + ny * ut_ - Ny * 0.05 + Ny * 0.005, 2)
                        w[3], w[4], w[5], w[6] = round(Ny, 4), round(-Nx, 4), round(Nx, 4), round(Ny, 4)
                        w[10] = bue
                        vind.append(w)
                else:
                    v = husark_element_vektor(F, e)
                    if v and e.get('klipp') == 'tak' and x.get('tak2'):
                        # klipp mot takflaten (PAG-1977, Raadhusgt. 18: vinduet i vestgavlen under halvvalmen): toppen settes 0,1 m
                        # under takflaten 0,4 m inn fra veggen; blir det under 0,3 m igjen, tas elementet ut. Bare med «klipp: tak»
                        t_ = tak_t(x, v[0] - nx * 0.4, v[1] - ny * 0.4)
                        if t_ is not None:
                            zt_ = float(x['h']) + t_ * (x.get('th') or 0.82) - 0.1; z0_ = v[2] - v[8] / 2
                            if v[2] + v[8] / 2 > zt_:
                                if zt_ - z0_ < 0.3:
                                    continue
                                v[8] = round(zt_ - z0_, 2); v[2] = round((zt_ + z0_) / 2, 2)
                    if v:
                        if e.get('ut'):
                            # ut (PAG-1974): åpningen står ut fra veggen i en del (vinduet i karnappens front). Den følger da delen
                            # (husark_deler tar åpninger som står på delens vegg). Uten feltet står den i veggen som før
                            v[0], v[1] = round(v[0] + nx * float(e['ut']), 2), round(v[1] + ny * float(e['ut']), 2)
                        vind.append(v)
        # fot per fasade (PAG-1778, Vegar 22.11: Bullgårdens trapp): z i arket er over bakken foran fasaden, ikke over husets fot.
        # src/07 regner bakken (median langs vegglinja, 0,3 m ut) og løfter eller senker fasadens elementer, trapper, ramper og
        # pussede felt med forskjellen. Unntak: z_over «fot» på fasaden (målt mot den tegnede foten, Tøihuset), og hus med hus.fot
        # (69 A, Provianthuset, Bullgården), der z er over hus.fot med mindre fasaden selv sier z_over «bakken»
        fg = []
        for F in a['fasader']:
            if (F.get('z_over') or ('fot' if H.get('fot') is not None else 'bakken')) != 'bakken':
                continue
            if _ikke_maalt(F):
                continue
            (ax, ay), (ex, ey), (nx, ny), L_ = _fasade_ramme(F)
            u0, u1 = F.get('lest_u') or (0.0, L_)
            fg.append([round(ax + ex * u0, 2), round(ay + ey * u0, 2), round(ax + ex * u1, 2), round(ay + ey * u1, 2), round(nx, 4), round(ny, 4)])
        if fg:
            x['fasade_grunn'] = fg
        vf = husark_veggfelt(x, a)
        if vf:
            _felt_i_veggen(x, a, id_)
            x['fasadefelt'] = vf
        if H.get('plattform'):
            x['plattform'] = husark_plattform(H['plattform'])
        if a.get('behold_ulest'):
            # fasader arket ikke har bilde av (PAG-1737): elementene modellen hadde der, står. Et gammelt element beholdes når det står
            # mer enn 0,6 m fra alle fasadene arket leser
            from shapely.geometry import LineString as _LS, Point as _Pt
            # en fasade kan være lest bare på en del av veggen: lest_u = [u0, u1] i meter fra venstre hjørne (PAG-1746: Rådhusgt. 16
            # u 20–29,5, Torvgt. 64 u 21–30). Modellens elementer på resten av veggen står da. Uten lest_u er hele veggen lest
            def _lest(F):
                (ax_, ay_), (ex_, ey_), _, L_ = _fasade_ramme(F)
                u0, u1 = F.get('lest_u') or (0.0, L_)
                return _LS([(ax_ + ex_ * u0, ay_ + ey_ * u0), (ax_ + ex_ * u1, ay_ + ey_ * u1)])
            lest = [_lest(F) for F in a['fasader'] if not _ikke_maalt(F)]
            gamle = [w for w in (x.get('vind') or []) if min((l.distance(_Pt(w[0], w[1])) for l in lest), default=9.9) > 0.6]
            # et gammelt element som står over den målte takfoten og ikke under taket (gavl), har ingen vegg å stå i lenger
            # (PAG-1738 22.11, Provianthuset: takfoten målt 3,8 i stedet for standardhøyden 6,0). Det tas ut og telles
            def _under_tak(w):
                t = tak_t(x, w[0] - w[5] * 0.4, w[1] - w[6] * 0.4)
                return t is not None and w[2] + w[8] / 2 <= x['h'] + t * (x.get('th') or 0.82) - 0.1
            beholdt = [w for w in gamle if w[9] == 3 or w[2] + w[8] / 2 <= x['h'] - 0.1 or _under_tak(w)]
            # et gammelt element som står mer enn 0,6 m fra husets vegger, har heller ingen vegg å stå i (PAG-1758 23.11, Provianthuset:
            # omrisset slutter i gavlen, og åtte vinduer fra langsida sto igjen over kanonplattformen, regel 41)
            if p_hele and len(p_hele) > 2:
                from shapely.geometry import Polygon as _Pg
                # med deler[] (PAG-1892) er veggene hovedkroppens og delenes (type hus og mur); en vegg som er tatt bort, har ingen
                # elementer lenger
                _vegger = [_Pg(x['p']).exterior] + [_Pg(r).exterior for r in (x.get('ph') or []) if len(r) > 2] + \
                          [_Pg(d['omriss']).exterior for d in a.get('deler') or [] if d.get('type', 'hus') not in ('bort', 'inn')]
                beholdt = [w for w in beholdt if min(v.distance(_Pt(w[0], w[1])) for v in _vegger) <= 0.6]
            if len(beholdt) < len(gamle):
                x['husark_uten_vegg'] = len(gamle) - len(beholdt)
            vind += beholdt
        # takarkene (dormers) i modellen: arket eier dem bare når det sier at de er lest (takarker = «lest»). Ellers står modellens,
        # merket ukjent i registeret (PAG-1738 22.11: Tøyhusgt. 45 og Færgeportgt. 83 mistet tre takarker hver ved godkjenning)
        if H.get('trapp_under_dor'):
            trapper += _trapp_under_dor(a, H, trapper)
        if any(F_.get('gjennom') for F_ in front) and x.get('tak2'):
            x['tak2'] = _klipp_takfot_ved_floy(x['tak2'], [F_ for F_ in front if F_.get('gjennom')])
        x['vind'] = vind; x['frontispiser'] = front; x['trapper'] = trapper
        x['arker'] = [] if a.get('takarker') == 'lest' else (x.get('arker') or [])
        if not H.get('takform'):
            m = takform_motsagt(a, x)
            if m:
                raise SystemExit(f"husark {id_} er godkjent, men takformen er ikke lest og {m}. Mål takformen inn i arket "
                                 "(hus.takform) før godkjenning")
        if felt or H.get('felt_erstatter'):
            x['veggfelt'] = felt              # arkets pussede felt erstatter tegningens (PAG-1756)
        if ramper:
            x['ramper'] = ramper
        if markiser:
            x['markiser'] = markiser
        if mobler:
            x['mobler'] = mobler
        if H.get('vegg_monster') == 'tegl':
            x['vegg_tegl'] = 1                # murstein tegnet i veggflaten (src/05), ingen nye tegnekall (PAG-1756)
        if H.get('tak_forvitret'):
            x['tak_forvitret'] = 1            # gammel tegl: mose og røde flekker i takflaten (src/05) (PAG-1756)
        # valm i en gavlende av det felles taket (PAG-1756: Tøihusets nordfløy har gavl i kartet, fotoet av vestenden viser valm):
        # mønepunktet på gavlveggen flyttes en halv husbredde inn langs mønet, og en valmflate legges fra takfotens hjørner opp dit
        for fn in H.get('valm_ender') or []:
            F = next(f for f in a['fasader'] if f['navn'] == fn)
            (ax, ay), (ex, ey), _, FL = _fasade_ramme(F)
            paa = lambda q: abs((q[0] - ax) * ey - (q[1] - ay) * ex) < 0.3 and -0.3 <= (q[0] - ax) * ex + (q[1] - ay) * ey <= FL + 0.3
            zmax = max(q[2] for f in x['tak2'] for q in f)
            R = next((q for f in x['tak2'] for q in f if paa(q) and q[2] > zmax - 0.05), None)
            if R is None:
                continue
            naer = lambda q: math.hypot(q[0] - R[0], q[1] - R[1]) < 0.05 and abs(q[2] - R[2]) < 0.05
            med = [f for f in x['tak2'] if any(naer(q) for q in f)]
            ande = next(q for f in med for q in f if q[2] > zmax - 0.05 and not paa(q))
            L = math.hypot(ande[0] - R[0], ande[1] - R[1]); d = FL / 2
            R2 = [round(R[0] + (ande[0] - R[0]) / L * d, 2), round(R[1] + (ande[1] - R[1]) / L * d, 2), R[2]]
            hj = [q for f in med for q in f if paa(q) and not naer(q) and q[2] < 1.0]
            x['tak2'] = [[R2 if naer(q) else q for q in f] for f in x['tak2']]
            uniq = {(round(q[0], 1), round(q[1], 1)): q for q in hj}
            if len(uniq) >= 2:
                q1, q2 = list(uniq.values())[:2]
                x['tak2'].append([q1, q2, R2])
            x['gavl2'] = [g for g in x['gavl2'] if not (paa(g[0]) and paa(g[-1]))]
        # takarker, takvinduer og piper fra arket (PAG-1756): {fasade, u, inn (m inn fra takfoten langs bakken), b, h}
        for nokkel, felt_ in (('takarker', 'arker'), ('takvinduer', 'takvinduer'), ('piper', 'piper')):
            if H.get(nokkel) is None:
                continue
            ut_ = []
            for t in H[nokkel]:
                F = next(f for f in a['fasader'] if f['navn'] == t['fasade'])
                (ax, ay), (ex, ey), (nx, ny), _ = _fasade_ramme(F)
                px, py = ax + ex * t['u'] - nx * t['inn'], ay + ey * t['u'] - ny * t['inn']
                if nokkel == 'takarker':
                    zt = x['h'] + (tak_t(x, px, py) or 0) * x.get('th', 0.82)
                    ut_.append([round(px, 2), round(py, 2), round(zt, 2), round(nx, 4), round(ny, 4), t['b'], t['h']] + _ark_farger(t))
                elif nokkel == 'takvinduer':
                    ut_.append([round(px, 2), round(py, 2), t['b'], t['h']])
                else:
                    ut_.append([round(px, 2), round(py, 2), 0, round(math.degrees(math.atan2(ny, nx)), 1)] + ([list(t['farge'])] if t.get('farge') else []))
            x[felt_] = ut_
        # en port husarket gir til dette bygget, kan stå i naboens vegg (Bullgården: porten i enden av nabofløyen). Naboens egne dør-/
        # portelementer på samme sted tas da ut, så porten ikke tegnes to ganger
        for v in vind:
            if v[9] != 2:
                continue
            for j, y in enumerate(data['bygg']):
                if j != ind[id_] and y.get('vind'):
                    y['vind'] = [w for w in y['vind'] if not (w[9] in (1, 2) and w[11] < 10.5 and math.hypot(w[0] - v[0], w[1] - v[1]) < v[7] / 2 + 0.6)]
        # pipene står på mønet: høyden regnes fra det nye taket (samme formel som hoyden_styrer)
        if x.get('piper'):
            x['piper'] = [[q[0], q[1], round(x['h'] + (tak_t(x, q[0], q[1]) or 0) * x['th'], 2)] + list(q[3:]) for q in x['piper']]
        for k in ('fasade_tegning', 'fasade_rett', 'fasadesegmenter'):   # fasadesegmenter malte veggen i tegningens farge oppå arket (PAG-1737, Ekserserhuset)
            x.pop(k, None)
        x['fasade_kilde'] = 'husark'
        x['vegg_kilde'] = x['tak_kilde'] = x['farge_kilde'] = kilde
        x['vegg_aar'] = x['tak_aar'] = 2024
        if a['hus'].get('gesims'):
            x['gesims_lest'] = True          # 19.12: gesims under takfoten sett i fotoet (logikk_gesims tegner den som på teglhus)
        x['husark'] = dict(fil=f'kilder/husark/{id_}.json', godkjent=a['godkjent'].get('av'), dato=a['godkjent'].get('dato'),
                           ikke_uttrykt=[i['hva'] for i in a.get('ikke_uttrykt', [])],
                           felt_kilder=a.get('felt_kilder') or {})
        ys = husark_deler(x, a, id_, kilde) if a.get('deler') else []
        nye_deler += ys
        vv = husark_veggfarge(x, a, ys, id_)
        if vv:
            x['fasadefelt'] = vv + (x.get('fasadefelt') or [])
    data['bygg'] += nye_deler
    return data


# ---- deler[] i husarket (PAG-1892 OMRISS 1, Fable 25.11): ett hus = én takkropp ----
# Et omriss fra matrikkelen/FKB kan ta med mer enn huset: et lavere tilbygg, en fløy med eget tak, en plankeport eller en mur, eller en
# flik under nabotaket. Delingen er data i arket, ikke kode og ikke en ny id i husdeling.json:
#   "deler": [{"navn", "type": "hus" | "mur" | "bort", "omriss": [[x, y], …] (modellmeter), "takfot", "mone", "knekk" (mansard),
#              "bunn" (valgfri, m over husets fot: delen henger over bakken, karnapp på konsoll, PAG-1974; standard 0),
#              "takform": {form, hoy_side | mone_langs_xy | ender …} (som hus.takform), "vegg", "tak", "listverk",
#              "felt_kilder": {omriss, takfot, mone, takform, vegg, tak}}]
# Hovedkroppen er omrisset minus alle delene, med arkets hus.* (takfot, møne, takform). En del med type «hus» tegnes som en egen
# takkropp med egen høyde og takform (verktoy/tak_enkel.py, samme vei som hovedkroppen), «mur» som en mur uten tak (h = takfot),
# og «bort» tegnes ikke (flik under nabotaket, gårdsplass). Delene står i kartet som egne bygg med id «<id>~<n>» og del_av = id;
# de står på hovedkroppens fot (src/07). Åpningene i arkets fasader tegnes som før (de står i verdenskoordinater i hovedkroppens
# vind). Bare godkjente ark legges på, som resten av arket.
# «inn» (PAG-1894 OMRISS 3, kodehinder 1 fra OMRISS 2): {"type": "inn", "fra": "<id>", "navn", "felt_kilder"} legger omrisset til et
# annet bygg (en stripe som er en del av dette huset, pb-61 i bnr-6242812, pb-62 i bnr-193868096) TIL hovedkroppen. Omrisset er
# omrisset bygget «fra» har i kartet før arket legges på (etter rettelsene). Hovedkroppen blir unionen, med arkets hus.* og ett tak
# over alt; «fra»-bygget skjules (skjul, innlagt_i = id) og tegnes ikke fra sitt eget ark (bygg_fra_arkene). Åpningene i «fra»-bygget
# følger ikke med: arket eier dem (fasaden fra stripa flyttes inn i dette arket). Som resten av arket: bare når arket er godkjent.
def husark_inn():
    """{fra-id: id} for omriss som et godkjent ark har lagt inn i seg (deler[].type inn)."""
    ut = {d['fra']: id_ for id_, a in husark_ark().items() for d in a.get('deler') or [] if d.get('type') == 'inn' and d.get('fra')}
    # fredag-2: tegningen til et ikke godkjent ark kan også ha lagt inn et omriss (verktoy/deler_inn.py, tegning.inn)
    for id_, a in husark_alle().items():
        for f in (a.get('tegning') or {}).get('inn') or []:
            ut.setdefault(f, id_)
    return ut


def husark_legg_inn(data, ind, x, a, id_):
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    deler = [Polygon(x['p']).buffer(0)]
    for d in a['deler']:
        if d.get('type') != 'inn':
            continue
        f = d.get('fra')
        if f not in ind:
            raise SystemExit(f"husark {id_}: deler[] type inn peker på «{f}», som ikke finnes")
        y = data['bygg'][ind[f]]
        deler.append(Polygon(y['p']).buffer(0))
        y['skjul'] = 1; y['innlagt_i'] = id_; y['vind'] = []; y['piper'] = []
    U = unary_union(deler)
    if U.geom_type != 'Polygon':     # felles kant med små avvik: lukk glippen (0,05 m) og ta bort smale flikker som skilles ut
        U = unary_union([g.buffer(0.05, join_style=2) for g in deler]).buffer(-0.05, join_style=2)
        if U.geom_type == 'MultiPolygon':
            st = sorted(U.geoms, key=lambda g: -g.area)
            U = st[0] if sum(g.area for g in st[1:]) < 0.5 else U
    if U.geom_type != 'Polygon':
        raise SystemExit(f"husark {id_}: deler[] type inn henger ikke sammen med omrisset (gir {U.geom_type})")
    x['p'] = [[round(q[0], 2), round(q[1], 2)] for q in list(U.simplify(0.02).exterior.coords)[:-1]]


def husark_hovedkropp(x, a):
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    P = Polygon(x['p']).buffer(0)
    trekk = [Polygon(d['omriss']).buffer(0) for d in a['deler'] if d.get('type', 'hus') != 'inn']
    if not trekk:
        return [[round(q[0], 2), round(q[1], 2)] for q in list(P.simplify(0.02).exterior.coords)[:-1]]
    D = unary_union(trekk)
    R = P.difference(D.buffer(0.01))
    if R.geom_type == 'MultiPolygon':
        R = max(R.geoms, key=lambda g: g.area)
    if R.is_empty or R.area < 2.0:
        raise SystemExit(f"husark {a.get('id')}: deler[] tar hele omrisset")
    return [[round(q[0], 2), round(q[1], 2)] for q in list(R.simplify(0.02).exterior.coords)[:-1]]


def _vegg_topp(y, liste, id_, hva):
    """Skrå veggtopp (PAG-1981, GEOMETRI 7 kodehull 2: Cicignongt. 7, veggen øst for glassverandaen går opp under tverrgavlens
    takflate). vegg_topp = [{a: [x, y], b: [x, y], za, zb, kilde}] (modellmeter, m over bakken ved foten): veggen mellom a og b står
    fra takfoten opp til den rette linja za → zb, som en gavl. Legges i gavl2 (src/07 tegner gavl2 fra takfoten til linja)."""
    for t in liste or []:
        if not t.get('kilde'):
            raise SystemExit(f"husark {id_}: {hva} vegg_topp uten kilde")
        th = y.get('th') or 0.82
        za, zb = float(t['za']), float(t['zb'])
        if min(za, zb) < y['h'] - 0.01:
            raise SystemExit(f"husark {id_}: {hva} vegg_topp {za}/{zb} står under takfoten {y['h']}")
        y['gavl2'] = list(y.get('gavl2') or []) + [[[round(t['a'][0], 3), round(t['a'][1], 3), round((za - y['h']) / th, 3)],
                                                     [round(t['b'][0], 3), round(t['b'][1], 3), round((zb - y['h']) / th, 3)]]]


def husark_deler(x, a, id_, kilde):
    """Bygg for delene i arket (type hus og mur). Pipene i hovedkroppen som står i en del, flyttes dit."""
    from shapely.geometry import Polygon, Point
    ut = []
    for n, d in enumerate(a['deler'], 1):
        typ = d.get('type', 'hus')
        if typ in ('bort', 'inn'):
            continue
        under = bool(d.get('under_hovedtaket'))   # PAG-1977: hjørnebit med bunn under hovedtaket, flat topp ved takfoten
        if under and not d.get('bunn'):
            raise SystemExit(f"husark {id_}: del {n} («{d.get('navn')}») under_hovedtaket krever bunn (åpningen under biten)")
        mangler = [k for k in ('omriss', 'takfot') if d.get(k) is None] + ([k for k in ('takform', 'mone') if d.get(k) is None] if typ == 'hus' and not under else [])
        if typ == 'hus' and (d.get('takform') or {}).get('form') == 'knekk' and not all(k in (d.get('knekk') or {}) for k in ('d', 'z')):
            mangler.append('knekk ({d, z})')
        if typ == 'hus' and (d.get('takform') or {}).get('form') == 'pult' and not (d['takform'].get('hoy_side') or {}).get('b'):
            mangler.append('takform.hoy_side')
        if typ == 'hus' and (d.get('takform') or {}).get('form') == 'halvvalm' and not d['takform'].get('ender'):
            mangler.append('takform.ender (halvvalm i en del krever ender med xy)')
        if mangler:
            raise SystemExit(f"husark {id_}: del {n} («{d.get('navn')}») mangler {', '.join(mangler)}")
        P = Polygon(d['omriss']).buffer(0)
        p = [[round(q[0], 2), round(q[1], 2)] for q in list(P.exterior.coords)[:-1]]
        # rektangelet r = [cx, cy, bredde, lengde, vinkel] som resten av kartet leser (vekst, rekkefølge, kort)
        R = list(P.minimum_rotated_rectangle.exterior.coords)[:4]
        l1, l2 = math.hypot(R[1][0] - R[0][0], R[1][1] - R[0][1]), math.hypot(R[2][0] - R[1][0], R[2][1] - R[1][1])
        k_ = (0, 1) if l1 >= l2 else (1, 2)
        ang = math.degrees(math.atan2(R[k_[1]][1] - R[k_[0]][1], R[k_[1]][0] - R[k_[0]][0]))
        r = [round(P.centroid.x, 2), round(P.centroid.y, 2), round(min(l1, l2), 2), round(max(l1, l2), 2), round(ang, 1)]
        y = dict(id=f'{id_}~{n}', del_av=id_, navn=d.get('navn'), type='husdel', p=p, r=r, rf=1.0, h=float(d['takfot']), gml=1,
                 vegg=list(d.get('vegg') or x['vegg']), tak=list(d.get('tak') or (d.get('vegg') if typ == 'mur' else None) or x['tak']),
                 karm_farge=_hex(d.get('listverk') or a['hus'].get('listverk') or [242, 243, 240]), veggs=None, taks=None, vind=[],
                 fasade_kilde='husark', vegg_kilde=kilde, tak_kilde=kilde, farge_kilde=kilde, vegg_aar=2024, tak_aar=2024,
                 husdel=dict(fil=f'kilder/husark/{id_}.json', del_=n, type=typ, felt_kilder=d.get('felt_kilder') or {}))
        if x.get('fot') is not None:
            y['fot'] = x['fot']
        # glassveranda (PAG-1978, verktøyhull 7): en lett del av glass i hvit ramme. deler[].glass = {ramme, glass, felt (stolpeavstand),
        # brystning (tett felt nederst i hver etasje, m), bryst_farge, etasjer [z over delens fot]} og felt_kilder.glass. Veggene i
        # delen tegnes i glassfargen, og src/07 setter stolper, losholt og brystning på alle kanter som ikke står mot hovedkroppen
        if d.get('glass') is not None:
            G = d['glass'] if isinstance(d['glass'], dict) else {}
            if not (d.get('felt_kilder') or {}).get('glass'):
                raise SystemExit(f"husark {id_}: del {n} («{d.get('navn')}») har glass uten felt_kilder.glass")
            y['glass'] = dict(ramme=list(G.get('ramme') or [242, 243, 240]), glass=list(G.get('glass') or [138, 152, 156]),
                              felt=round(float(G.get('felt', 0.9)), 2), brystning=round(float(G.get('brystning', 0.0)), 2),
                              bryst_farge=list(G.get('bryst_farge') or G.get('ramme') or [242, 243, 240]),
                              etasjer=[round(float(z), 2) for z in (G.get('etasjer') or [0.0])])
            # tette etasjer (PAG-1981, GEOMETRI 7 kodehull 1: Cicignongt. 7, glass bare i 2. etg): glass.tett = [z, …] er etasjene (samme
            # z som i etasjer) som er tett treverk i bryst_farge hele etasjen opp, ikke glass. Uten feltet er alle etasjer glass som før
            if G.get('tett'):
                t_ = [round(float(z), 2) for z in G['tett']]
                if not all(any(abs(z - e) < 0.05 for e in y['glass']['etasjer']) for z in t_):
                    raise SystemExit(f"husark {id_}: del {n} («{d.get('navn')}») glass.tett {t_} står ikke i glass.etasjer {y['glass']['etasjer']}")
                y['glass']['tett'] = t_
            y['vegg'] = list(y['glass']['glass'])
        # bunn (PAG-1974, CEO 27.11): delen henger over husets fot (karnapp på konsoll). Veggene tegnes fra fot + bunn til takfoten,
        # uten grunnmur under. Uten feltet står delen på foten som før (standard 0)
        if d.get('bunn'):
            if not 0 < float(d['bunn']) < float(d['takfot']) - 0.2:
                raise SystemExit(f"husark {id_}: del {n} («{d.get('navn')}») har bunn {d['bunn']} som ikke ligger mellom 0 og takfoten {d['takfot']}")
            y['bunn'] = round(float(d['bunn']), 2)
        if x.get('fasade_grunn'):
            y['fasade_grunn'] = x['fasade_grunn']
        # bånd på delen (PAG-1986, GEOMETRI 9 kodehull 1b: Raadhusgt. 18, båndet går over det åpne hjørnet): deler[].baand = {z, h,
        # farge, ut} | [..] | «hus» (husets hus.baand). Uten feltet har delen ikke bånd, som før
        if d.get('baand'):
            B_ = a['hus'].get('baand') if d['baand'] == 'hus' else d['baand']
            if not B_:
                raise SystemExit(f"husark {id_}: del {n} («{d.get('navn')}») baand «hus», men hus.baand står ikke")
            if not (d.get('felt_kilder') or {}).get('baand'):
                raise SystemExit(f"husark {id_}: del {n} («{d.get('navn')}») har baand uten felt_kilder.baand")
            y['baand'] = [dict(B_)] if isinstance(B_, dict) else [dict(b_) for b_ in B_]
        # åpningene som står på delens vegg (nærmere den enn hovedkroppens), følger delen: samme bygg som veggen de står i
        Ex, Eh = P.exterior, Polygon(x['p']).exterior
        mine = [w for w in x.get('vind') or [] if Ex.distance(Point(w[0], w[1])) <= 0.6
                and Ex.distance(Point(w[0], w[1])) < Eh.distance(Point(w[0], w[1])) - 0.05]
        if mine:
            x['vind'] = [w for w in x['vind'] if w not in mine]
            y['vind'] = mine
        if typ == 'mur' or under:
            y['flatt'] = 1
            if under:
                y['under_hovedtaket'] = 1
            if d.get('utenfor'):
                y['utenfor'] = 1      # mur utenfor omrisset (PAG-1977): omriss_dom regner den ikke med i omrisset før verktøyet
        else:
            y['tak2'], y['gavl2'], y['th'] = _husark_tak(y, dict(hus=dict(takfot=float(d['takfot']), mone=float(d['mone']), takform=d['takform'], knekk=d.get('knekk')), fasader=[]))
            y['takform'] = y['takform_lest'] = d['takform']['form']; y['sk'] = None
            _vegg_topp(y, d.get('vegg_topp'), id_, f"del {n}")
            # takarker og takvinduer på delen (OMRISS 4, PAG-1896): delen har ingen fasader, så stedet gis med en kant i delens omriss:
            # {kant: [[x, y], [x, y]] (takfoten, u regnes fra første punkt), u, inn (m inn fra kanten langs bakken), b, h, farge}
            for nokkel, felt_ in (('takarker', 'arker'), ('takvinduer', 'takvinduer')):
                if not d.get(nokkel):
                    continue
                ut_ = []
                for t in d[nokkel]:
                    (k0x, k0y), (k1x, k1y) = t['kant']
                    L = math.hypot(k1x - k0x, k1y - k0y); ex, ey = (k1x - k0x) / L, (k1y - k0y) / L
                    nx, ny = ey, -ex
                    if (P.centroid.x - (k0x + k1x) / 2) * nx + (P.centroid.y - (k0y + k1y) / 2) * ny > 0:
                        nx, ny = -nx, -ny   # normalen ut av delen
                    px, py = k0x + ex * t['u'] - nx * t['inn'], k0y + ey * t['u'] - ny * t['inn']
                    if nokkel == 'takarker':
                        zt = y['h'] + (tak_t(y, px, py) or 0) * y['th']
                        ut_.append([round(px, 2), round(py, 2), round(zt, 2), round(nx, 4), round(ny, 4), t['b'], t['h']] + _ark_farger(t))
                    else:
                        ut_.append([round(px, 2), round(py, 2), t['b'], t['h']])
                y[felt_] = ut_
            pi = [q for q in (x.get('piper') or []) if P.contains(Point(q[0], q[1]))]
            if pi:
                x['piper'] = [q for q in x['piper'] if q not in pi]
                y['piper'] = [[q[0], q[1], round(y['h'] + (tak_t(y, q[0], q[1]) or 0) * y['th'], 2)] + list(q[3:]) for q in pi]
        ut.append(y)
    return ut


# ---- veggfelt og tegn på fasaden (PAG-1758, Provianthusets gavl etter Vegars foto 22.11) ----
# Et felt er en flate i fasadens plan (u langs veggen, z over foten) i egen farge: gavlen i gul tegl, et teglbånd, gjenmurte vinduer.
# Et tegn er jernankre formet som tall og bokstaver (1674, kronet monogram): streker med tykkelse, tegnet mørkt og flatt på veggen.
# Alle feltene på en fasade gjøres om til flater som ikke ligger over hverandre (det som kommer senere i arket, vinner), så de
# står i samme plan 3,5 cm ut fra veggen uten å kjempe i dybden. Vinduene står 5 cm ut og ligger foran. src/07 tegner dem i husets
# sammenslåtte nett (fargen som attributt): ingen nye tegnekall.
TEGN = {   # streker i en boks 0..1 × 0..1 (y opp); lister av polylinjer
    '1': [[(0.3, 0.78), (0.6, 1.0), (0.6, 0.0)]],
    '6': [[(0.82, 0.9), (0.55, 1.0), (0.28, 0.88), (0.12, 0.6), (0.1, 0.32), (0.22, 0.08), (0.5, 0.0), (0.78, 0.08), (0.9, 0.3),
           (0.78, 0.52), (0.5, 0.58), (0.24, 0.5), (0.12, 0.36)]],
    '7': [[(0.08, 1.0), (0.92, 1.0), (0.38, 0.0)]],
    '4': [[(0.68, 0.0), (0.68, 1.0), (0.05, 0.32), (0.95, 0.32)]],
    'C5': [[(0.5 + 0.46 * math.cos(math.radians(a)), 0.5 + 0.5 * math.sin(math.radians(a))) for a in range(45, 320, 15)],
           [(0.74, 0.78), (0.44, 0.78), (0.4, 0.5), (0.6, 0.56), (0.72, 0.42), (0.7, 0.24), (0.52, 0.16), (0.38, 0.22)]],
    'krone': [[(0.08, 0.0), (0.92, 0.0), (0.92, 0.3), (1.0, 0.78), (0.76, 0.52), (0.63, 0.84), (0.5, 1.0), (0.37, 0.84), (0.24, 0.52),
               (0.0, 0.78), (0.08, 0.3), (0.08, 0.0)], [(0.08, 0.3), (0.92, 0.3)], [(0.5, 1.0), (0.5, 1.12)]],
}


def er_fasadefelt(e):
    """Tegn, og felt gitt med hjørner (u0/u1) eller som hele gavlen/vindskia (PAG-1758). Felt med u og b er Tøihusets pussede felt (PAG-1756)."""
    return e['form'] == 'tegn' or (e['form'] == 'felt' and 'u' not in e)


def _felt_poly(x, F, e, L):
    """Flaten et felt- eller tegn-element dekker, i fasadens (u, z)."""
    from shapely.geometry import Polygon, LineString, box
    from shapely.ops import unary_union
    if e['form'] == 'tegn':
        u0, u1, z0, z1 = e['u0'], e['u1'], e['z0'], e['z1']
        st = e.get('strek', 0.07)
        ls = [LineString([(u0 + (u1 - u0) * a, z0 + (z1 - z0) * b) for a, b in pl]) for pl in TEGN[e['tegn']]]
        return unary_union([l.buffer(st / 2, quad_segs=3) for l in ls])
    if e.get('gavl') or e.get('vindskie'):
        # gavlflaten opp til taket: takets underkant langs veggen, regnet fra takflatene slik kartet tegner dem
        (ax, ay), (ex, ey), (nx, ny), _ = _fasade_ramme(F)
        th = x.get('th') or 0.82; n = max(8, int(L / 0.25))
        topp = []
        for k in range(n + 1):
            u = L * k / n
            t = tak_t(x, ax + ex * u - nx * 0.08, ay + ey * u - ny * 0.08)
            topp.append((u, x['h'] + (t or 0) * th))
        if e.get('vindskie'):
            b = e.get('b', 0.3)
            ytre = [(u, z + 0.02) for u, z in topp]; indre = [(u, z - b) for u, z in reversed(topp)]
            return Polygon(ytre + indre).buffer(0).intersection(box(0, x['h'] - 0.05, L, 99))
        return Polygon([(0, e['z0']), (L, e['z0'])] + list(reversed(topp))).buffer(0).intersection(box(0, e['z0'], L, 99))
    return box(e['u0'], e['z0'], e['u1'], e['z1'])


def _felt_i_veggen(x, a, id_):
    """Felt står 3,5 cm ut fra fasadens linje (PAG-1981, GEOMETRI 7 kodehull 4: Kasernegt. 51 gavl_nv lå 0,32 m inne i huset og
    ble ikke sett). Stopp når fasadens linje ligger mer enn 3,5 cm innenfor den parallelle veggen i omrisset (hovedkroppen eller en
    del): rett venstre/hoyre til omrisset (verktoy/fasade_plan.py viser avviket)."""
    polys = [x['p']] + [d['omriss'] for d in a.get('deler') or [] if d.get('omriss') and d.get('type', 'hus') != 'bort']
    for F in a['fasader']:
        if not (any(er_fasadefelt(e) for e in F['elementer']) or F.get('vegg')) or not F.get('venstre') or not F.get('hoyre'):
            continue
        (ax, ay), (ex, ey), (nx, ny), L = _fasade_ramme(F)
        best = None
        for p in polys:
            for k in range(len(p)):
                q0, q1 = p[k], p[(k + 1) % len(p)]; Lk = math.hypot(q1[0] - q0[0], q1[1] - q0[1])
                if Lk < 0.5 or abs((q1[0] - q0[0]) * ex + (q1[1] - q0[1]) * ey) / Lk < math.cos(math.radians(10)):
                    continue
                s_ = sorted([(q0[0] - ax) * ex + (q0[1] - ay) * ey, (q1[0] - ax) * ex + (q1[1] - ay) * ey])
                if min(s_[1], L) - max(s_[0], 0) < 0.3 * min(L, Lk):
                    continue
                kx, ky = (q1[0] - q0[0]) / Lk, (q1[1] - q0[1]) / Lk
                d_ = [((qq[0] - q0[0]) * ky - (qq[1] - q0[1]) * kx) for qq in (F['venstre'], F['hoyre'])]
                sgn = 1 if (ky * nx - kx * ny) >= 0 else -1      # + = fasadens ende står utenfor kanten (langs n)
                d_ = [v * sgn for v in d_]
                if best is None or max(map(abs, d_)) < max(map(abs, best)):
                    best = d_
        if best is not None and min(best) < -0.035:
            raise SystemExit(f"husark {id_}: fasaden «{F['navn']}» ligger {-min(best):.2f} m inne i veggen (felt skjult); rett venstre/hoyre "
                             "til omrisset (verktoy/fasade_plan.py)")


def husark_veggfelt(x, a):
    """Feltene og tegnene i husarket -> [{a, e, n, ut, farge, ytre, hull}] for src/07 (ingen flater over hverandre)."""
    ut = []
    for F in a['fasader']:
        el = [e for e in F['elementer'] if er_fasadefelt(e)]
        if not el:
            continue
        (ax, ay), (ex, ey), (nx, ny), L = _fasade_ramme(F)
        P = [_felt_poly(x, F, e, L) for e in el]
        for k, (e, p) in enumerate(zip(el, P)):
            for q in P[k + 1:]:
                p = p.difference(q)
            for g in (getattr(p, 'geoms', None) or [p]):
                if g.is_empty or g.area < 1e-4 or g.geom_type != 'Polygon':
                    continue
                g = g.simplify(0.01)
                ut.append(dict(a=[round(ax, 3), round(ay, 3)], e=[round(ex, 5), round(ey, 5)], n=[round(nx, 5), round(ny, 5)],
                               ut=0.035, farge=list(e['farge']), tegl=1 if e.get('monster') == 'tegl' else 0,
                               ytre=[[round(u, 3), round(z, 3)] for u, z in list(g.exterior.coords)[:-1]],
                               hull=[[[round(u, 3), round(z, 3)] for u, z in list(r.coords)[:-1]] for r in g.interiors]))
    return ut


def _baand_liste(B):
    return [] if not B else ([dict(B)] if isinstance(B, dict) else [dict(b) for b in B])


def husark_baand_kanter(x, a, id_):
    """Bånd per fasade (PAG-1986, GEOMETRI 9 kodehull 1b: Kasernegt. 51, båndet er brunt på bakveggen der fotoet viser det lyst og
    lavere). fasader[].baand = {z, h, farge, ut} | [..] | [] (intet bånd på fasaden), med baand_kilde; valgfri baand_u = [u0, u1].
    Når én fasade har feltet, tegnes husets hus.baand som stykker langs hovedkroppens kanter (src/07: B.a, B.b, B.n), unntatt
    kantene en fasade med eget bånd dekker, og fasadens bånd langs fasaden. Uten feltet er båndet en ring rundt huset som før."""
    HB = _baand_liste(a['hus'].get('baand'))
    eg = []
    for F in a['fasader']:
        if 'baand' not in F:
            continue
        if not F.get('baand_kilde'):
            raise SystemExit(f"husark {id_}: fasaden «{F.get('navn')}» har baand uten baand_kilde")
        eg.append((F,) + _fasade_ramme(F))
    ut = []
    P = x['p']
    for k in range(len(P)):
        q0, q1 = P[k], P[(k + 1) % len(P)]; Lk = math.hypot(q1[0] - q0[0], q1[1] - q0[1])
        if Lk < 0.05:
            continue
        kx, ky = (q1[0] - q0[0]) / Lk, (q1[1] - q0[1]) / Lk
        dekket = False
        for F, (ax, ay), (ex, ey), (nx, ny), L in eg:
            if abs(kx * ex + ky * ey) < math.cos(math.radians(10)):
                continue
            mx, my = (q0[0] + q1[0]) / 2, (q0[1] + q1[1]) / 2
            if abs((mx - ax) * nx + (my - ay) * ny) > 0.3:
                continue
            s_ = sorted([(q0[0] - ax) * ex + (q0[1] - ay) * ey, (q1[0] - ax) * ex + (q1[1] - ay) * ey])
            if min(s_[1], L) - max(s_[0], 0) >= 0.5 * Lk:
                dekket = True; break
        if dekket:
            continue
        for B in HB:
            ut.append(dict(B, a=[round(q0[0], 3), round(q0[1], 3)], b=[round(q1[0], 3), round(q1[1], 3)]))
    for F, (ax, ay), (ex, ey), (nx, ny), L in eg:
        u0, u1 = F.get('baand_u') or (0.0, L)
        for B in _baand_liste(F['baand']):
            ut.append(dict(B, a=[round(ax + ex * u0, 3), round(ay + ey * u0, 3)], b=[round(ax + ex * u1, 3), round(ay + ey * u1, 3)],
                           n=[round(nx, 5), round(ny, 5)]))
    return ut


def husark_veggfarge(x, a, ys, id_):
    """Veggfarge per fasade (PAG-1986, GEOMETRI 9 kodehull 1a: Salamandergården N er hvitpusset, Voldgt. 11 har rødt panel mot
    gata og grå puss mot gården). fasader[].vegg = [r, g, b] med vegg_kilde; valgfritt vegg_u = [u0, u1] (bare den delen av
    fasaden), vegg_z0 (standard: sokkelens høyde) og vegg_monster «tegl». Fasaden får en flate i fargen fra z0 opp til taket
    (gavlen med) i den kroppen fasaden står på (hovedkroppen eller en del), 3,5 cm ut som de andre feltene og under dem (fasadens
    egne felt trekkes fra). Uten feltet har fasaden husets felles hus.vegg (eller delens deler[].vegg) som før."""
    from shapely.geometry import Polygon, Point, box
    from shapely.ops import unary_union
    ut = []
    kropper = [x] + [y for y in ys if y.get('p')]
    for F in a['fasader']:
        if not F.get('vegg'):
            continue
        if not F.get('vegg_kilde'):
            raise SystemExit(f"husark {id_}: fasaden «{F.get('navn')}» har vegg uten vegg_kilde")
        (ax, ay), (ex, ey), (nx, ny), L = _fasade_ramme(F)
        mp = Point(ax + ex * L / 2, ay + ey * L / 2)
        K = min(kropper, key=lambda y: Polygon(y['p']).exterior.distance(mp))
        th = K.get('th') or 0.82; n = max(8, int(L / 0.25))
        topp = []
        for j in range(n + 1):
            u = L * j / n
            t = tak_t(K, ax + ex * u - nx * 0.08, ay + ey * u - ny * 0.08) if not K.get('flatt') else None
            topp.append((u, float(K['h']) + (t or 0) * th))
        sk = (x.get('sokkel') or {}).get('h') or 0
        z0 = float(F['vegg_z0']) if F.get('vegg_z0') is not None else (round(float(sk), 3) if sk > 0.2 else 0.0)
        u0, u1 = F.get('vegg_u') or (0.0, L)
        g = Polygon([(0, z0), (L, z0)] + list(reversed(topp))).buffer(0).intersection(box(u0, z0, u1, 99))
        eg = [_felt_poly(x, F, e, L) for e in F['elementer'] if er_fasadefelt(e)]
        if eg:
            g = g.difference(unary_union(eg))
        for q in (getattr(g, 'geoms', None) or [g]):
            if q.is_empty or q.area < 1e-4 or q.geom_type != 'Polygon':
                continue
            q = q.simplify(0.01)
            ut.append(dict(a=[round(ax, 3), round(ay, 3)], e=[round(ex, 5), round(ey, 5)], n=[round(nx, 5), round(ny, 5)],
                           ut=0.035, farge=[int(c) for c in F['vegg']], tegl=1 if F.get('vegg_monster') == 'tegl' else 0,
                           ytre=[[round(u, 3), round(z, 3)] for u, z in list(q.exterior.coords)[:-1]],
                           hull=[[[round(u, 3), round(z, 3)] for u, z in list(r.coords)[:-1]] for r in q.interiors]))
    return ut


def husark_plattform(Pl):
    """Plattformen foran gavlen (Provianthusets kanonplattform): dekke, senket stripe, brystning med pilarer og kjetting, benk,
    kanoner. Tallene står i arket (modellmeter, z over kartets nullplan); src/07 tegner dem i husets nett."""
    from shapely.geometry import Polygon
    P = Polygon(Pl['p']).buffer(0)
    out = dict(Pl)
    S = Pl.get('stripe')
    if S:
        a, b = S['langs']; L = math.hypot(b[0] - a[0], b[1] - a[1]); ex, ey = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        nx, ny = S['inn']; w = S['b']
        st = Polygon([(a[0] - ex * 2, a[1] - ey * 2), (b[0] + ex * 2, b[1] + ey * 2), (b[0] + ex * 2 + nx * w, b[1] + ey * 2 + ny * w),
                      (a[0] - ex * 2 + nx * w, a[1] - ey * 2 + ny * w)]).intersection(P)
        out['stripe_p'] = [[round(u, 3), round(v, 3)] for u, v in list(st.exterior.coords)[:-1]]
        d = P.difference(st)
        d = max(getattr(d, 'geoms', [d]), key=lambda g: g.area)
        out['dekke_p'] = [[round(u, 3), round(v, 3)] for u, v in list(d.exterior.coords)[:-1]]
    else:
        out['dekke_p'] = Pl['p']
    return out


def tak_t(x, px, py):
    """Takets høyde over gesims (før takhelningen th) i punktet, fra takflatene (tak2, ellers sk); høyeste flate over punktet.
    None når huset ikke har takflater."""
    flater = x.get('tak2') or x.get('sk')
    if not flater:
        return None
    best = 0.0
    for f in flater:
        if len(f) < 3:
            continue
        xs, ys = [q[0] for q in f], [q[1] for q in f]
        if not (min(xs) - 0.05 <= px <= max(xs) + 0.05 and min(ys) - 0.05 <= py <= max(ys) + 0.05):
            continue
        inne = False                                  # punkt i polygon (strålemetoden), med 5 cm slingring i kantene
        for k in range(len(f)):
            (x1, y1), (x2, y2) = f[k][:2], f[k - 1][:2]
            if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1 + 1e-12) + x1:
                inne = not inne
        if not inne:
            continue
        import numpy as np
        A = np.array([[q[0], q[1], 1] for q in f]); z = np.array([q[2] for q in f])
        k_ = np.linalg.lstsq(A, z, rcond=None)[0]
        best = max(best, float(k_[0] * px + k_[1] * py + k_[2]))
    return best


KNEKK = dict(t_brudd=0.9, nedre_grader=70.0, ovre_grader=25.0)   # knekktak (mansard): bratt nedre del 0,9 m inn, slakt over


def _klipp(f, a, b, c):
    """Polygonet f (punkter [x, y, z]) klippet til halvplanet a*x + b*y <= c (Sutherland–Hodgman)."""
    ut = []
    for k in range(len(f)):
        p, q = f[k - 1], f[k]
        fp, fq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if fq <= 1e-9:
            if fp > 1e-9:
                t = fp / (fp - fq); ut.append([p[i] + (q[i] - p[i]) * t for i in range(3)])
            ut.append(list(q))
        elif fp <= 1e-9:
            t = fp / (fp - fq); ut.append([p[i] + (q[i] - p[i]) * t for i in range(3)])
    return ut


def knekktak(tak2, th, tb=None, zf=None):
    """Knekktak (mansard) av et vanlig tak: hver takflate (z = t, avstand inn fra takfoten, lineær over flaten) deles langs
    t = t_brudd; høyden blir bratt (nedre_grader) opp til bruddet og slak (ovre_grader) over. Høydene lagres slik kartet
    tegner dem (z·th), så alle verktøy og src/07 tegner knekktaket uten egen kode."""
    import math
    k1, k2 = math.tan(math.radians(KNEKK['nedre_grader'])), math.tan(math.radians(KNEKK['ovre_grader']))
    tb = KNEKK['t_brudd'] if tb is None else tb
    # zf: målt knekk fra husarket (_husark_tak: t -> høyde/th); ellers standardvinklene (modellens knekktak, ikke lest)
    z = zf or (lambda t: (k1 * t if t <= tb else k1 * tb + k2 * (t - tb)) / th)
    ut = []
    for f in tak2:
        if len(f) < 3:
            continue
        import numpy as np
        A = np.array([[q[0], q[1], 1.0] for q in f]); kz = np.linalg.lstsq(A, np.array([q[2] for q in f]), rcond=None)[0]
        a, b, c0 = float(kz[0]), float(kz[1]), float(kz[2])
        if abs(a) + abs(b) < 1e-9:
            ut.append([[q[0], q[1], z(q[2])] for q in f]); continue
        for del_ in (_klipp(f, a, b, tb - c0), _klipp(f, -a, -b, -(tb - c0))):
            if len(del_) >= 3:
                ut.append([[round(q[0], 3), round(q[1], 3), round(z(a * q[0] + b * q[1] + c0), 3)] for q in del_])
    return ut


def til_monet(x, px, py):
    """Pipa står på mønet (Vegar 29.10: «pipene skal plasseres på toppen av taket»): fra punktet oppover takflaten til
    flatens øverste kant (mønet), 0,25 m inn. Punktet beholdes når huset ikke har takflater eller punktet ikke står på dem."""
    import numpy as np
    flater = x.get('tak2') or x.get('sk')
    if not flater:
        return px, py
    for f in flater:
        if len(f) < 3:
            continue
        xs, ys = [q[0] for q in f], [q[1] for q in f]
        if not (min(xs) - 0.05 <= px <= max(xs) + 0.05 and min(ys) - 0.05 <= py <= max(ys) + 0.05):
            continue
        inne = False
        for k in range(len(f)):
            (x1, y1), (x2, y2) = f[k][:2], f[k - 1][:2]
            if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1 + 1e-12) + x1:
                inne = not inne
        if not inne:
            continue
        A = np.array([[q[0], q[1], 1] for q in f]); kz = np.linalg.lstsq(A, np.array([q[2] for q in f]), rcond=None)[0]
        g = np.array(kz[:2]); ng = np.linalg.norm(g)
        if ng < 1e-6:
            return px, py                       # flatt
        g = g / ng; best = None
        for k in range(len(f)):                  # strålen oppover flaten mot kantene
            a = np.array(f[k - 1][:2], float); b = np.array(f[k][:2], float); e = b - a
            M = np.array([[g[0], -e[0]], [g[1], -e[1]]])
            if abs(np.linalg.det(M)) < 1e-9: continue
            t, s_ = np.linalg.solve(M, a - np.array([px, py]))
            if t > 1e-6 and -1e-6 <= s_ <= 1 + 1e-6 and (best is None or t < best):
                best = t
        if best is None:
            return px, py
        t = max(0.0, best - 0.25)
        return round(float(px + g[0] * t), 2), round(float(py + g[1] * t), 2)
    return px, py


def sokkel_etasje(x):
    """Sokkel som er en hel etasje (02.11, avvik A10): sokkel.etasje = steinen går fra bakken til underkant av vinduene i
    andre etasje (første vindusrad over den nederste); sokkel.hele = hele veggen er stein. Høyden regnes her hver gang,
    så den følger vinduene og høyden; et tall i sokkel.h overstyres. Ett vindusrad: hele veggen."""
    s = x.get('sokkel')
    if not s or not (s.get('etasje') or s.get('hele')):
        return
    h = float(x.get('h') or 0)
    if s.get('etasje'):
        v0 = sorted((v[2], v[8]) for v in (x.get('vind') or []) if v[9] == 0 and v[8] >= 0.8)
        rader = []
        for z, vh in v0:
            if rader and z - rader[-1][0][0] <= 1.0: rader[-1].append((z, vh))
            else: rader.append([(z, vh)])
        rader = [r for r in rader if len(r) >= 2] or rader
        ny = round(min(z - vh / 2 for z, vh in rader[1]), 2) if len(rader) >= 2 else h
    else:
        ny = h
    x['sokkel'] = dict(s, h=round(min(ny, h), 2))


def hoyden_styrer(data, grunn):
    """Høyden er grunnlaget for alt som står på huset (24.10).
    Piper og arker står på taket: høyden deres regnes alltid fra takflatene og husets høyde (h + t·th, samme formel som kartet
    tegner taket med), så de følger med når h, th eller taket endres, uansett om posisjonen kommer fra grunndata eller rettelse
    (29.10: arker havnet på −2,08 m fordi en rettelse var regnet mot ny høyde og så flyttet en gang til). Hus uten takflater
    flyttes som før, med høydeendringen. Vinduer som ikke lenger får plass under gesimsen (overkant over h - 0,3 m) tas ut."""
    for j, x in enumerate(data['bygg']):
        g = grunn[j] if j < len(grunn) else x
        if x.get('takform') == 'knekk' and x.get('tak2') and not x.get('_knekk'):
            x['tak2'] = knekktak(x['tak2'], x.get('th') or 0.82); x['_knekk'] = True
        h0, h1 = g.get('h', 0), x.get('h', 0); th = x.get('th') or 0.82; f = th / 0.82
        CAP = 7.5 * th / 0.82 if not x.get('tak2') else 1e9
        for felt in ('piper', 'arker'):
            if not x.get(felt):
                continue
            ny = []
            for q in x[felt]:
                if felt == 'piper' and not x.get('piper_fri'):
                    q = list(til_monet(x, q[0], q[1])) + list(q[2:])
                t = tak_t(x, q[0], q[1])
                if t is not None:
                    z = round(h1 + min(t * th, CAP), 2)
                elif abs(h1 - h0) >= 0.05 or abs(f - 1) >= 0.01:
                    z = round(h1 + (q[2] - h0) * f, 2) if q[2] > h0 else round(q[2] + h1 - h0, 2)
                else:
                    z = q[2]
                ny.append([q[0], q[1], z] + list(q[3:]))
            x[felt] = ny
        # vinduer over takfoten (02.11, A13): en rettelse lest mot en eldre, høyere høyde (v33 og grunnmuren før høydene ble målt)
        # beholdt radene over gesimsen, og de stod ute i lufta over takfoten (Det grundmurede provianthus: rader på 7,6 m, h 6,0).
        # Vinduer i arker (innen 1,5 m fra en ark) og takvinduer (typ 3) står over gesimsen med vilje.
        if x.get('vind') and not x.get('kirke'):
            ark = x.get('arker') or []
            x['vind'] = [v for v in x['vind'] if v[9] == 3 or v[2] + v[8] / 2 <= h1 - 0.1
                         or any(math.hypot(v[0] - a[0], v[1] - a[1]) < 1.5 for a in ark)]
        sokkel_etasje(x)
        if abs(h1 - h0) < 0.05 and abs(f - 1) < 0.01:
            continue
        if x.get('vind') and x['vind'] is g.get('vind'):   # vinduer satt med egen rettelse er allerede lest mot målt høyde (v33)
            x['vind'] = [v for v in x['vind'] if v[2] + v[8] / 2 <= x['h'] - 0.3]
    return data


def koble_til_plass(data):
    """Koblinger lagres som id (bygg_id). Tegnekoden i src/ jobber med plass i lista, så bygget får plassen her, ved bygging."""
    plass = indeks(data['bygg'])
    for emne in ('porter', 'legende'):
        for x in data.get(emne, []):
            bid = x.get('bygg_id')
            if bid is None:
                x['bygg'] = None
                continue
            if bid not in plass:
                raise SystemExit(f"{emne} peker på bygg som ikke finnes: {bid}")
            x['bygg'] = plass[bid]
    legg_paa_innhold(data)
    return data


# Innhold per hus (OPPGAVE5): navn, byggeår, historie, bruk i dag. Skrivers kildefestede tekst, redigert i
# kilder/bygg-innhold.json (utenfor data/, så reglenes rettelseslag ikke rører den). Leservei: datalaget leser fila og
# legger innhold på bygget her, nøklet på id — kartet får det gjennom byggekjeden, ikke hardkodet i data/bygg.json.
INNHOLD_FELT = ('navn', 'byggeaar', 'historie', 'bruk_i_dag')

# Stiene som går inn i bygget. Siste commit som rører en av dem er <meta name="kilde"> (bygg.py), sperren i publiser.sh og
# regelrapporten (regler/kjor.py, 09). kilder/ og verktoy/ kom med 07.12 (PAG-2116): bygg-innhold.json, spokelser.json og
# bygg_maalt.py går inn i bygget, men endret ikke hashen, så to ulike bygg kunne få samme kilde.
KILDE_STIER = ('src', 'data', 'regler', 'bygg.py', 'datalag.py', 'assets', 'kilder', 'verktoy', 'VERSJON')


def innhold_hus():
    """{id: {felt: {verdi, kilder[]}}} fra kilder/bygg-innhold.json. Regel 49 leser samme fil herfra, så leservei og
    kildesjekk bruker ett sted. Tom hvis fila ikke finnes (byggekjeden skal gå uten innhold også)."""
    p = os.path.join(ROT, 'kilder', 'bygg-innhold.json')
    if not os.path.exists(p):
        return {}
    return json.load(open(p, encoding='utf8')).get('hus', {})


def legg_paa_innhold(data):
    """Legger innhold per hus på bygget det hører til (id). Bare felt med verdi tas med — tomme felt vises ikke, så
    kortet ser ferdig ut med bare det som finnes. Kildene (kilder[]) følger ikke med til kartet; de leses av regel 49."""
    ind = indeks(data['bygg'])
    for id_, h in innhold_hus().items():
        i = ind.get(id_)
        if i is None:
            continue
        felt = {k: h[k]['verdi'] for k in INNHOLD_FELT
                if isinstance(h.get(k), dict) and h[k].get('verdi')}
        if felt:
            data['bygg'][i]['innhold'] = felt
    return data


def skriv_rettelser(rettelser):
    """Én linje per rettelse (lett å lese og å se i git). Alle verktøy som lager rettelser, skriver med denne."""
    with open(os.path.join(ROT, 'data', 'rettelser.json'), 'w', encoding='utf8') as f:
        f.write('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in rettelser) + '\n]\n')


def veiflater(data, forenkle=0.05):
    """Veibåndene (landskap.veier) smeltet sammen til én flate per dekke, for src/08 (06.11, Vegar: «veiene er laget som et
    lappeteppe som går over hverandre»). Hvert bånd ble tegnet for seg, med egen høyde der det lå: der to bånd møttes, svingte
    eller krysset, lå det ene noen centimeter over det andre, og streken (src/01) tegnet kanten til hvert bånd tvers over veien.
    Nå: én flate per gruppe (samme gruppene og fargene som før), og en gruppe som ligger over en annen i tegningen trekkes ut av
    den under, så ingen flater ligger dobbelt. Brosteinen (grunnen, flatene og båndene) er én flate, gruppe B.
    Bruer (b) og deler som ligger over 0,5 m tegnes fortsatt som bånd med sider. Kanten deles opp så den følger
    terrenget (i src/08). Ut: {gruppe: [[ytterkant, hull …], …]}."""
    from shapely.geometry import LineString, Polygon, MultiPolygon
    from shapely.ops import unary_union

    def gruppe(v):
        f = v.get('flate')
        return 'B' if f == 'brostein' else 'H' if f == 'heller' else 'U' if f == 'grus' else 'G' if v.get('k') == 'gang' else 'K'
    biter = {}
    for v in data.get('landskap', {}).get('veier', []):
        if v.get('b') or len(v.get('p', [])) < 2 or any(p[2] > 0.5 for p in v['p']):
            continue
        l = LineString([(p[0], p[1]) for p in v['p']])
        if l.length < 0.01:
            continue
        biter.setdefault(gruppe(v), []).append(l.buffer(v['w'] / 2, quad_segs=4, cap_style='flat', join_style='round'))
    flater = {g: unary_union(b).buffer(0) for g, b in biter.items()}
    # brostein: grunnen (data/brostein), brosteinsflatene (flater typ brostein) og brosteinsbåndene i veiene er samme stein og
    # blir én flate. Hver for seg lå de kant i kant med glipper der festningsterrenget stakk fram som grønne streker
    # (plassen innenfor Voldporten, Vegar 06.11). Glipper smalere enn 1,2 m lukkes (de var opptil 0,4 m).
    B = list(biter.get('B', []))
    if len(data.get('brostein') or []) > 2:
        B.append(Polygon(data['brostein']).buffer(0))
    B += [Polygon(f['p']).buffer(0) for f in data.get('flater', []) if f.get('typ') == 'brostein' and not f.get('skjul') and len(f.get('p', [])) > 2]
    if B:
        flater['B'] = unary_union(B).buffer(0.6, join_style='mitre').buffer(-0.6, join_style='mitre')
    # grus- og helleflatene (src/17) har samme farge som grus- og hellebåndene: der de dekker hverandre, tegnes bare flaten
    for g, typ in (('U', 'grus'), ('H', 'heller')):
        fl = [Polygon(f['p']).buffer(0) for f in data.get('flater', []) if f.get('typ') == typ and not f.get('skjul') and len(f.get('p', [])) > 2]
        if g in flater and fl:
            flater[g] = flater[g].difference(unary_union(fl))
    over = None   # tegnerekkefølgen i src/08 (polygonOffset): grus over heller over gangvei over kjørevei over brostein
    for g in ('U', 'H', 'G', 'K', 'B'):
        if g not in flater:
            continue
        if over is not None:
            flater[g] = flater[g].difference(over)
        over = flater[g] if over is None else over.union(flater[g])

    def ring(r):   # kanten deles opp i src/08 (til terrengrutenettet), ikke her: dataene er med i siden
        return [[round(x, 2), round(y, 2)] for x, y in list(r.coords)[:-1]]
    ut = {}
    for g, f in flater.items():
        f = f.simplify(forenkle)
        deler = f.geoms if isinstance(f, MultiPolygon) else [f] if isinstance(f, Polygon) else [x for x in getattr(f, 'geoms', []) if isinstance(x, Polygon)]
        ut[g] = [[ring(d.exterior)] + [ring(h) for h in d.interiors if Polygon(h).area > 0.05] for d in deler if d.area > 0.2]
    return ut
