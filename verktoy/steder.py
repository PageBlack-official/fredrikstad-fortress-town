#!/usr/bin/env python3
"""Steder i Gamlebyen til søket og kategoriene (Vegar 05.11: «parkering, steder å spise, kultur»): data/steder.json.

Kilder (KILDER.md):
  - OpenStreetMap via Overpass (ODbL, «© OpenStreetMap-bidragsytere»): spisesteder, kafeer, barer, butikker, museer, kultur,
    overnatting, toaletter, severdigheter. Råsvaret ligger i kilder/osm-steder.json (hentet <dato>, se feltet «hentet»).
  - Fredrikstad kommune, TekniskDrift/Parkering: parkeringsplassene (data/parkering.json, allerede i kartet).
  - Brønnøysundregistrene: virksomhetene med adresse i et bygg (data/virksomheter.json).
  - Kartbrosjyren til Visit Fredrikstad (2015): severdighetene med nummer (data/legende.json).
  - Fredrikstad kommune, Kulturminneplanen (BSU/Kulturminneplan_kommunekart/MapServer/19, «Alle kulturminner samlet», tips fra Vegar
    05.11): kulturminnene med verdi (nasjonal/regional/lokal), vern og lenke til kommunens vedlegg. Råsvaret: kilder/kulturminner.json.
    python3 verktoy/steder.py kulturminner henter det på nytt.
Hvert sted kobles til bygget det står i (punktet i grunnrisset), så kortet kan vise det og kameraet kan fly dit.

  python3 verktoy/steder.py hent     henter OSM-svaret (Overpass) til kilder/osm-steder.json
  python3 verktoy/steder.py bygg     lager data/steder.json fra kildene
  python3 verktoy/steder.py spokelser   legger bare spøkelsene (kilder/spokelser.json) inn i data/steder.json
Regel 47 passer på at hvert sted har kategori, plass i modellen og kilde.
"""
import json, math, os, re, sys, datetime, urllib.request, urllib.parse
ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT)
import datalag

BBOX = (59.198, 10.940, 59.212, 10.966)   # sør, vest, nord, øst: Gamlebyen med Isegran, Cicignon og kaia
SPORRING = ('[out:json][timeout:90];(' + ''.join(f'nwr({BBOX[0]},{BBOX[1]},{BBOX[2]},{BBOX[3]}){f};' for f in [
    '[amenity~"restaurant|cafe|bar|pub|fast_food|ice_cream|toilets|museum|arts_centre|theatre|cinema|library|place_of_worship|community_centre|events_venue|townhall"]',
    '[tourism]', '[shop]', '[historic]', '[leisure~"park|marina"]', '[craft]']) + ');out center tags;')

# kategoriene i søket, i rekkefølgen de vises
KATEGORIER = [
    ('spise', 'Spise og drikke'), ('kultur', 'Kultur og museer'), ('se', 'Severdigheter'), ('spokelse', 'Spøkelser'), ('kulturminne', 'Kulturminner'), ('handle', 'Butikker og verksteder'),
    ('sove', 'Overnatting'), ('parkering', 'Parkering'), ('toalett', 'Toalett'),
]

def kategori_osm(t):
    a, tu, h = t.get('amenity', ''), t.get('tourism', ''), t.get('historic', '')
    if a in ('restaurant', 'cafe', 'bar', 'pub', 'fast_food', 'ice_cream'): return 'spise'
    if a == 'toilets': return 'toalett'
    if a in ('museum', 'arts_centre', 'theatre', 'cinema', 'library', 'community_centre', 'events_venue') or tu in ('museum', 'gallery'): return 'kultur'
    if tu in ('hotel', 'guest_house', 'hostel', 'apartment', 'motel', 'camp_site'): return 'sove'
    if t.get('shop') or t.get('craft'): return 'handle'
    if tu in ('attraction', 'viewpoint', 'artwork') or h or a == 'place_of_worship' or t.get('leisure') == 'park': return 'se'
    return None

TYPE_NAVN = {'restaurant': 'Restaurant', 'cafe': 'Kafé', 'bar': 'Bar', 'pub': 'Pub', 'fast_food': 'Gatekjøkken', 'ice_cream': 'Iskrem',
             'museum': 'Museum', 'arts_centre': 'Kunstsenter', 'theatre': 'Teater', 'cinema': 'Kino', 'library': 'Bibliotek',
             'gallery': 'Galleri', 'hotel': 'Hotell', 'guest_house': 'Gjestehus', 'hostel': 'Vandrerhjem', 'apartment': 'Leilighet',
             'toilets': 'Toalett', 'place_of_worship': 'Kirke', 'attraction': 'Severdighet', 'viewpoint': 'Utsiktspunkt', 'artwork': 'Kunstverk',
             'city_gate': 'Byport', 'memorial': 'Minnesmerke', 'castle': 'Festning', 'monument': 'Monument', 'public_bookcase': 'Bokskap',
             'community_centre': 'Kulturhus', 'events_venue': 'Arrangementssted', 'camp_site': 'Camping', 'park': 'Park', 'marina': 'Småbåthavn',
             'yes': 'Historisk bygg', 'building': 'Historisk bygg', 'fort': 'Festningsverk', 'ruins': 'Ruin', 'cannon': 'Kanon', 'boundary_stone': 'Grensestein'}
BUTIKK = {'clothes': 'Klær', 'gift': 'Gaver og interiør', 'hairdresser': 'Frisør', 'art': 'Kunst', 'antiques': 'Antikk', 'bakery': 'Konditori',
          'bicycle': 'Sykkelverksted', 'jeweller': 'Smykker', 'convenience': 'Dagligvare', 'supermarket': 'Dagligvare', 'shoemaker': 'Skomaker',
          'wool': 'Garn', 'kiosk': 'Kiosk', 'books': 'Bøker', 'second_hand': 'Bruktbutikk', 'interior_decoration': 'Interiør', 'florist': 'Blomster'}
UTELATT_BUTIKK = {'funeral_directors', 'trade', 'doityourself'}   # ikke steder en besøkende leter etter

def hent():
    data = urllib.parse.urlencode({'data': SPORRING}).encode()
    for url in ('https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter'):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, data=data, headers={'User-Agent': 'Gamlebyen-kart/1.0'}), timeout=120)
            j = json.loads(r.read()); j['hentet'] = datetime.date.today().isoformat(); j['url'] = url
            json.dump(j, open(os.path.join(ROT, 'kilder', 'osm-steder.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
            print('hentet', len(j['elements']), 'fra', url); return
        except Exception as e:
            print('feil', url, e)
    sys.exit('Overpass svarte ikke')

def i_polygon(x, y, p):
    inn = False; j = len(p) - 1
    for i in range(len(p)):
        xi, yi = p[i]; xj, yj = p[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi: inn = not inn
        j = i
    return inn

def bygg_for(x, y, bygg):
    for b in bygg:
        if b.get('skjul') or not b.get('p'): continue
        if i_polygon(x, y, b['p']): return b['id']
    return None


enkel = lambda n: ''.join(c for c in __import__('unicodedata').normalize('NFD', (n or '').lower().replace('&', 'og')) if c.isalnum())   # «kro & stue» = «kro og stue»

# ---- lista viser hvert sted én gang (Vegar 06.11: Parkering-lista hadde samme gate to og tre ganger) ----
GATE_CACHE = os.path.join(ROT, 'kilder', 'gatenavn-kartverket.json')

def gatenavn(navn):
    """Gatenavnet slik Kartverket skriver det (kommunens parkeringslag har skrivefeil, f.eks. «Labratoriegaten»). Svarene lagres i
    kilder/gatenavn-kartverket.json, så bygget går uten nett etter første gang. Navn som ikke er en gate (Kongstenhallen), står urørt."""
    c = json.load(open(GATE_CACHE, encoding='utf8')) if os.path.exists(GATE_CACHE) else {}
    if navn not in c:
        def sok(**q):
            url = 'https://ws.geonorge.no/adresser/v1/sok?' + urllib.parse.urlencode({'kommunenummer': '3107', 'treffPerSide': 1, **q})
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'sot-steder'}), timeout=20) as r: return json.load(r)
        try:
            if sok(adressenavn=navn)['metadata']['totaltAntallTreff']: c[navn] = navn
            else:
                a = sok(sok=navn, fuzzy='true')['adresser']; n = a[0]['adressenavn'] if a else navn
                import difflib
                c[navn] = n if difflib.SequenceMatcher(None, navn.lower(), n.lower()).ratio() >= 0.85 else navn
        except Exception: return navn
        json.dump(c, open(GATE_CACHE, 'w', encoding='utf8'), ensure_ascii=False, indent=1, sort_keys=True)
    return c[navn]

def rydd_parkering(steder):
    """«Gate - beboerparkering» blir navn «Gate», type «Beboerparkering»; gatenavn rettes etter Kartverket (også i «A/B»);
    plasser uten gatenavn («For beboere med p-kort») får navnet til nærmeste parkering innen 150 m."""
    P = [s for s in steder if s['kategori'] == 'parkering']
    for s in P:
        m = re.match(r'(.*?)\s*-\s*beboerparkering\s*$', s['navn'], re.I)
        if m: s['navn'], s['type'] = m.group(1).strip(), 'Beboerparkering'
        elif re.search(r'beboere|p-kort', s['navn'], re.I): s['type'] = 'Beboerparkering'; s['uten_navn'] = True
        else: s['navn'] = '/'.join(gatenavn(d.strip()) for d in s['navn'].split('/'))
        if m: s['navn'] = gatenavn(s['navn'])
    for s in P:
        if s.pop('uten_navn', False):
            n = min((o for o in P if o is not s and 'uten_navn' not in o), key=lambda o: math.hypot(o['x'] - s['x'], o['y'] - s['y']), default=None)
            s['navn'] = n['navn'] if n and math.hypot(n['x'] - s['x'], n['y'] - s['y']) < 150 else 'Beboerparkering'
        if s.get('merknad'): s['merknad'] = re.sub(r'\s+', ' ', s['merknad']).strip()
        s['navn'] = re.sub(r'\s*\(takstgruppe[^)]*\)', '', s['navn'], flags=re.I).strip()   # kommunens interne takstnummer, ikke et navn

def slaa_sammen(steder):
    """Samme kategori, navn og type = ett sted i lista, med alle plassene i «punkter» (kartet setter en nål på hver, og kortet viser
    merknaden til plassen du trykket på: to plasser i samme gate kan ha ulike regler). Stedet i lista står på plassen nærmest midten."""
    grupper = {}
    for s in steder:   # parkering: én linje per gate, typene (beboer, forflytningshemmede, el-bil …) står på hver plass
        grupper.setdefault((s['kategori'], enkel(s['navn'])) if s['kategori'] == 'parkering' else (s['kategori'], enkel(s['navn']), s.get('type')), []).append(s)
    ut = []
    for g in grupper.values():
        if len(g) == 1: ut.append(g[0]); continue
        cx, cy = sum(s['x'] for s in g) / len(g), sum(s['y'] for s in g) / len(g)
        g.sort(key=lambda s: math.hypot(s['x'] - cx, s['y'] - cy))
        a = dict(g[0])
        typer = []
        for s in g:
            if s.get('type') not in typer: typer.append(s.get('type'))
        if len(typer) > 1:   # «Parkering, beboer, forflytningshemmede»: fast rekkefølge, kortord etter det første
            KORT = {'Parkering': 'parkering', 'Grønn sone': 'grønn sone', 'Beboerparkering': 'beboer', 'Parkering forflytningshemmede': 'forflytningshemmede', 'Parkering el-bil': 'el-bil'}
            typer.sort(key=lambda t: list(KORT).index(t) if t in KORT else 99)
            o = ', '.join(KORT.get(t, t.lower()) for t in typer); a['type'] = o[0].upper() + o[1:]
        a['punkter'] = [{k: s[k] for k in ('id', 'x', 'y', 'type', 'merknad', 'bygg_id', 'kilde_url') if s.get(k) is not None} for s in g]
        ut.append(a)
    return ut

def bygg():
    osm = json.load(open(os.path.join(ROT, 'kilder', 'osm-steder.json'), encoding='utf8'))
    data = datalag.alle()
    bygg = data['bygg']
    global UT
    xs = [p[0] for b in bygg if b.get('p') and not b.get('skjul') for p in b['p']]; ys = [p[1] for b in bygg if b.get('p') and not b.get('skjul') for p in b['p']]
    UT = (min(xs) - 25, max(xs) + 25, min(ys) - 25, max(ys) + 25)
    enkel = lambda n: ''.join(c for c in __import__('unicodedata').normalize('NFD', n.lower().replace('&', 'og')) if c.isalnum())   # «kro & stue» = «kro og stue»
    steder, sett = [], set()
    for e in osm['elements']:
        t = e.get('tags', {}); navn = t.get('name')
        lat, lon = (e.get('lat'), e.get('lon')) if e['type'] == 'node' else (e.get('center', {}).get('lat'), e.get('center', {}).get('lon'))
        k = kategori_osm(t)
        if lat is None or not k: continue
        if not navn and k not in ('toalett',): continue
        x, y = datalag.til_modell(lon, lat)
        butikk = t.get('shop') or t.get('craft')
        if butikk in UTELATT_BUTIKK: continue
        x, y = datalag.til_modell(lon, lat)
        if not (UT[0] <= x <= UT[1] and UT[2] <= y <= UT[3]): continue   # bare det kartet tegner (utenfor papirkanten ville nåla stått på blankt papir)
        typ = t.get('amenity') or t.get('tourism') or t.get('historic') or t.get('leisure')
        typnavn = BUTIKK.get(butikk, 'Butikk') if butikk and k == 'handle' else TYPE_NAVN.get(typ, (typ or '').replace('_', ' ').capitalize())
        s = {'id': f"osm-{e['type'][0]}{e['id']}", 'navn': navn or 'Toalett', 'kategori': k, 'type': typnavn,
             'x': round(x, 1), 'y': round(y, 1), 'bygg_id': bygg_for(x, y, bygg),
             'kilde': 'OpenStreetMap', 'kilde_url': f"https://www.openstreetmap.org/{e['type']}/{e['id']}", 'hentet': osm.get('hentet')}
        for felt, osmfelt in (('aapent', 'opening_hours'), ('nettside', 'website'), ('telefon', 'phone'), ('adresse', None)):
            if osmfelt and t.get(osmfelt): s[felt] = t[osmfelt]
        if t.get('contact:website') and 'nettside' not in s: s['nettside'] = t['contact:website']
        if t.get('addr:street'): s['adresse'] = f"{t['addr:street']} {t.get('addr:housenumber', '')}".strip()
        if t.get('cuisine'): s['mat'] = t['cuisine'].replace(';', ', ').replace('_', ' ')
        if t.get('wheelchair') in ('yes', 'limited'): s['rullestol'] = t['wheelchair']
        if k == 'se' and enkel(s['navn']) == 'gamlebyen': continue   # hele byen er ikke et sted i byen
        # samme navn i samme bygg eller innen 60 m = ett sted (OSM har noen dobbelt, f.eks. «Cube8 Cafe» og «CUBE8 CAFÉ»); det med bygg vinner
        lik = next((o for o in steder if o['kilde'] == 'OpenStreetMap' and enkel(o['navn']) == enkel(s['navn']) and k != 'toalett'
                    and ((s['bygg_id'] and o['bygg_id'] == s['bygg_id']) or math.hypot(o['x'] - x, o['y'] - y) < 60)), None)
        if lik:
            if not lik['bygg_id'] and s['bygg_id']: steder[steder.index(lik)] = {**s, **{f: lik[f] for f in ('aapent', 'nettside', 'telefon') if lik.get(f) and not s.get(f)}}
            continue
        steder.append(s)
    # Vegars liste (kilder/steder-vegar.json, 06.11): adressen fra Enhetsregisteret, plassen fra Kartverkets adressepunkt. Den vinner over
    # OSM-oppføringen med samme navn i nærheten; to steder på samme adresse får hver sin side av punktet så nålene ikke dekker hverandre.
    vp = os.path.join(ROT, 'kilder', 'steder-vegar.json')
    if os.path.exists(vp):
        V = json.load(open(vp, encoding='utf8')); brukt = {}
        for v in V['steder']:
            if 'lat' not in v: continue
            x, y = datalag.til_modell(v['lon'], v['lat']); n = brukt.get(v['adresse'], 0); brukt[v['adresse']] = n + 1
            if n: x += 5 * n; y -= 3 * n
            if not (UT[0] <= x <= UT[1] and UT[2] <= y <= UT[3]): continue
            steder[:] = [o for o in steder if not (o['kilde'] == 'OpenStreetMap' and enkel(o['navn']) == enkel(v['navn']) and math.hypot(o['x'] - x, o['y'] - y) < 150)]   # samme navn i Gamlebyen = samme sted; Brreg/Kartverket vinner over OSM-punktet
            ny = {'id': 'pb-' + (v.get('orgnr') or enkel(v['navn'])), 'navn': v['navn'], 'kategori': v.get('kategori', 'spise'), 'type': v['type'], 'x': round(x, 1), 'y': round(y, 1),
                  'bygg_id': bygg_for(x, y, bygg), 'adresse': v['adresse'], 'kilde': 'Page Black (Vegar), ' + v['kilde_adresse'], 'hentet': '2026-11-06'}
            if v.get('nettside'): ny['nettside'] = v['nettside']
            steder.append(ny)
    # parkeringen fra kommunen (samme data som kartet tegner)
    for p in data.get('parkering', []):
        if p.get('skjul') or p.get('x') is None or not (UT[0] <= p['x'] <= UT[1] and UT[2] <= p['y'] <= UT[3]): continue
        steder.append({'id': p['id'], 'navn': p.get('navn') or 'Parkering', 'kategori': 'parkering', 'type': p.get('type') or 'Parkering',
                       'x': p['x'], 'y': p['y'], 'bygg_id': None, 'merknad': p.get('merknad'), 'easypark': p.get('easypark'),
                       'kilde': p.get('kilde'), 'kilde_url': p.get('kilde_url'), 'hentet': p.get('hentet')})
    # severdighetene fra kartbrosjyren: bare de som ikke alt står i OSM med samme navn
    kjente = {enkel(s['navn']) for s in steder}; kjente_bygg = {s['bygg_id'] for s in steder if s['bygg_id'] and s['kategori'] in ('se', 'kultur')}
    for l in data.get('legende', []):
        if not l.get('xy') or enkel(l['navn']) in kjente or (l.get('bygg_id') and l['bygg_id'] in kjente_bygg): continue
        steder.append({'id': f"legende-{l['nr']}", 'navn': l['navn'], 'kategori': 'se', 'type': 'Severdighet', 'x': l['xy'][0], 'y': l['xy'][1],
                       'bygg_id': l.get('bygg_id'), 'nr': l['nr'], 'kilde': 'Kartbrosjyren til Visit Fredrikstad (2015)'})
    # kulturminnene fra kommunens kulturminneplan
    km = json.load(open(os.path.join(ROT, 'kilder', 'kulturminner.json'), encoding='utf8')) if os.path.exists(os.path.join(ROT, 'kilder', 'kulturminner.json')) else {'features': []}
    for f in km['features']:
        a, gm = f['attributes'], f.get('geometry') or {}
        if gm.get('x') is None or not a.get('NAVN'): continue
        x, y = datalag.til_modell(gm['x'], gm['y'])
        if not (UT[0] <= x <= UT[1] and UT[2] <= y <= UT[3]): continue
        rens = lambda t: re.sub(r'\s+', ' ', re.sub(r'(\w)- (?=[a-zæøå])', r'\1', (t or '').replace('\n', ' '))).strip()   # orddeling og linjeskift fra kommunens tabell
        a = {k: rens(v) if isinstance(v, str) else v for k, v in a.items()}
        verdi = a.get('VERDI'); vern = a.get('ANNEN_VERNEFORM') or a.get('EKSISTERENDE_VERN')
        flere = sum(1 for g in km['features'] if (g['attributes'].get('NAVN') or '').strip() == f['attributes']['NAVN'].strip()) > 1
        steder.append({'id': f"km-{a.get('JOIN_') or a['OBJECTID']}", 'navn': f"{a['NAVN']} – {a.get('GRUPPE', '').split(' og ')[0].lower()}" if flere else a['NAVN'], 'kategori': 'kulturminne', 'type': (a.get('GRUPPE') or 'Kulturminne'),
                       'x': round(x, 1), 'y': round(y, 1), 'bygg_id': bygg_for(x, y, bygg),
                       'merknad': ' · '.join(t for t in [a.get('TYPE'), f'Verdi: {verdi}' if verdi else '', f'Vern: {vern}' if vern else ''] if t and not t.startswith('Se også')),
                       'nettside': a.get('URL'), 'kilde': 'Fredrikstad kommune, kulturminneplanen', 'kilde_url': km.get('url'), 'hentet': km.get('hentet')})
    rydd_parkering(steder)
    steder[:] = slaa_sammen(steder)
    steder.sort(key=lambda s: ([k for k, _ in KATEGORIER].index(s['kategori']), s['navn'].lower()))
    ut = {'kategorier': [{'id': k, 'navn': n} for k, n in KATEGORIER], 'steder': steder,
          'kilder': {'osm': f"© OpenStreetMap-bidragsytere (ODbL), hentet {osm.get('hentet')}", 'parkering': 'Fredrikstad kommune', 'brosjyre': 'Visit Fredrikstad 2015'}}
    ut['steder'] += spokelsessteder(bygg)
    json.dump(ut, open(os.path.join(ROT, 'data', 'steder.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    from collections import Counter
    print('steder', len(steder), dict(Counter(s['kategori'] for s in steder)), 'i bygg', sum(1 for s in steder if s['bygg_id']))

# Spøkelseshistoriene (PAG-2105, Vegar 07.12: «det er ikke vitenskap. Spøkelsesturisme har alltid trukket folk»): kilder/spokelser.json.
# Hvert hus: bygg_id (bygningsnummer via data/adresser.json), navn, merknad {kort, lang} fortalt som fortelling, og kilder[] med medium,
# år og URL. Adressen sjekkes mot data/adresser.json; nåla står midt i byggets grunnriss. Hus med usikker adresse står i «usikre» og kommer ikke på kartet.
def spokelsessteder(bygg=None):
    sti = os.path.join(ROT, 'kilder', 'spokelser.json')
    if not os.path.exists(sti): return []
    if bygg is None: bygg = datalag.alle()['bygg']
    K = json.load(open(sti, encoding='utf8')); adr = json.load(open(os.path.join(ROT, 'data', 'adresser.json'), encoding='utf8'))
    adr = adr if isinstance(adr, list) else adr.get('adresser', [])
    ut = []
    for h in K['hus']:
        a = next((x for x in adr if x.get('bygg_id') == h['bygg_id'] and (not h.get('adresse') or x.get('adresse') == h['adresse'])), None) \
            or next((x for x in adr if x.get('bygg_id') == h['bygg_id']), None)
        if not a: raise SystemExit(f"spokelser: {h['bygg_id']} har ikke adresse i data/adresser.json")
        g = next((x for x in bygg if x.get('id') == h['bygg_id'] and x.get('p')), None)
        if not g: raise SystemExit(f"spokelser: {h['bygg_id']} finnes ikke i modellen")
        x, y = sum(q[0] for q in g['p']) / len(g['p']), sum(q[1] for q in g['p']) / len(g['p'])   # nåla midt i grunnrisset
        ut.append({'id': 'spokelse-' + h['bygg_id'], 'navn': h['navn'], 'kategori': 'spokelse', 'type': 'Spøkelseshistorie', 'x': round(x, 1), 'y': round(y, 1),
                   'bygg_id': h['bygg_id'], 'adresse': h.get('adresse') or a.get('adresse'), 'merknad': {'kort': h['kort'], 'lang': h.get('lang') or ''},
                   'kilder': [{k: v for k, v in q.items() if k in ('tittel', 'medium', 'utgiver', 'aar', 'url', 'hentet')} for q in h['kilder']],
                   'kilde': 'Fortelling, ikke fakta: ' + '; '.join(f"{q.get('utgiver') or q['tittel']} ({q['aar']})" for q in h['kilder']),
                   'hentet': max(q['hentet'] for q in h['kilder'])})
    return ut

def spokelser():
    """Legger spøkelsene inn i data/steder.json uten å bygge resten på nytt (bygg() ville også flyttet andre steders bygg_id
    når geometrien har endret seg, 07.12). Idempotent: kategorien «spokelse» byttes ut, alt annet står byte for byte."""
    sti = os.path.join(ROT, 'data', 'steder.json'); d = json.load(open(sti, encoding='utf8'))
    d['steder'] = [s for s in d['steder'] if s['kategori'] != 'spokelse']
    d['kategorier'] = [{'id': k, 'navn': n} for k, n in KATEGORIER]
    nye = spokelsessteder(); rekke = [k for k, _ in KATEGORIER]
    d['steder'] = sorted(d['steder'] + nye, key=lambda s: rekke.index(s['kategori']))   # stabil: rekkefølgen innen hver kategori står
    json.dump(d, open(sti, 'w', encoding='utf8'), ensure_ascii=False, indent=1); print('spøkelser', len(nye), 'steder', len(d['steder']))

def kulturminner():
    url = 'https://arcgis.fredrikstad.kommune.no/server/rest/services/BSU/Kulturminneplan_kommunekart/MapServer/19/query?' + urllib.parse.urlencode({
        'where': '1=1', 'geometry': f'{BBOX[1]},{BBOX[0]},{BBOX[3]},{BBOX[2]}', 'geometryType': 'esriGeometryEnvelope', 'inSR': 4326,
        'spatialRel': 'esriSpatialRelIntersects', 'outFields': '*', 'outSR': 4326, 'returnGeometry': 'true', 'f': 'json'})
    j = json.loads(urllib.request.urlopen(url, timeout=60).read()); j['hentet'] = datetime.date.today().isoformat(); j['url'] = url.split('/query')[0]
    json.dump(j, open(os.path.join(ROT, 'kilder', 'kulturminner.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0); print('kulturminner', len(j['features']))

if __name__ == '__main__':
    {'hent': hent, 'bygg': bygg, 'kulturminner': kulturminner, 'spokelser': spokelser}[sys.argv[1] if len(sys.argv) > 1 else 'bygg']()
