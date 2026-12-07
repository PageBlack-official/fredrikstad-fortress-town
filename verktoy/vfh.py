#!/usr/bin/env python3
"""VF&H-basen inn i «Finn» og kortene (PAG-2105 del C, 07.12.2026). Maya (Visit Fredrikstad & Hvaler) ga fri bruk av basen 25.11.

Kilde: kilder/vfh/produkter-gamlebyen.json, utdrag av VF&H-basen (snapshot 25.11, 159 produkter i Gamlebyen-boksen) med Kartverkets
punktsøk (ws.geonorge.no/adresser/v1/punktsok, radius 40 m) per produkt. Bilder fra basen brukes IKKE (fotografens rett er ikke avklart).
Åpningstider: kilder/vfh/aapningstider.json, hentet fra stedets egen nettside med URL og dato. VF&H-basens egne åpningstider er fra
2016–2017 eller gjelder en sesong som er over, så de brukes ikke. Ukjent = tomt felt.

Kobling: oppgitt adresse → data/adresser.json → bygg_id; ellers nærmeste adresse fra punktsøket som står i registeret. Uten adresse i
registeret = utenfor Gamlebyen, tas ut. VALG under er avgjørelsen om hva som er et sted for besøkende (aktiviteter uten fast sted,
utleielokaler, catering, transport og tjenester er ikke med; se PAG-2105). Samme sted som alt står i data/steder.json (OSM, Vegars liste)
slås sammen: VF&H fyller bare felt som mangler, og hvert felt de fyller står i sted['vfh']['felt'].

  python3 verktoy/vfh.py          legger VF&H inn i data/steder.json (idempotent: forrige VF&H-runde tas ut først, alt annet står)
Nøkkelen er simpleview_tlp: en senere oppdatering henter bare produktene der simpleview_updated_at er nyere.
"""
import json, os, re, sys, math, datetime
ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT)
import datalag

# tlp: (navn, kategori, type, kort tekst, slå sammen med id i steder.json | None, bygg_id-overstyring | None, ute=True: nåla i GPS-punktet, ikke i et bygg)
# Kort tekst: nøkterne fakta fra VF&H-teksten (ikke deres reklamespråk), kjørt gjennom ki-sensur.py. Ingen navn på eiere eller ansatte.
VALG = {
    '8538703': ('Palmiros Mat', 'spise', 'Spansk mat', 'Spansk mat, også til å ta med. Leverer catering.', None, None, False),
    '2141283': ('Café Magenta', 'spise', 'Kafé', 'Kafé på Bastion 5.', 'pb-cafemagenta', None, False),
    '3481373': ('Mormors Café', 'spise', 'Kafé', 'Kafeen har kakedisk og leverer catering.', 'pb-988109711', None, False),
    '6944373': ("Pepo's Restaurant", 'spise', 'Restaurant', 'Retter i amerikansk tradisjon, som pizza og burgere.', 'osm-n14014697744', None, False),
    '4160253': ('Kafé Magasinet', 'spise', 'Kafé', 'Kafé på Isegran med stor uteservering.', 'osm-n13608574756', None, False),
    '6035063': ('Galleriet Vinbar', 'spise', 'Vinbar', 'Vinbar ved Torvet med vinsmaking og konserter.', 'pb-gallerietvinbar', None, False),
    '3970853': ('VÆRK', 'spise', 'Restaurant', 'Restaurant midt i Gamlebyen.', 'pb-920730213', None, False),
    '2143903': ('Råde Bakeri og Konditori', 'spise', 'Bakeri og kafé', 'Bakeri og konditori med kafé.', 'pb-980959775', None, False),
    '2144443': ('Tamburen', 'spise', 'Restaurant og pub', 'Restaurant og pub.', 'pb-912580938', None, False),
    '2139363': ('Majorens Kro og Stue', 'spise', 'Restaurant', 'Spisested med selskapslokaler og catering.', 'pb-971633506', None, False),
    '2160753': ('Café Cicignon', 'spise', 'Kafé', 'Fransk inspirert kafé med kaffe og hjemmelaget mat.', 'osm-n3266526861', None, False),
    '7438383': ('Kaffeblomsten', 'spise', 'Blomster og kaffebar', 'Blomsterbutikk og kaffebar.', None, None, False),
    '2160783': ('Gamlebyen Kulturhus og Scene', 'kultur', 'Kulturhus og kafé', 'Kulturhus med konsertsal og kafé, med uteservering i hagen. Vanligvis åpent i skoleferiene og ved spesielle anledninger.', None, None, False),
    '2143883': ('Fredrikstad Museum', 'kultur', 'Museum', 'Museum i Tøihuset med utstillinger om krigshistorie og menneskene i byen.', 'osm-n3208292716', None, False),
    '4362973': ('Atelier og Galleri Tøihuset', 'kultur', 'Galleri', 'Atelier og galleri i Tøihuset. Sju kunstnere viser malerier og keramikk.', None, None, False),
    '4362053': ('Galleri Klavestad', 'kultur', 'Galleri', 'Fast galleri for billedkunstneren Lars Ole Klavestad.', None, None, False),
    '5599783': ('Galleri 1845', 'kultur', 'Galleri', 'Kunstnerfellesskap for ni kunstnere, i den gamle spisesalen til Forsvaret i Artillerigården.', 'osm-n12076718706', None, False),
    '2141273': ('Bastion 5', 'kultur', 'Kunst og håndverk', 'Kunst- og håndverkssenter i Bastion 5.', 'osm-n6591537397', None, False),
    '2213893': ('Det Grunnmurede Galleri', 'kultur', 'Galleri', 'Galleri ved Bastion 5 med keramikk og malerier.', 'osm-n10100844883', None, False),
    '3482013': ('Bakeribygningen Atelier', 'kultur', 'Atelier og galleri', 'Atelier og galleri i Bastion 5 med malerier og tegning.', None, None, False),
    '3482003': ('Galleri B5', 'kultur', 'Galleri og keramikk', 'Galleri og keramikkverksted. Viser også åtte billedkunstnere.', None, None, False),
    '2145193': ('Gamlebyen Modelljernbanesenter', 'kultur', 'Museum', 'Modelljernbanesenter. Ifølge VF&H det største i Skandinavia.', 'osm-n6591537391', None, False),
    '2142643': ('Glasshytta', 'kultur', 'Glasshytte', 'Glassblåsing med gammel teknikk og redskap. Her kan du se glass bli til og kjøpe glass.', 'osm-n6591537394', None, False),
    '2148953': ('Gamle Fredrikstad kirke', 'se', 'Kirke', 'Det har stått kirke her siden 1560-årene. Kirkene er ødelagt av brann seks ganger, siste gang i 1764.', 'osm-w44447716', None, False),
    '6156213': ('Håpets katedral', 'se', 'Kunstverk', 'Flerreligiøs katedral på Isegran.', None, None, True),
    '2153813': ('Renessansehagen', 'se', 'Hage', 'Hage på Isegran med urter og medisinplanter fra opptegnelser på 1700-tallet.', None, None, True),
    '7954713': ('Turistinformasjonen', 'se', 'Turistinformasjon', 'Turistinformasjonen har sommeråpent i Fredrikstad Museum i Tøihuset. Her får du kart og tips om Gamlebyen og Hvaler.', None, None, False),
    '8483403': ('Atelier Blomquist', 'handle', 'Gullsmed', 'Gullsmedverksted og butikk med håndlagde smykker.', None, None, False),
    '2149313': ('Kong Frederiks Damer', 'handle', 'Klær', 'Dameklær og sko. Butikken selger også smykker og vesker.', 'osm-n10101034555', None, False),
    '5630503': ('Bergmannens Steinhule', 'handle', 'Steiner og krystaller', 'Steiner og krystaller, i Vollmesterboligen. Selger også håndlagde smykker.', None, None, False),
    '5834733': ('Hey Kiddo', 'handle', 'Barneklær og interiør', 'Barneklær og interiør, i butikk og på nett.', 'osm-n10101003819', None, False),
    '2144483': ('Gamlebyen Papir og Kortevare', 'handle', 'Gaver og papir', 'Gaver og kort.', None, None, False),
    '2198013': ('Hygge og Lykke', 'handle', 'Interiør', 'Interiør og pynt, ved krysset mot Voldgaten.', 'osm-n831600437', None, False),
    '2155983': ('Therese M', 'handle', 'Klær', 'Klesbutikk, også på nett.', 'osm-n10101040656', None, False),
    '6868293': ('Gamlebyens Julehus', 'handle', 'Julebutikk', 'Julevarer hele året.', None, None, False),
    '5789083': ('Margaux Sjokolade', 'handle', 'Sjokolade', 'Franske sjokolader.', None, None, False),
    '2181793': ('Galleri Gunne', 'handle', 'Glasskunst', 'Glasskunst i Bastion 5.', 'osm-n6591528084', None, False),
    '5634453': ('Håndverksbutikken Gullfisken', 'handle', 'Håndverk', 'Plus-skolens butikk med elevenes designprodukter.', None, None, False),
    '5954013': ('Studio Moyo', 'handle', 'Garn', 'Garnbutikk like ved Torvet.', 'osm-n13089010218', None, False),
    '5954383': ('My.k Design', 'handle', 'Smykker', 'Smykkedesign, i lokalene til Skomakerne i Gamlebyen.', None, None, False),
    '3481983': ('EMM K. designstudio', 'handle', 'Klær', 'Vintageinspirerte klær og tilbehør.', None, None, False),
    '2198003': ('Du og jeg Pappa', 'handle', 'Gaver', 'Gaver og blikkvarer med nostalgisk preg.', None, 'bnr-193868622', False),
    '5627433': ('Sistersoul', 'handle', 'Design', 'Designkontor og showroom med åpen butikk.', 'osm-n10100962666', None, False),
    '6035173': ('Kong Fredriks Øyensten', 'handle', 'Klær', 'Klær til kvinner.', None, None, False),
    '5630523': ('Skomakerne i Gamlebyen', 'handle', 'Skomaker', 'Skomaker som også reparerer vesker og båtkalesjer. Selger keramikk og smykker.', 'osm-n12076673244', None, False),
    '2205553': ('Gamlebyen Hotell', 'sove', 'Hotell', 'Lite hotell i Gamlebyen.', 'osm-n6802559327', None, False),
    '4160583': ('Magasinet Isegran', 'sove', 'Overnatting', 'Overnatting på Isegran, blant annet i Widdingstua.', 'osm-n6802559323', None, False),
    '8538433': ('Gjesteplasser for båt', 'sove', 'Gjestehavn', 'Gjesteplasser for båt, med kort vei inn i Gamlebyen.', None, None, True),
}

def norm(a):
    a = (a or '').lower().replace('ø', 'o').replace('æ', 'ae').replace('å', 'a').replace('toldbod', 'tollbod').replace('raadhus', 'radhus').replace('labratorie', 'laboratorie')
    a = re.sub(r'(veien|vei|vg\.?|vn\.?)(?=\s|\d|$)', 'vei', a)
    a = re.sub(r'(gaten|gata|gate|gt\.?|g\.)(?=\s|\d|$)', 'gt', a); a = re.sub(r'[^a-z0-9 /]', '', a).split('/')[0]
    m = re.match(r'([a-z ]+?)\s*(\d+)\s*([a-z]?)\b', a)
    return (m.group(1).replace(' ', ''), m.group(2), m.group(3)) if m else None

def koble(p, reg):
    """(adresse-oppføring, hvordan) for et produkt, eller (None, grunn)."""
    def finn(t):
        k = norm(t)
        if not k: return None
        if k in reg: return reg[k]
        return next((a for kk, a in reg.items() if kk[:2] == k[:2] and (not k[2] or not kk[2])), None)
    a = finn(p['adresse'])
    if a: return a, 'oppgitt adresse'
    for t, d in p['punktsok']:
        a = finn(t)
        if a: return a, f'punktsøk {d} m ({t})'
    return None, 'ingen adresse i Gamlebyen-registeret innen 40 m'

def tlf(t):
    """Norske nummer slik de skrives: 959 74 201 (mobil) og 69 32 00 12 (fast). Andre står som de er."""
    if not t: return None
    d = re.sub(r'\D', '', t)
    if d.startswith('47') and len(d) == 10: d = d[2:]
    if len(d) != 8: return t.strip()
    return f'{d[:3]} {d[3:5]} {d[5:]}' if d[0] in '49' else f'{d[:2]} {d[2:4]} {d[4:6]} {d[6:]}'

def aapent_osm(tider):
    """kilder/vfh/aapningstider.json-oppføring → OSM-streng som kortet allerede viser (24_sok aapent)."""
    return tider.get('osm') if tider else None

def main():
    sti = os.path.join(ROT, 'data', 'steder.json'); d = json.load(open(sti, encoding='utf8'))
    K = json.load(open(os.path.join(ROT, 'kilder', 'vfh', 'produkter-gamlebyen.json'), encoding='utf8'))
    T = {}; tp = os.path.join(ROT, 'kilder', 'vfh', 'aapningstider.json')
    if os.path.exists(tp): T = {k: v for k, v in json.load(open(tp, encoding='utf8'))['tider'].items() if v.get('osm')}
    A = json.load(open(os.path.join(ROT, 'data', 'adresser.json'), encoding='utf8'))
    reg = {}
    for a in A:
        k = norm(a['adresse'])
        if k: reg.setdefault(k, a)
    bygg = {b['id']: b for b in datalag.alle()['bygg'] if b.get('p')}
    # forrige VF&H-runde ut: egne steder bort, sammenslåtte felt tilbake
    steder = []
    for s in d['steder']:
        if s['id'].startswith('vfh-'): continue
        if 'vfh' in s:
            for f in s['vfh'].get('felt', []): s.pop(f, None)
            for f, v in s['vfh'].get('erstattet', {}).items(): s[f] = v
            s.pop('vfh')
        steder.append(s)
    P = {p['simpleview_tlp']: p for p in K['produkter']}
    nye = slaatt = 0; logg = []
    for tlp, (navn, kat, typ, kort, lik, bid, ute) in VALG.items():
        p = P[tlp]; a, hvor = koble(p, reg)
        if bid: a, hvor = next(x for x in A if x['bygg_id'] == bid), f'overstyrt til {bid} (oppgitt «{p["adresse"]}»)'
        if not a: logg.append(f'UTE {tlp} {navn}: {hvor}'); continue
        felt = {'adresse': a['adresse'], 'telefon': tlf(p.get('telefon')), 'nettside': p.get('nettside'), 'merknad': kort}
        if tlp in T: felt['aapent'] = T[tlp]['osm']
        felt = {k: v for k, v in felt.items() if v}
        vfh = {'simpleview_tlp': tlp, 'url': p['url'], 'hentet': K['hentet_vfh'], 'oppdatert': p['simpleview_updated_at'], 'kobling': hvor,
               'felt_kilder': {k: ('Page Black, nøkterne fakta fra VF&H-teksten' if k == 'merknad' else f"{T[tlp]['kilde']} ({T[tlp]['hentet']})" if k == 'aapent' else 'VF&H') for k in felt}}
        if lik:
            s = next((x for x in steder if x['id'] == lik), None)
            if s is None: raise SystemExit(f'vfh: {lik} finnes ikke i data/steder.json ({navn})')
            lagt = [k for k in felt if not s.get(k)]
            for k in lagt: s[k] = felt[k]
            erst = {}
            # åpningstider fra stedets egen nettside er nyere enn OSM: de vinner, og den gamle verdien tas vare på
            if felt.get('aapent') and s.get('aapent') and 'aapent' not in lagt and s['aapent'] != felt['aapent']: erst['aapent'] = s['aapent']; s['aapent'] = felt['aapent']
            # stedets bygg finnes ikke i modellen (regel 47): VF&H sin kobling vinner
            if s.get('bygg_id') and s['bygg_id'] not in bygg and not ute: erst['bygg_id'] = s['bygg_id']; s['bygg_id'] = a['bygg_id']
            vfh['felt'] = lagt; vfh['erstattet'] = erst; vfh['felt_kilder'] = {k: v for k, v in vfh['felt_kilder'].items() if k in lagt or k in erst}
            if erst: vfh['felt_kilder']['bygg_id'] = 'VF&H-adressen via ' + hvor
            s['vfh'] = vfh; slaatt += 1
        else:
            if ute: x, y = datalag.til_modell(p['lon'], p['lat']); b_id = None
            else:
                g = bygg.get(a['bygg_id'])
                if not g: logg.append(f'UTE {tlp} {navn}: bygg {a["bygg_id"]} finnes ikke i modellen'); continue
                x, y = sum(q[0] for q in g['p']) / len(g['p']), sum(q[1] for q in g['p']) / len(g['p']); b_id = a['bygg_id']
            steder.append({'id': 'vfh-' + tlp, 'navn': navn, 'kategori': kat, 'type': typ, 'x': round(x, 1), 'y': round(y, 1), 'bygg_id': b_id, **felt,
                           'kilde': 'Visit Fredrikstad & Hvaler', 'kilde_url': p['url'], 'hentet': K['hentet_vfh'], 'vfh': vfh}); nye += 1
    rekke = [k['id'] for k in d['kategorier']]
    d['steder'] = sorted(steder, key=lambda s: rekke.index(s['kategori']))
    json.dump(d, open(sti, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    from collections import Counter
    print('VF&H: nye', nye, 'slått sammen', slaatt, 'med åpningstider', sum(1 for t in VALG if t in T), '| steder', len(d['steder']), dict(Counter(s['kategori'] for s in d['steder'])))
    for l in logg: print(l)

if __name__ == '__main__':
    main()
