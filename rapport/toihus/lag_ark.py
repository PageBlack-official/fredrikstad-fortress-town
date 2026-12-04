# lag_ark.py: husarkene for Tøihusets tre fløyer (PAG-1756) etter Vegars foto 22.11. Skriver kilder/husark/<id>.json i worktreet toihus.
import json, os, sys
WT = os.path.expanduser('~/sot-maskin/toihus'); V = json.load(open(os.path.expanduser('~/sot-maskin/toihus-verktoy/vegger.json')))
TEGL, HVIT, GUL, LYS = [176, 106, 88], [240, 238, 230], [228, 222, 192], [236, 232, 220]
PORT_GUL, OLIVEN, SKODDE_L, SKODDE_M, RAMPE, NEDLOP = [174, 160, 108], [116, 108, 74], [96, 88, 80], [62, 62, 64], [150, 140, 128], [40, 40, 42]
FOTO1 = 'Vegars foto 22.11 fra vollen (toihuset-langside-vegar-22112026.jpg)'
FOTO2 = 'Vegars foto 22.11 fra vollen (toihuset-port-valm-vegar-22112026.jpg)'
FOTO3 = 'Vegars foto 22.11 av gavlen mot vannet (toihuset-gavl-ramper-vegar-22112026.jpg)'
TEGNING = 'plassering fra kvartaltegningen (modellens rad), formen fra Vegars foto («samme konstruksjon på alle tre fløyene»)'

def vegg(id_, k):
    return next(w for w in V[id_] if w['k'] == k)

def vindu(u, b=1.35, z=1.5, h=2.05, **kw):
    return dict(form='vindu', type='rundbue_straaler', u=round(u, 2), z=z, b=b, h=h, **kw)

def modell_vinduer(id_, k, kilde=TEGNING):
    """Modellens elementer på veggen (fra kvartaltegningen): vinduene blir rundbuevinduer med strålende sprosser i fotoets mål;
    bredden krympes der tegningen har vinduene tettere enn 1,6 m. Dører og porter gis tilbake for seg."""
    el = vegg(id_, k)['el']; vin = [e for e in el if e[4] == 0]; andre = [e for e in el if e[4] != 0]
    ut = []
    us = sorted(e[0] for e in el)
    for e in vin:
        nab = min([abs(e[0] - q) for q in us if q != e[0]] + [9])
        b = round(min(1.35, nab - 0.25), 2); L = vegg(id_, k)['L']
        u = min(max(e[0], b / 2 + 0.32), L - b / 2 - 0.32)   # regel 04: halv bredde + 0,3 m til hjørnet
        ut.append(vindu(u, b=b, usikker=kilde + ('' if abs(u - e[0]) < 0.01 else f'; flyttet fra u {e[0]} så vinduet ikke står i hjørnet')))
    return ut, andre

def fasade(id_, k, navn, vender, bilde, elementer):
    w = vegg(id_, k)
    return dict(navn=navn, vender=vender, venstre=w['venstre'], hoyre=w['hoyre'], bilde=bilde, elementer=elementer)

def felles_hus(**kw):
    H = dict(vegg=TEGL, vegg_merknad='rød tegl over hele veggen, ingen panel og ingen puss utenom feltene rundt inngangene (Vegar: «Kun sten og slike vinduer/innganger»). '
             'Fotoene 1 og 2 er tatt i lav ettermiddagssol (tegl 216–220/157–164/91–107 rått, trekker mot oransje); fotoet av gavlen i skygge gir 171/125/103. '
             'Tonen er hvitbalansert mot de pussede feltene og satt til varm rød tegl, ikke oransje: 176/106/88 (modellens 184/98/78 ble for mettet i kartets sollys).',
             vegg_monster='tegl', vegg_monster_merknad='murstein tegnet i veggflaten (skift 8,2 cm, stein 27 cm, lyse fuger), borte på avstand',
             listverk=[240, 240, 236], listverk_merknad='hvitmalte karmer og sprosser (alle tre fotoene)',
             tak=[122, 110, 100], tak_forvitret=True,
             tak_merknad='gammel, forvitret tegl: grå-brun med mose og røde flekker (foto 1 i sol 149/117/89, foto 2 130/107/73, foto 3 i skygge 108/101/104). '
                         'Dempet grå-brun med varm undertone 122/110/100; røde flekker og mose tegnes som store, myke flekker i takflaten (tak_forvitret)',
             takfot=4.3, takfot_merknad='4,34 over foten (HUS 12, v1b, pb-69); foto 1: takfoten ca. 4,4 over gresset ved sokkelen (lest som andel mot sokkel og vinduer). '
                                        'Samme takfot på alle tre fløyene: taket er felles for hele omrisset (husdeling felles_tak) og beholdes, bare fargen er arkets',
             sokkel=dict(h=0.5, type='naturstein', farge=[150, 142, 130], skygge=[104, 98, 90]),
             sokkel_merknad='lav sokkel av grå naturstein, 0,4–0,6 m i foto 1 og 2; går ned til bakken der terrenget faller (vestgavlen på nordfløya: ca. 2,3 m i foto 3)',
             baand=dict(z=4.05, h=0.25, farge=[232, 228, 218], ut=0.08, merknad='lys pusset gesims/list under takfoten (foto 1, 2 og 3)'),
             etasjer=1, felt_erstatter=True)
    H.update(kw); return H

def ark(id_, navn, kilder, fasader, hus, ikke_uttrykt, dok_extra=()):
    return {
        'id': id_, 'navn': navn, 'format': 1,
        'godkjent': {'ja': True, 'av': 'PAG-1756: Vegars foto og ord 22.11 14:14–14:15 («Kun sten og slike vinduer/innganger»), lest av Fable i oppdraget',
                     'dato': '2026-11-22', 'gjelder': 'Tøihuset, alle tre fløyene med samme konstruksjon. Studio monterte 22.11.'},
        'lest_av': 'Studio 22.11 (PAG-1756) fra Vegars tre foto; rekkefølge og avstand mot HUS 12-målingen av pb-69 (PAG-1752, ikke flettet) og kvartaltegningen',
        'kilder': kilder,
        'maalt_mot': 'foto 1: takfoten 4,3 over foten, vinduene som andel av veggen (underkant 1,5, høyde 2,05, bredde 1,35), feltet rundt glassdøra 4,1 m. '
                     'foto 3: gavlen 17,06 m = 740 px (43,4 px/m), høydene fra takfoten. u på sørveggen forankret i HUS 12s felt (u 17,9–22,0) og tegningens port (u 48,6).',
        'dokumentasjon': ['Askeladden 116956-7 Tøyhuset (forskriftsfredet 2008)', 'kvartaltegningen Toihuset (kilder/fasade-tegning/Toihuset.json)',
                          {'kilde': 'Vegar 22.11 14:14', 'klasse': 'foto', 'sier': 'Her kan du se hvordan dørene mot gatene er laget og hvordan huset til Tøihusplassen er konstruert for Tøihuset. Kun sten og slike vinduer/innganger.'},
                          {'kilde': 'Vegar 22.11 14:15', 'klasse': 'foto', 'sier': 'Helt i enden så er det noen ramper som går fra det som er nå vinduer nedover mot vannet.'}] + list(dok_extra),
        'hus': hus, 'behold_ulest': False, 'fasader': fasader,
        'felt_kilder': {'vegg': 'Vegars foto 1–3 (22.11), hvitbalansert', 'tak': 'Vegars foto 1–3 (22.11)', 'takfot': 'HUS 12 v1b + foto 1', 'takform': 'felles tak for hele omrisset (husdeling), uendret',
                        'vinduer_dorer': 'Vegars foto 1–3; vegger uten foto: kvartaltegningens rad med fotoets form'},
        'ukjent': ['takarker mot gården (HUS 12 så fire på pb-69 i v1b, ikke målt)'],
        'ikke_uttrykt': ikke_uttrykt,
    }

FELLES_IKKE = [
    {'hva': 'gatelykt på stolpe og lite skilt ved porten (foto 1 og 2)', 'hvorfor': 'kartet har ingen gatelykter som form (oppdraget: ta med bare om formen finnes)'},
    {'hva': 'snøfangere langs takfoten og mørke takrenner (foto 3)', 'hvorfor': 'ingen form for det i kartet, og det felles taket har ingen takfotkant å henge dem på uten ny geometri langs hele omrisset; nedløpene på gavlen mot vannet er med (Fable 22.11 15:00 punkt 4: står som ikke uttrykt)'},
]

# ---------------- pb-69, sørfløya ----------------
s = vegg('pb-69', 4)
S = []
for u in (1.9, 5.3, 8.7, 12.1, 15.5):
    S.append(vindu(u, usikker='foto 1 viser tre vinduer vest for feltet; de to ytterste etter samme avstand (3,42 m)'))
S += [dict(form='felt', u=20.0, z=0.5, b=4.1, h=3.55, farge=HVIT, merknad='hvitt pusset rektangulært felt rundt glassdøra (foto 1; HUS 12 u 17,9–22,0)'),
      dict(form='dor_rund', u=20.0, z=0.5, b=2.2, h=3.1, merknad='stor rundbuet dør ned til sokkelen: tofløyet, hvit, glass i 2 x 4 ruter per fløy over hvite fyllinger, midtfals, losholt og rundbuet overlys i tre felt; fyller feltet nedover (foto 1, Fable 22.11 15:00 og 17:10: døra står fra sokkelen, toppen 0,45 m under feltets overkant)')]
for j, u in enumerate((24.45, 27.87, 31.29, 34.71, 38.13, 41.55, 44.97)):
    S.append(vindu(u, usikker='7 vinduer mellom glassdøra og porten (HUS 12 v3c + foto 1 og 2); avstand 3,42 m fra feltet til porten'))
S += [dict(form='tettet_rund', u=43.26, z=1.6, b=1.1, h=1.9, farge=TEGL, merknad='tettet rundbuevindu: murt igjen, buen synes i murverket (foto 2), mellom 6. og 7. vindu'),
      dict(form='felt', u=48.6, z=0.5, b=4.3, h=3.55, farge=GUL, merknad='blekgult pusset felt rundt porten (foto 2)'),
      dict(form='port_rund', u=48.6, z=0.05, b=2.4, h=3.3, farge=PORT_GUL, merknad='stor rundbuet plankeport, tofløyet, i samme blekgule farge (foto 2); u fra tegningens port'),
      vindu(53.9, usikker='foto 2: avstand mot porten og hjørnet lest med perspektivet, ±1 m'),
      dict(form='felt', u=59.1, z=0.5, b=5.6, h=3.55, farge=GUL, merknad='større blekgult felt mot hjørnet (foto 2)', usikker='±1 m'),
      vindu(58.3, usikker='i det blekgule feltet (foto 2), ±1 m'),
      vindu(62.9, usikker='foto 2, ±1 m'),
      dict(form='nedlop', u=66.45, z=0.0, b=0.1, h=4.2, farge=NEDLOP, merknad='nedløp ved hjørnet (foto 2)', usikker='u ±0,3')]
FS = fasade('pb-69', 4, 'sørveggen mot vollen', 'S, mot vollen og veien langs vollen', 'foto 1 (vest og midt), foto 2 (øst mot hjørnet), HUS 12 v3c', S)
# nordveggen mot gården: HUS 12-målingen (v1b aug. 2010), formene etter fotoet
N = [dict(form='felt', u=3.85, z=0.5, b=2.6, h=3.55, farge=HVIT, merknad='lyst felt rundt døra (som på gatesida)', usikker='feltet ikke målt i v1b'),
     dict(form='port_rund', u=3.85, z=0.85, b=1.6, h=3.0, farge=[60, 58, 50], merknad='mørk dør med rundbue ved hjørnet mot østfløya (HUS 12 v1b)')]
for u in (8.25, 11.71, 15.18, 18.46, 21.66, 28.76, 32.01, 35.16, 42.62, 45.76):
    N.append(vindu(u, usikker='u fra HUS 12 (v1b, rutenettet ±2 m)'))
N += [vindu(38.21, b=1.0, usikker='to vinduer tett sammen i v1b (u 38,2 og 39,5); bredden 1,0 så de ikke går i hverandre'),
      vindu(39.46, b=1.0, usikker='se over'),
      dict(form='felt', u=25.23, z=0.5, b=4.6, h=3.55, farge=HVIT, merknad='hvitpusset portfelt (HUS 12 v1b)'),
      dict(form='port_rund', u=25.23, z=0.81, b=2.55, h=2.96, farge=[70, 72, 50], merknad='grønn tofløyet port (HUS 12 v1b: med rundbuet overlys); trappa ikke uttrykt')]
FN = fasade('pb-69', 2, 'nordveggen mot gården', 'N, mot gårdsplassen', 'HUS 12 v1b aug. 2010 (ikke i Vegars foto)', N)
W = [dict(form='felt', u=4.98, z=0.5, b=4.8, h=3.55, farge=HVIT, merknad='hvitpusset felt (HUS 12 v2 mai 2024)'),
     vindu(4.98, b=2.6, z=0.74, h=2.77, merknad='stort rundbuevindu i hvitt felt (HUS 12 v2)'),
     dict(form='felt', u=11.98, z=0.5, b=4.8, h=3.55, farge=HVIT, merknad='samme, høyre felt'),
     vindu(11.98, b=2.6, z=0.74, h=2.77, merknad='samme')]
FW = fasade('pb-69', 3, 'vestgavlen', 'V, mot hagen og vollen', 'HUS 12 v2 mai 2024', W)
E5, _ = modell_vinduer('pb-69', 5, 'u fra modellens rad (fasade_rett), formen fra Vegars foto')
FE = fasade('pb-69', 5, 'østenden mot gata', 'Ø, mot gata (hjørnet mot østfløya)', 'HUS 12 v4b apr. 2010 (lest der), ikke i Vegars foto', E5)
H69 = felles_hus(takarker=[dict(fasade='sørveggen mot vollen', u=29.5, inn=3.5, b=1.5, h=0.9, farge=[214, 212, 204])],
                 takvinduer=[dict(fasade='sørveggen mot vollen', u=25.0, inn=6.8, b=0.9, h=0.7), dict(fasade='sørveggen mot vollen', u=29.2, inn=6.3, b=0.6, h=0.5)],
                 piper=[dict(fasade='sørveggen mot vollen', u=30.9, inn=7.6, farge=[170, 86, 68])],
                 tak_merknad_sor='foto 1 og v3c: to flate takvinduer, ett lite takoppbygg (ark) med eget tak og én pipe i rød tegl; u korrigert for at de står 3,5–7,6 m inn fra veggen (kameraet ca. 30 m unna)')
A69 = ark('pb-69', 'Tøihuset, sørfløya (Askeladden 116956-7)',
          [{'del': 'foto1', 'fasade': 'sørveggen mot vollen, vest og midt: hvitt felt med rundbuet glassdør, 3 + 4 rundbuevinduer, takvinduer, ark og pipe', 'dato': '22.11.2026', 'fil': 'kilder/arkiv/pb-69/toihuset-langside-vegar-22112026.jpg', 'valgt_av': 'Vegar (fasit)'},
           {'del': 'foto2', 'fasade': 'sørveggen mot vollen, øst: tettet rundbue, blekgul plankeport i felt, felt mot hjørnet, valm/hjørnet til høyre', 'dato': '22.11.2026', 'fil': 'kilder/arkiv/pb-69/toihuset-port-valm-vegar-22112026.jpg', 'valgt_av': 'Vegar (fasit)'},
           {'del': 'v3c', 'fasade': 'samme vegg, apr. 2010 (HUS 12): feltet, 7 vinduer, pipe, ark og takluker', 'pano': 'XH2x0ZmVqlk4nyWVP9bjyA', 'dato': 'apr. 2010', 'valgt_av': 'kontroll av ståstedet'}],
          [FS, FN, FW, FE], H69, FELLES_IKKE + [{'hva': 'fire takarker mot gården og arken i vestvalmen (HUS 12)', 'hvorfor': 'ikke målt; bare arken mot vollen er med'}])

# ---------------- pb-68, nordfløya ----------------
G = [dict(form='felt', u=2.4, z=-2.0, b=2.9, h=2.6, farge=LYS, merknad='lyst pusset felt rundt den lille døra i sokkelen (foto 3)'),
     dict(form='port_rund', u=2.4, z=-2.0, b=2.0, h=2.07, farge=OLIVEN, merknad='liten rundbuet dør i olivengrønn plank, nede i sokkelen i hjørnet (foto 3)', usikker='bakken i kartet ligger ca. 0,6 m lavere enn fotoet viser (DTM)'),
     dict(form='felt', u=5.9, z=0.34, b=4.8, h=3.71, farge=LYS, merknad='stort lyst pusset felt rundt lasteluka (foto 3)'),
     dict(form='luke_rund', u=5.9, z=0.67, b=2.4, h=3.17, merknad='rundbuet lasteluke, nå glasset: sprosser i buen og over, hvit panelfylling nederst (foto 3)'),
     dict(form='skodde', ut=True, u=4.7, z=0.67, b=1.2, h=3.2, farge=SKODDE_L, merknad='tofløyet treskodde som står åpen ut fra veggen (foto 3)'),
     dict(form='skodde', ut=True, u=7.1, z=0.67, b=1.2, h=3.2, farge=SKODDE_L, merknad='samme, høyre fløy'),
     dict(form='rampe', u=5.9, z=0.67, b=2.7, lengde=9.0, farge=RAMPE, merknad='lang, slak trerampe fra luka ned til bakken mot vannet: langsgående planker i lys, grå-brun forvitret tre, tynne, lave tverrlister (3–4 cm) på den øvre delen, på stolper (foto 3; Vegar 14:15; Fable 22.11 15:00 og 17:10)', usikker='lengden ikke målt: satt så rampa når forbi fotoets underkant (kameraet 11 m fra gavlen, 1,6 m øye, 91° synsvinkel)'),
     vindu(9.2, b=1.13, z=1.63, h=1.5, merknad='lite rundbuevindu i teglen mellom lukene (foto 3)'),
     dict(form='felt', u=12.3, z=0.34, b=4.8, h=3.71, farge=LYS, merknad='samme felt, høyre luke (foto 3)'),
     dict(form='luke_rund', u=12.3, z=0.67, b=2.4, h=3.17, merknad='samme luke', usikker='høyre side står skrått i fotoet: bredden satt lik den venstre'),
     dict(form='skodde', ut=True, u=11.1, z=0.67, b=1.2, h=3.2, farge=SKODDE_M, merknad='mørke skodder (foto 3)'),
     dict(form='skodde', ut=True, u=13.5, z=0.67, b=1.2, h=3.2, farge=SKODDE_M, merknad='samme'),
     dict(form='rampe', u=12.3, z=0.67, b=2.7, lengde=9.0, farge=RAMPE, merknad='samme rampe, høyre luke'),
     dict(form='felt', u=15.0, z=-2.0, b=2.9, h=2.6, farge=LYS, merknad='lyst felt rundt døra i sokkelen, høyre hjørne'),
     dict(form='port_rund', u=15.0, z=-2.0, b=2.0, h=2.07, farge=OLIVEN, merknad='samme lille dør, høyre hjørne'),
     dict(form='nedlop', u=0.4, z=-2.0, b=0.1, h=6.2, farge=NEDLOP, merknad='nedløp i venstre hjørne (foto 3)'),
     dict(form='nedlop', u=16.66, z=-2.0, b=0.1, h=6.2, farge=NEDLOP, merknad='nedløp i høyre hjørne (foto 3)')]
FG = fasade('pb-68', 0, 'vestgavlen mot vannet', 'V, mot elva', 'foto 3 (Vegar 22.11)', G)
N5, andre = modell_vinduer('pb-68', 5)
for e in andre:   # døra mot Tøihusgaten
    N5 += [dict(form='felt', u=e[0], z=0.5, b=3.6, h=3.55, farge=HVIT, merknad='lyst felt rundt inngangen mot gata, som på sørfløya (foto 1)', usikker=TEGNING),
           dict(form='dor_rund', u=e[0], z=0.5, b=2.2, h=3.1, merknad='rundbuet glassdør ned til sokkelen mot gata, som i foto 1', usikker=TEGNING)]
FN5 = fasade('pb-68', 5, 'nordveggen mot Tøihusgaten', 'N, mot Tøihusgaten', 'ikke i Vegars foto', N5)
S1, andre = modell_vinduer('pb-68', 1)
for e in andre:
    if e[4] == 2:
        S1 += [dict(form='felt', u=e[0], z=0.5, b=round(min(e[2] + 1.6, 3.9), 2), h=3.55, farge=GUL, merknad='blekgult felt rundt porten, som i foto 2', usikker=TEGNING),
               dict(form='port_rund', u=e[0], z=0.05, b=e[2], h=3.2, farge=PORT_GUL, merknad='rundbuet plankeport som i foto 2', usikker=TEGNING)]
    else:
        S1.append(dict(form='dor_rund', u=e[0], z=0.05, b=e[2], h=2.7, merknad='rundbuet glassdør som i foto 1', usikker=TEGNING))
dorer = sorted(e[0] for e in andre if e[4] == 1)
S1.append(dict(form='felt', u=41.16, z=0.5, b=2.6, h=3.55, farge=HVIT, merknad='lyst felt rundt døra', usikker=TEGNING))
S1.append(dict(form='felt', u=62.26, z=0.5, b=2.3, h=3.55, farge=HVIT, merknad='lyst felt rundt døra', usikker=TEGNING))
S1.append(dict(form='felt', u=101.35, z=0.5, b=3.1, h=3.55, farge=HVIT, merknad='lyst felt rundt de to dørene', usikker=TEGNING))
FS1 = fasade('pb-68', 1, 'sørveggen mot gården', 'S, mot gårdsplassen', 'ikke i Vegars foto', S1)
E4, _ = modell_vinduer('pb-68', 4)
FE4 = fasade('pb-68', 4, 'østenden mot Laboratoriegaten', 'Ø, mot gata', 'ikke i Vegars foto', E4)
A68 = ark('pb-68', 'Tøihuset, nordfløya (museet)',
          [{'del': 'foto3', 'fasade': 'vestgavlen mot vannet: to lasteluker i pussede felt med skodder og ramper, lite rundbuevindu, små dører i sokkelen', 'dato': '22.11.2026',
            'fil': 'kilder/arkiv/pb-68/toihuset-gavl-ramper-vegar-22112026.jpg', 'valgt_av': 'Vegar (fasit)'}],
          [FG, FN5, FS1, FE4], felles_hus(valm_ender=['vestgavlen mot vannet', 'østenden mot Laboratoriegaten'], valm_merknad='valm i begge ender: vestenden i foto 3 (Vegar), østenden er ytterhjørnet mot gata som sørøsthjørnet i foto 2; kartets felles tak hadde gavl'), FELLES_IKKE + [{'hva': 'høyre luke står skrått i fotoet', 'hvorfor': 'bredden satt lik den venstre (2,4)'}],
          dok_extra=[{'kilde': 'ortofoto 2024 + DTM', 'klasse': 'kart', 'sier': 'gavlen mot vannet er vestenden av nordfløya (vender 285°, 30 m fra elva); bakken der ligger 5,6–5,9 moh, 2,2 m under østenden'}])

# ---------------- bnr-193870279, østfløya ----------------
E3, _ = modell_vinduer('bnr-193870279', 3)
W1, _ = modell_vinduer('bnr-193870279', 1)
AE = ark('bnr-193870279', 'Tøihuset, østfløya (Atelier & Galleri Tøihuset)', [],
         [fasade('bnr-193870279', 3, 'østveggen mot Laboratoriegaten', 'Ø, mot gata', 'ikke i Vegars foto', E3),
          fasade('bnr-193870279', 1, 'vestveggen mot gården', 'V, mot gårdsplassen', 'ikke i Vegars foto', W1)],
         felles_hus(), FELLES_IKKE)
for a in (A69, A68, AE):
    p = os.path.join(WT, 'kilder', 'husark', a['id'] + '.json')
    json.dump(a, open(p, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print(a['id'], sum(len(f['elementer']) for f in a['fasader']), 'elementer')
