#!/usr/bin/env python3
"""Husark, kalkylen på nytt (PAG-1737 steg 0, CEO 22.11 00:13 etter Fables tillegg 23:35 og Vegars rekkefølge 23:50).
«Gamlebyen er fredet. Vi vet hvordan alt ser ut og er konstruert»: dokumentasjonen er kilden, Street View er kontrollen.
Bare telling, ingen husark.

    python3 verktoy/husark_kalkyle_dok.py    -> rapport/hus2/kalkyle.csv (+ kalkyle.json)
    (forrige kalkyle, bare Street View 21.11 22:49: rapport/hus2/kalkyle-sv-2249.csv)

Husene og gatefasadene er de samme som i husark_kalkyle.py (349 hus, husark_bilde.fasader).

Dokumentasjon per hus (kilder/dok/, hentet 22.11):
  Askeladden   kilder/dok/askeladden.json: Riksantikvarens kulturminner i Fredrikstad (116956-* festningen, 85918 kirka,
               117610, 276179 …). Treff = enkeltminnets omriss dekker minst 30 % av husets fotavtrykk eller omvendt.
  SEFRAK       kilder/dok/sefrak.json: treff på bygningsnummeret (bnr-<nr>), ellers SEFRAK-punktet inne i fotavtrykket.
  kvartaltegning  kilder/kvartal-kobling.json (huset er koblet til en av de 17 kvartaltegningene).
  lokalhistoriewiki  kilder/dok/lokalhistoriewiki.json (artikkel med husnavnet i tittelen).
  kulturminneplan  kilder/kulturminner.json (kommunens punkt inne i fotavtrykket eller innen 3 m).

Street View, alle dører prøvd (Fable 23:35):
  alle år      kilder/gate/sv_tid.json: tidsmaskinen for hvert panorama i lageret og for nabopanoramaene (to ledd), 6 032 daterte
               panoramaer 2009–2026 mot 931 i lageret. Pluss lageret selv (også brukernes 360-bilder).
  nabogater    opptil 80 m (før 45) og 75° fra normalen (før 65), så panorama fra nabogata og over plassene teller.
  høyden       bildet trenger ikke rommer hele høyden (Street View kan se opp); «for nær» gjelder bare under 3 m.
  hindrene     hus foran (fri sikt til begge hjørner og midten; husene regnes 1 m smalere fordi Googles posisjon ligger 1–4 m feil,
               se Ekserserhuset og Ved Torvet 21.11), voll, mur og bil stopper. Tre/hekk er et mykt hinder: Ved Torvet ble lest
               gjennom birka i mai 2024. Bildet merkes «løv av» (nov.–apr.) eller «bak løv» (mai–okt.; oktober er løvtid,
               Kirkegt. 31 okt. 2019, PAG-1737 stikkprøven), og et bilde uten tre går foran.
  i dag        opptak fra 2019 eller nyere: fargen kan kontrolleres. Eldre opptak: konstruksjonen kan kontrolleres, ikke fargen.
  borte        kilder/gate/sv_borte.json: panoramaer Google ikke lenger gir (Isegran brygge 07.2019 svart, Hovedvakten 08.2019
               erstattet av 2010, Voldportgt. 75 04.2019) regnes som ingen pano.
Tak i orto: ortofoto 2024 (kilder/ortofoto-2024, 0,125 m) dekker hele Gamlebyen. Taket regnes som sett når under halvparten av
  takflaten ligger under en trekrone (data/traer.json).
Gavl i DOM/DTM: verktoy/tak_dom.py måler gavl eller valm i hver ende av huset i Kartverkets høydemodell (DOM − DTM, 1 m) og
  skriver kilder/husregister/tak_dom.json. Skråfoto (Norge i bilder) krever lisens og er ikke hentet.

Hva avgjør huset:
  dokumentert og kontrollert       dokumentasjon + minst én gatefasade sett i et bilde fra 2019+
  dokumentert, ikke sett i dag     dokumentasjon, men ingen gatefasade i et bilde fra 2019+ (eldre bilde eller ingen)
  bare sett                        ingen dokumentasjon, minst én gatefasade sett (alle år)
  usett, tegnes etter nabohus      ingen dokumentasjon, ingen gatefasade sett (bare taket i orto)
Hus uten gatefasade telles etter dokumentasjonen alene.

Minutter per hus (anslag til Fables døgnregning, målt på HUS 2 21.11: 5–7 min første pass per hus med 0 nye former, og
rettingspasset 22:50–23:11 = 21 min for tre hus + Arnesgården inkl. dokumentasjonsoppslag, ca. 4 min per hus):
  4 min grunn (husark, regel 52, ark) + 1,5 min per gatefasade med bilde + 3 min dokumentasjonsoppslag når huset har kilde
  + 3 min når huset er usett (tegnes etter nabohus og kvartaltegning) + 2 min for festningsbygg (Askeladden 116956) med
  egne former (porter, hvelv, buede åpninger) som ofte må kontrolleres mot gamle foto."""
import csv, json, math, os, sys
from collections import Counter
import numpy as np
from shapely.geometry import Point, Polygon, shape
from shapely.strtree import STRtree

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT, 'verktoy'))
import datalag, register  # noqa: E402
import vegger as VG  # noqa: E402
import husark_bilde as HB  # noqa: E402

LOV_AV = (11, 12, 1, 2, 3, 4)
NY = 2019; DMAX = 80.0; SMAX = 75.0; SLINGR = 1.0
UT = os.path.join(ROT, 'rapport', 'hus2')
K = ['dokumentert og kontrollert', 'dokumentert, ikke sett i dag', 'bare sett', 'usett, tegnes etter nabohus']


def panoramaer():
    P = {k: (p, v) for k, p, v in HB.panoramaer()}
    T = json.load(open(os.path.join(ROT, 'kilder', 'gate', 'sv_tid.json')))['panoramaer']
    for k, v in T.items():
        if k not in P:
            P[k] = (np.array(datalag.til_modell(v['lon'], v['lat']), float), dict(lat=v['lat'], lon=v['lon'], aar=v['aar'], mnd=v['mnd'] or 0,
                                                                                  dato=f"{v['mnd'] or 0:02d}.{v['aar']}"))
    borte = json.load(open(os.path.join(ROT, 'kilder', 'gate', 'sv_borte.json')))['panoramaer']   # svart eller erstattet: ingen pano
    return [(k, p, v) for k, (p, v) in P.items() if k not in borte]


def velg_alle(x, F, PP, polys, tre, H):
    """Beste panorama for fasaden når alle år og nabogater er prøvd: (beste i dag, beste noen gang, grunn hvis ingen)."""
    def fri(P, q):
        from shapely.geometry import LineString
        ls = LineString([tuple(P), tuple(q)])
        return not any(polys[i].intersects(ls) for i in tre.query(ls))
    a, c, n = F['a'], F['c'], F['n']; m = (a + c) / 2
    kand, ute = [], []
    for pid, P, v in PP:
        dv = P - m; d = float(np.linalg.norm(dv))
        if d < 3 or d > DMAX or dv @ n < 1.5:
            continue
        skraa = math.degrees(math.acos(max(-1.0, min(1.0, float(dv @ n) / d))))
        if skraa > SMAX:
            continue
        rang = (-round(skraa / 15), -abs(d - 15))
        inn = n * 0.4
        if not all(fri(P, q + inn + (m - q) * 0.03) for q in (a, c, m)):
            ute.append((rang, 'hus')); continue
        h = H.sjekk(P, a, c, n)
        mnd = v.get('mnd') or 0
        if h == 'tre':                                   # trær er et mykt hinder: løv av (nov.–apr.) ser gjennom, sommer ses delvis
            bak = 'løv av' if mnd in LOV_AV else 'bak løv'
        elif h:
            ute.append((rang, h)); continue
        else:
            bak = ''
        rang = (bak != 'bak løv',) + rang
        kand.append((rang, dict(pano=pid, aar=v.get('aar') or 0, mnd=mnd, skraa=round(skraa), avstand=round(d, 1), tre=bak)))
    kand.sort(key=lambda t: t[0], reverse=True)
    idag = next((k for _, k in kand if k['aar'] >= NY), None)
    noen = kand[0][1] if kand else None
    grunn = '' if kand else (max(ute, key=lambda u: u[0])[1] if ute else 'ingen pano')
    return idag, noen, grunn


def dok(A):
    """Indeksene for dokumentasjonen."""
    ask = json.load(open(os.path.join(ROT, 'kilder', 'dok', 'askeladden.json')))['features']
    AS = []
    for f in ask:
        g = f['geometry']; p = f['properties']
        if p.get('enkeltminnekategori') is None and p.get('vernetype') is None:
            continue                                                   # lokalitetens ytre omriss (hele festningen) er ikke et hus
        if g['type'] not in ('Polygon', 'MultiPolygon'):
            continue
        sh = shape(g)
        polys = sh.geoms if sh.geom_type == 'MultiPolygon' else [sh]
        for q in polys:
            AS.append((Polygon([datalag.til_modell(*xy[:2]) for xy in q.exterior.coords]).buffer(0), p))
    sef = json.load(open(os.path.join(ROT, 'kilder', 'dok', 'sefrak.json')))['bygg']
    SB = {str(s['bygningsnummer']): s for s in sef if s.get('bygningsnummer')}
    SP = [(Point(*datalag.til_modell(s['lon'], s['lat'])), s) for s in sef]
    kk = json.load(open(os.path.join(ROT, 'kilder', 'kvartal-kobling.json')))
    KV = {}
    for t in kk['tegninger']:
        for b in t.get('bygg') or []:
            KV.setdefault(b, []).append(t['navn'])
    LH = {k: v['treff'] for k, v in json.load(open(os.path.join(ROT, 'kilder', 'dok', 'lokalhistoriewiki.json')))['hus'].items() if v['treff']}
    km = json.load(open(os.path.join(ROT, 'kilder', 'kulturminner.json')))['features']
    KP = [(Point(*datalag.til_modell(f['geometry']['x'], f['geometry']['y'])), f['attributes']) for f in km if f.get('geometry')]
    return AS, SB, SP, KV, LH, KP


def main():
    A = datalag.alle(); omg = VG.Omgivelser(A['bygg'], A['veier'], A['gardsrom'])
    R, _ = register.omraade(Point(0, 0).buffer(1))
    polys = [Polygon(b['p']).buffer(0) for b in A['bygg'] if b.get('p') and len(b['p']) > 2 and not b.get('skjul')]
    tre = STRtree(polys); PP = panoramaer(); H = HB.Hinder(A)
    smal = [q.buffer(-SLINGR) for q in polys]; tre_s = STRtree(smal)   # siktlinja: husene 1 m smalere (Googles posisjon ±1–4 m)
    print(len(PP), 'panoramaer', sum((v.get('aar') or 0) >= NY for _, _, v in PP), 'fra 2019+', flush=True)
    AS, SB, SP, KV, LH, KP = dok(A)
    krone = [Point(t[0], t[1]).buffer(max(1.0, t[2])) for t in A.get('traer', [])]; KT = STRtree(krone)
    TD = json.load(open(os.path.join(ROT, 'kilder', 'husregister', 'tak_dom.json')))['hus']
    hus = [x for x in A['bygg'] if not x.get('skjul') and len(x.get('p') or []) > 2 and R.contains(Polygon(x['p']).buffer(0).centroid)]
    alt, rader = [], []
    for x in hus:
        fp = Polygon(x['p']).buffer(0)
        # dokumentasjon
        kilder = []
        for q, p in AS:
            if q.intersects(fp):
                o = q.intersection(fp).area
                if o >= 0.3 * fp.area or o >= 0.3 * q.area:
                    kilder.append((p.get('enkeltminneart') == 'Forsvarsverk-installasjon',
                                   f"Askeladden {p['linkAskeladden'].split('kid=')[-1]} {p['navn'].split(' / ')[0]}"))
        if any(not v for v, _ in kilder):              # huset ligger på en bastion: bygningen, ikke bastionen, er kilden
            kilder = [(v, k) for v, k in kilder if not v]
        kilder = [k for _, k in kilder]
        nr = x['id'].split('-')[-1]
        s = SB.get(nr) or next((s for pt, s in SP if fp.contains(pt)), None)
        if s:
            kilder.append(f"SEFRAK {s['sefrakId']} {s.get('objektnavn') or ''}".strip())
        if x['id'] in KV:
            kilder.append('kvartaltegning ' + ', '.join(KV[x['id']]))
        if x['id'] in LH:
            kilder.append('lokalhistoriewiki ' + LH[x['id']][0])
        kp = [a for pt, a in KP if fp.buffer(3).contains(pt)]
        if kp:
            kilder.append('kulturminneplan ' + kp[0]['NAVN'])
        kilder = list(dict.fromkeys(kilder))
        festning = any(k.startswith('Askeladden 116956') for k in kilder)
        # tak i orto
        under = sum(krone[i].intersection(fp).area for i in KT.query(fp))
        tak_orto = under < 0.5 * fp.area
        # gatefasadene, alle dører
        fas = []
        for F in HB.fasader(x, omg, polys, tre):
            idag, noen, grunn = velg_alle(x, F, PP, smal, tre_s, H)
            ret = (math.degrees(math.atan2(F['n'][0], F['n'][1])) + 360) % 360
            kompass = ['N', 'NØ', 'Ø', 'SØ', 'S', 'SV', 'V', 'NV'][int((ret + 22.5) // 45) % 8]
            fas.append(dict(vegg=F['vegg'], vender=kompass, lengde=round(F['L'], 1), idag=idag, noen=noen, grunn=grunn))
        n_idag = sum(1 for f in fas if f['idag']); n_noen = sum(1 for f in fas if f['noen'])
        if kilder:
            kat = K[0] if n_idag else K[1]
        else:
            kat = K[2] if n_noen else K[3]
        min_ = 4 + 1.5 * n_noen + (3 if kilder else 0) + (3 if kat == K[3] else 0) + (2 if festning else 0)
        td = TD.get(x['id']) or {}
        gavl = (f"DOM {td['form']} (møne {td['mone']} m, takfot {td['takfot']} m)" if td.get('status') == 'målt'
                else f"nei ({td.get('grunn', 'ikke målt')})")
        celler = []
        for f in fas:
            b = f['idag'] or f['noen']
            celler.append(f"v{f['vegg']} {f['vender']} {f['lengde']} m: " +
                          (f"{b['mnd']:02d}.{b['aar']}, {b['skraa']}°, {b['avstand']} m" + (f" ({b['tre']})" if b['tre'] else '') + ('' if f['idag'] else ' (bare eldre bilde)') if b else f"– ({f['grunn']})"))
        alt.append(dict(id=x['id'], navn=x.get('navn') or x.get('adr') or '', type=x.get('type'), kilder=kilder, tak_orto=tak_orto, gavl_dom=td.get('form') if td.get('status') == 'målt' else None,
                        fasader=fas, n_idag=n_idag, n_noen=n_noen, kategori=kat, minutter=min_))
        rader.append([x['id'], alt[-1]['navn'], x.get('type') or '', '; '.join(kilder) or 'ingen',
                      ('tak: ja' if tak_orto else 'tak: delvis under tre') + ' | gavl: ' + gavl,
                      len(fas), ' | '.join(celler), f"{n_idag}/{len(fas)}", f"{n_noen}/{len(fas)}", kat, f"{min_:g}"])
        print(rader[-1][0], kat, rader[-1][7], rader[-1][8], flush=True)
    os.makedirs(UT, exist_ok=True)
    S = Counter(a['kategori'] for a in alt)
    M = Counter(); [M.update({a['kategori']: a['minutter']}) for a in alt]
    DK = Counter(k.split()[0] for a in alt for k in a['kilder'])
    nf = sum(len(a['fasader']) for a in alt)
    ni = sum(a['n_idag'] for a in alt); nn = sum(a['n_noen'] for a in alt)
    with open(os.path.join(UT, 'kalkyle.csv'), 'w', newline='', encoding='utf8') as fh:
        w = csv.writer(fh, delimiter=';')
        w.writerow(['bnr', 'navn', 'type', 'dokumentasjonskilde', 'tak og gavl i orto/skråfoto', 'antall gatefasader',
                    'per fasade: beste Street View etter alle år og nabogater (mnd.år, vinkel mot normalen, avstand)',
                    'fasader sett i dag (2019+)', 'fasader sett noen gang', 'avgjøres av', 'minutter (anslag)'])
        w.writerows(rader)
        w.writerow([])
        w.writerow(['SUM', f'{len(alt)} hus', '', '', '', f'{nf} gatefasader', '', f'{ni} sett i dag', f'{nn} sett noen gang', '', f"{sum(M.values()):g}"])
        for k in K:
            w.writerow(['SUM', k, '', '', '', '', '', '', '', S.get(k, 0), f"{M.get(k, 0):g}"])
        for k, v in DK.most_common():
            w.writerow(['KILDE', k, '', '', '', '', '', '', '', v, ''])
        w.writerow(['KILDE', 'gavl/takform målt i DOM/DTM', '', '', '', '', '', '', '', sum(1 for a in alt if a.get('gavl_dom')), ''])
        w.writerow(['KILDE', 'tak sett i ortofoto 2024', '', '', '', '', '', '', '', sum(a['tak_orto'] for a in alt), ''])
    json.dump(dict(om=__doc__, hus=alt, sum=dict(S), minutter=dict(M), kilder=dict(DK), fasader=nf, sett_idag=ni, sett_noen=nn,
                   panoramaer=len(PP)), open(os.path.join(UT, 'kalkyle.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(alt), 'hus', nf, 'fasader', ni, 'i dag', nn, 'noen gang', dict(S), dict(M), dict(DK))


if __name__ == '__main__':
    main()
