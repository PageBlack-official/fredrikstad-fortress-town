# GEOMETRI 1 (PAG-1970): omriss og terreng etter DOM/DTM, 14 hus

Verktøy: `python3 verktoy/omriss_dom.py <id …> --skriv --bilde rapport/geometri1/ark` (metode i LESMEG, «Omriss og terreng fra DOM/DTM»).
Kalibrering mot 103 godkjente husark (288 vegger): kanten = 0.21 + 0.19·sin(retn) + 0.35·cos(retn) m, rest p25–p75 -0.26…0.21 m.
Bilder (lokalt, ikke i git): rapport/geometri1/ark/<id>-dom.jpg = før | etter på ortofoto 2024 (rødt før, grønt flyttet, cyan deler, magenta bort, gult DOM-kropper), <id>-1-<del>.jpg = foto | modell med arket godkjent i kopi.

Godkjent: 0 av 14. Kartet er uendret (ingen ark godkjent); geometrien står som data i arkene til de godkjennes.

| hus | navn | m² før → hovedkropp | verktøyet endret | terreng | lest fasader | godkjent / grunn |
|---|---|---|---|---|---|---|
| bnr-13416559 | Ove Ramms gate 10 (SEFRAK: bolighu | 130.7 → 130.7 | flyttet +0.83/+0.15 m (ortofoto-kant 44.0→50.5) | bakke ved veggene 0.18…0.35 (DTM), kartets fot 0.28 mot DTM-median 0.27 | 3 | Prøvebygd godkjent i kopi (ark 1-q2g/q1g/q2a/q1a/k2b/k2h): vestgavlen tegnes uten karnappen fotoet viser (q2g), så ikke alt som er sett stemmer. |
| bnr-193868363 | Binggården | 237.0 → 237.0 | – | bakke ved veggene 0.24…1.11 (DTM), kartets fot 0.56 mot DTM-median 0.59 | 3 | nei: hinderet kan ikke avgjøres fra DOM/DTM (se kan ikke) |
| bnr-193868479 | uthus I, Torvgaten 60 A | 56.8 → 27.5 | del 29.3 m² pult takfot 4.3/møne 6.3 | bakke ved veggene 0.39…0.77 (DTM), kartets fot 0.6 mot DTM-median 0.6 | 1 | Prøvebygd godkjent i kopi (ark 1-q0i): modelltrærne foran uthuset dekker de to kroppene, så SØ-veggen kan ikke kontrolleres i arket. |
| pb-2 | Sprøytehuset / Proviantboden (ved  | 63.5 → 63.5 | – | bakke ved veggene -0.48…-0.16 (DTM), kartets fot -0.32 mot DTM-median -0.25 | 3 | nei: hinderet kan ikke avgjøres fra DOM/DTM (se kan ikke) |
| pb-3 | Garasjen ved Bings gate 24 | 66.4 → 54.4 | bort 12.0 m² (utenfor DOM-kanten mot Ø) | bakke ved veggene -1.29…-0.79 (DTM), kartets fot -1.21 mot DTM-median -1.11 | 1 | Prøvebygd godkjent i kopi (ark 1-a1n/q0a): fronten er nå 3,5 m (fotoet 3,2), men porten tegnes som panel med liten dør der fotoet viser en bred leddport, og veggen tegnes mettet oransje mot fotoets beige. |
| bnr-6276482 | Heibergs gate 31 (hvit enebolig me | 121.4 → 107.0 | del 14.4 m² pult takfot 2.4/møne 6.3 | bakke ved veggene -2.51…-2.2 (DTM), kartets fot -2.65 mot DTM-median -2.37 | 2 | DOM kan ikke skille mansard fra saltak (GAMLEBYEN PAG-1738); del 2 (pult 2,4/6,3 mot N) er en lav kropp i DOM, ikke kontrollert i foto. Lesebildene v5b/v6b finnes ikke lenger lokalt. |
| bnr-193870201 | Voldgaten 1, hovedhuset (SEFRAK 01 | 270.3 → 246.5 | del 18.1 m² sal takfot 2.6/møne 4.3; bort 5.7 m² (utenfor DOM-kanten mot NV) | bakke ved veggene 1.08…1.65 (DTM), kartets fot 1.54 mot DTM-median 1.46 | 2 | nei: hinderet kan ikke avgjøres fra DOM/DTM (se kan ikke) |
| bnr-193820417 | Transformatorkiosken, Ove Rams gat | 20.9 → 20.9 | – | bakke ved veggene -1.39…-1.14 (DTM), kartets fot -1.23 mot DTM-median -1.18 | 1 | nei: hinderet kan ikke avgjøres fra DOM/DTM (se kan ikke) |
| pb-40 | kjellernedgang med saltak (overbyg | 12.2 → 12.2 | – | bakke ved veggene 0.58…1.95 (DTM), kartets fot 1.4 mot DTM-median 0.93 | 0 | nei: ingen lest fasade (usett, TEGN USETT) |
| bnr-193868312 | Uthus i Rosinggården, Torvgata 61  | 101.1 → 79.6 | del 21.5 m² pult takfot 2.8/møne 4.4 | bakke ved veggene 0.9…1.65 (DTM), kartets fot 1.14 mot DTM-median 1.08 | 0 | nei: ingen lest fasade (usett, TEGN USETT) |
| bnr-193971210 | Kommisjonsgårdens uthus, Færgeport | 91.3 → 91.3 | – | bakke ved veggene -0.65…0.74 (DTM), kartets fot 0.04 mot DTM-median 0.46 | 2 | nei: hinderet kan ikke avgjøres fra DOM/DTM (se kan ikke) |
| pb-44 | bod i hagen til Heibergs gate 41 | 10.9 → 10.9 | – | bakke ved veggene -1.69…-1.53 (DTM), kartets fot -1.57 mot DTM-median -1.63 | 0 | nei: ingen lest fasade (usett, TEGN USETT) |
| bnr-6246729 | garasje bak Heibergs gate 43 | 55.8 → 46.6 | bort 9.2 m² (utenfor DOM-kanten mot NØ) | bakke ved veggene -1.59…-1.13 (DTM), kartets fot -1.35 mot DTM-median -1.4 | 0 | nei: ingen lest fasade (usett, TEGN USETT) |
| bnr-193972411 | Sindinggården, uthus i gården, Tol | 280.9 → 261.5 | del 17.2 m² pult takfot 1.9/møne 4.4; bort 2.2 m² (utenfor DOM-kanten mot NV) | bakke ved veggene -1.42…-0.15 (DTM), kartets fot -1.29 mot DTM-median -1.01 | 0 | nei: ingen lest fasade (usett, TEGN USETT) |

## Kan ikke avgjøres fra DOM/DTM (fra geometri_dom.kan_ikke)

- bnr-13416559: bakken foran veggen faller 1.9 m mellom 3.5 og 7.0 m ut; DTM 1 m og kartet (2 m) tegner en skråning, ikke en mur. En terrassemur kan ikke føres i husarket
- bnr-13416559: bakken foran veggen faller 1.7 m mellom 2.5 og 5.0 m ut; DTM 1 m og kartet (2 m) tegner en skråning, ikke en mur. En terrassemur kan ikke føres i husarket
- bnr-193868479: DOM-kanten står +2.94 m utenfor veggen (etter kalibreringen -0.18), og hele huset er ikke forskjøvet: én vegg kan ikke flyttes ut i husarket (deler[] kan bare ta bort eller dele)
- bnr-193870201: ligger inne i omrisset (0.0 m mot ytterveggen): innergård, takark eller lavere takparti, ikke et eget bygg
- bnr-193820417: DOM-kantene sier flytt (rest 0.17 m), men ortofoto 2024 motsier: kantstyrken langs veggene faller fra 127.0 til 62.5. Trolig et tilstøtende bygg eller takutstikk i DOM; ikke flyttet
- bnr-193820417: DOM-kanten står +1.04 m utenfor veggen (etter kalibreringen +0.34), og hele huset er ikke forskjøvet: én vegg kan ikke flyttes ut i husarket (deler[] kan bare ta bort eller dele)
- pb-40: DOM − DTM over 1.8 m i 0 av 13 ruter inne i omrisset (p90 0.88): bygget er for lavt eller for lite for 1 m-rutene
- bnr-193868312: delen blir 5.8 m² av 101.1
- pb-44: DOM − DTM over 1.8 m i 1 av 11 ruter inne i omrisset (p90 1.77): bygget er for lavt eller for lite for 1 m-rutene
- bnr-6246729: DOM-kantene sier flytt (rest 0.39 m), men ortofoto 2024 motsier: kantstyrken langs veggene faller fra 88.7 til 81.2. Trolig et tilstøtende bygg eller takutstikk i DOM; ikke flyttet

## Retterunde 2 (CEO 27.11 15:09, vei A): omriss_dom skrevet inn i arkets tegning

Kall: `python3 verktoy/husregister_ark.py --tegning <id …>` (verktoy/geometri_dom_tegning.py). Regel 52 er urørt i kravet (kartet = arkets tegning) og sjekker nå også delene i tegningen. c2947db6 (laget i datalag) er ikke flettet inn.

Før (rask-samlet dc1ddf2c) og etter: dom_sjekk OPPFYLT, 44 OK, 48 OK, 52 OK (103 godkjent). diffhus 512 → 517 bygg: de 8 husene + 5 deler endret, ellers ingenting. Bildetid dra (PW_GPU, RUNDER=5) median 23,9 → 23,9 ms.

- **bnr-13416559**: 130.7 → 130.7 m²; flyttet +0.83/+0.15 m (ortofoto-kant 44.0→50.5)
  - vinduer tatt av delens vegg (fra tegningen): ingen
  - utfylling-v39 ikke tegnet: 0
- **bnr-193868479**: 56.8 → 27.2 m²; deler: hus 29.3 m² (takfot 4.3/møne 6.3, pult); 2 takark(er) fra modellen over delen tatt ut
  - vinduer tatt av delens vegg (fra tegningen): vindu (-29.56, 35.11) på bnr-193868479~1: dom2015 takfot 4.3 m < vinduets topp 5.25 m; vindu (-31.55, 30.49) på bnr-193868479~1: dom2015 takfot 4.3 m < vinduets topp 5.25 m
  - utfylling-v39 ikke tegnet: 1
  - «ikke sett» bnr-193868479~1: alle vegger uten vinduer (deler[].felt_kilder.vegger)
  - «ikke sett» bnr-193868479: 0° (2,4 m), 77° (1,0 m), 83° (1,7 m)
- **pb-3**: 66.4 → 54.3 m²; deler: bort 12.0 m²
  - vinduer tatt av delens vegg (fra tegningen): ingen
  - utfylling-v39 ikke tegnet: 12
  - «ikke sett» pb-3: 98° (15,6 m)
- **bnr-6276482**: 121.4 → 106.5 m²; deler: hus 14.4 m² (takfot 2.4/møne 6.3, pult); 1 takark(er) fra modellen over delen tatt ut
  - vinduer tatt av delens vegg (fra tegningen): ingen
  - utfylling-v39 ikke tegnet: 2, av dem over delens takfot: vindu (182.91, -333.27): dom2015 takfot 2.4 m < vinduets topp 3.10 m; vindu (183.15, -333.01): dom2015 takfot 2.4 m < vinduets topp 6.54 m
  - «ikke sett» bnr-6276482~1: alle vegger uten vinduer (deler[].felt_kilder.vegger)
  - «ikke sett» bnr-6276482: 0° (2,0 m), 285° (1,0 m), 8° (1,8 m), 277° (2,0 m)
  - kildemerker som fulgte veggen: {"fasade_rett": {"fra_til": {"6": 9}, "til_del": {"5": ["bnr-6276482~1", 3]}, "borte": []}}
- **bnr-193870201**: 270.3 → 252.0 m²; deler: hus 18.2 m² (takfot 2.6/møne 4.3, sal), bort 5.7 m²
  - vinduer tatt av delens vegg (fra tegningen): ingen
  - utfylling-v39 ikke tegnet: 6, av dem over delens takfot: vindu (7.76, -167.0): dom2015 takfot 2.6 m < vinduets topp 5.30 m; vindu (9.13, -164.05): dom2015 takfot 2.6 m < vinduets topp 5.30 m; vindu (11.13, -163.94): dom2015 takfot 2.6 m < vinduets topp 5.30 m
  - «ikke sett» bnr-193870201~1: alle vegger uten vinduer (deler[].felt_kilder.vegger)
  - «ikke sett» bnr-193870201: 280° (2,8 m), 14° (1,0 m), 270° (1,0 m), 0° (1,0 m), 286° (1,8 m)
  - kildemerker som fulgte veggen: {"fasade_tegning": {"fra_til": {"4": 3, "3": 2}, "til_del": {}, "borte": []}, "fasade_rett": {"fra_til": {"4": 3}, "til_del": {}, "borte": []}}
- **bnr-193868312**: 101.1 → 79.4 m²; deler: hus 21.5 m² (takfot 2.8/møne 4.4, pult)
  - vinduer tatt av delens vegg (fra tegningen): ingen
  - utfylling-v39 ikke tegnet: 0
  - «ikke sett» bnr-193868312~1: alle vegger uten vinduer (deler[].felt_kilder.vegger)
  - «ikke sett» bnr-193868312: 86° (3,4 m), 1° (1,0 m), 90° (2,0 m), 179° (1,0 m), 97° (2,0 m)
  - kildemerker som fulgte veggen: {"fasade_tegning": {"fra_til": {}, "til_del": {"7": ["bnr-193868312~1", 8]}, "borte": []}}
- **bnr-6246729**: 55.8 → 46.5 m²; deler: bort 9.2 m²
  - vinduer tatt av delens vegg (fra tegningen): ingen
  - utfylling-v39 ikke tegnet: 4
  - «ikke sett» bnr-6246729: 43° (8,0 m)
- **bnr-193972411**: 280.9 → 263.3 m²; deler: hus 17.2 m² (takfot 1.9/møne 4.4, pult), bort 2.2 m²
  - vinduer tatt av delens vegg (fra tegningen): ingen
  - utfylling-v39 ikke tegnet: 0
  - «ikke sett» bnr-193972411~1: alle vegger uten vinduer (deler[].felt_kilder.vegger)
  - «ikke sett» bnr-193972411: 180° (1,0 m), 248° (1,4 m), 180° (1,5 m), 270° (1,0 m), 180° (2,0 m), 225° (1,4 m)
  - kildemerker som fulgte veggen: {"fasade_tegning": {"fra_til": {"9": 13, "10": 14}, "til_del": {"5": ["bnr-193972411~1", 0]}, "borte": []}}
