# PAG-1790 GODKJENN 1: kontroll

Studio 23.11.2026 01:31–02:30, worktree `~/sot-maskin/godkj1`, gren godkj1 fra 667f98d. Bare data: `kilder/husark/<id>.json`, `kilder/arkiv/<id>/`, `rapport/godkj1/`.

## Resultat

- Forslag true: 1 (bnr-13416060). Forslag false: 14. Ingen ark har `godkjent.ja: true`.
- Ark foto | modell: 63 i `rapport/godkj1/ark/` (61 gatefasader fra kalkylens beste panorama 2019+, pitch 88,5, og to ekstra standpunkter for bnr-13415889 g1). Kontaktark: `rapport/godkj1/kontaktark.jpg`.

## Prøvebygging (ikke committet)

Bygd i et eget detached worktree (`~/sot-maskin/godkj1-bygg`, 667f98d + arkene fra godkj1) med forslagene satt til ja i kopien.

| bygging | godkjente ark | regel 52 | bildetid i bevegelse (dra, median av 3 runder, trinn 1, PW_GPU=1) |
|---|---|---|---|
| før (667f98d) | 52 | grønn | 20,3 ms |
| alle forslag ja (bnr-13416060) | 53 | grønn | 20,2 ms (×1,00) |
| alle 13 lesbare ark ja (ekstra prøve) | 65 | grønn | 20,5 ms (×1,01) |

Kravet ≤ før × 1,05 er oppfylt. Runder: før 20,2/20,3/20,3, etter 20,2/20,1/20,5, alle 13: 20,5/20,4/20,5 ms. Første måling uten GPU (swiftshader) ga 0,8 bilder/s og ble forkastet.
Alle 13 ark med minst én lest fasade går gjennom byggingen samlet. Binggården (bnr-193868363) og uthuset i Bingsgate 24 (bnr-193820883) har ingen lest fasade og ville stoppet byggingen som godkjente.

## Slik er arkene laget

- Kontrollbildene: `~/sot-maskin/godkj1-verktoy/kskudd.py` (kalkylens «idag»-panorama per gatefasade, blikk mot veggens midte, vannrett), hentet med `verktoy/sv_hent.mjs` til `rapport/godkj1-sv/sv` (gitignorert lokalt, ikke committet).
- Modellen: `render.sh` bygger i godkj1-bygg med arkene godkjent i kopien og tegner med `verktoy/gatekamera.mjs` fra samme ståsted (kopi av `husark_kontroll.py` med merknad i arket).
- **Papirtoningen er tatt ut i kontrollbygget.** Kartet toner ut i papiret 380–600 m fra (10, 0) (src/01, `smoothstep(380.,600.,rr)`). Cicignon ligger ca. 530 m ute, så 11 av husene tegnes nesten hvite uten vinduer i det publiserte kartet. I kontrollbygget er grensa flyttet til 3800–6000 m i den bygde HTML-en; det står på hvert ark. Koden er ikke endret.
- Modellbildet står i ca. 0,75 av fotoets målestokk på alle avstander (fork C). Proporsjonene er lest relativt; det ligger trolig i synsvinkelen mellom Street View-lenka og gatekameraet, ikke i husene.
- Renderen metter gule og okre vegger mer enn fotoet (oker blir oransje, grå puss olivengrå). Fargene i arkene er derfor omtrentlige; arkets farge er lest fra fotoet med hvitbalanse.

## Funn som gjelder flere hus

- **Fasadene:** 14 stemmer, 19 har avvik (14 av dem er kirka), 29 er ikke lest eller usett, av 62 (bnr-193867529 regnet med alle 14). For de fleste usette står nabohus, hekker eller gjerder foran, selv om kalkylen sa «sett i dag». Nærplanet klipper huset rett foran kameraet i modellen, så modellen viser fri sikt der fotoet er sperret. Teglblokka i Ridehusgata 4 mangler i modellen.
- **Omriss som må deles før godkjenning:** bnr-13416575 (utbygg mot nord), bnr-193820409 (lav vestfløy), bnr-193868428 (gårdsmuren som vegg 5), bnr-193820417 (kiosken står vest for omrisset, omrisset er bare garasjen), pb-2 (Provianthusets omriss har en spiss foran SØ-fasaden).
- **Kirka** (bnr-193867529) tegnes av src/06. Et godkjent ark endrer ikke form eller farge, men legger arkets vinduer oppå `kirke.vinduer` (doble vinduer i nordgavlen).
- **SEFRAK motsagt:** bnr-13416060 (saltak → valm). **DOM motsagt:** pb-2 (gavl → helvalm i foto).

## Per hus

| id | forslag | rettet | ikke_uttrykt / mangler |
|---|---|---|---|
| bnr-193867529 | false | hus.mone 14,5 fra DOM/tak_dom (arket stoppet uten møne) | form/høyder/farger tegnes av src/06 og ikke av arket; godkjenning gir doble vinduer i nordgavlen (kirke.vinduer står igjen under arkets elementer); tårnet 1,3 bredt/1,6 høyt etter Vegars landemerke-valg; armene ser mindre ut i modellen (ikke målt); 13 av 14 fasader ikke lest som elementer |
| bnr-193868363 | false | takform helvalm (foto mai 2024 og nov. 2020 + SEFRAK + DOM), takfarge rødbrun tegl 151/126/110 (foto, hvitbalansert; var grå 188/188/192), møne 11,8 og takfot 7,3 fra DOM (takfoten var gammel modellverdi 5,6) | ingen gatefasade lest med mål (g3 for nær, g1 dekket av lastebil; N-sida sett over hagen mai 2024) |
| bnr-193868428 | false | takform helvalm (foto g3 okt. 2019 og g4 okt. 2022 + SEFRAK), fire kjellerluker lagt inn på NV-sida (u 2,6 og 13,9), lest_u [2, 18,5] | vegg 5 er gårdsmuren med plankegjerde (omrisset må deles); SØ-gavlen bare sett fra 65°; rundbuevinduer og kvaderfuger |
| pb-2 | false | takform helvalm (foto g0 mai 2024 og g4 nov. 2020 + SEFRAK; DOM leste gavl) i hus.takform, så arket går gjennom byggingen | Provianthusets omriss tegner en vegg rett foran SØ-fasaden; NØ-gavlen bak modellens trær; NV-sida usett (eneste 2019+-panorama er svart); veggens lengde 9,5 mot 10,95/10,5 |
| bnr-13415889 | false | veggfarge 216/206/188 fra sol i g0 (var skyggeverdien 174/161/138) | mansardtak med frontispis og arker (modellen tegner lavt valmtak), modellens takarker som høye kasser, balkongen |
| bnr-13416575 | false | takform sal med mønet langs sørfasaden (mone_langs), møne 8,0 (DOM-ruter), takarker: lest (modellens to arker tatt ut) | takfallet (omrisset med utbygg mot nord gir for slakt tak, må deles), markiser, takvinduer |
| bnr-13416060 | true | takfarge 182/158/145 (ortofoto), møne 11,0 (DOM), takform valm (ortofoto+DOM, SEFRAK saltak motsagt), hjørnefasaden SØ med to vinduer lagt inn (g6) | hjørnetårn med spir og karnapp, gesimser, kjellervinduer, piper |
| bnr-13416370 | false | ingen felt; usett og ikke_uttrykt presisert, skråfoto 2024 i arkivet | fronten 8,3 m mot omriss 9,1 m (omrisset eies av registeret); bakfløya mot gården; panel |
| bnr-193820417 | false | takform flatt (mone = takfot 3,19); vegg hvit 238/238/234 (g0 sep. 2022 hvitbalansert mot porten); tak grå 150/152/148 (skråfoto 2024) | selve kiosken (4,5 m, vest for omrisset) mangler: omrisset dekker bare garasjetilbygget (DOM) |
| bnr-193820883 | false | vegg, tak, listverk (skråfoto 2024), takfot 3,5 og møne 5,5 (DOM), pult med hoy_side mot nord; arket går nå gjennom legg_paa_husark (med dummyfasade) | sørsida med vinduer og dør (bare skråfoto, ikke målt) |
| bnr-13416362 | false | takarker: lest (fotoet viser ingen arker, modellen hadde tre); vinduet i 2. etasje (z 4,01) tatt ut av fasaden | østfløyens høye gavl og 2. etasje, vinduet der, to takvinduer (ikke målt), pipene (2 i foto, 3 i modell), panel og ornament |
| bnr-13418292 | false | veggfarge (sol, hvitbalansert mot vindskien: 226/174/96 i stedet for skyggeverdi 141/101/56), listverk hvitt, to små vinduer på vestveggen, sørgavlen lest (vippeport 3,6 × 2,0 og gavlvindu) | X-sprosser; postkasser; nordveggen usett i 6 panoramaer; omrisset kanskje 10 % for stort |
| bnr-13416427 | false | takarker lest (modellens to arker tatt ut), to flate takvinduer og murt pipe ved u 5,6 lagt inn fra g2 | vestgavlen usett (bnr-13418292 1–2 m foran); sokkelen skjult; stående panel |
| bnr-13416559 | false | u på sørfasaden −1,95 (hjørnene i g2/v2), terrassedøra tofløyet med overlys, to arker mot sør og to piper på mønet fra skråfoto N/v2/g2, modellens nordark tatt ut (takarker lest) | rundbuevinduer i arkene, glass i døra, vest- og østgavlen ikke målt, nordsida usett |
| bnr-193820409 | false | ingenting i feltene; funnene ført i ikke_uttrykt | lav vestfløy i nordfasaden (omrisset må deles), piper ikke målt, vestvegger skjult av teglblokka i Ridehusgata 4 (som mangler i modellen), sørgavlen bak gran |

## Per fasade

**bnr-193867529**: g0: avvik: N (mai 2024, 19 m): foto 2 rundbuevinduer + dør i rundbuet omramming; modell uten godkjenning 3 høye vinduer, ingen dør; med godkjenning arkets elementer oppå de tre (dobbelt); g1: avvik: Ø (nov. 2020, 37 m, løv av): østarmen med valm sett; modellens trær står i fullt løv foran; g2: avvik: N (nov. 2020, 26 m): nordarmen og tårnet; som g0; g3: avvik: Ø (nov. 2020, 23 m): østarmens ende med valm; modellen viser kirka mindre og lenger unna; g4: avvik: S (nov. 2020, 28 m): teglbygget foran sørarmen står også i modellen; kirka delvis skjult; g5: avvik: Ø (nov. 2020, 23 m): østsida, valm og vinduer; modellen mindre; g6: avvik: S (nov. 2020, 19 m, 31°): sørarmens langside; høye vinduer i modellen mot rundbuevinduer i fotoet; g7: avvik: V (nov. 2020, 39 m): tårnet mot vest med dør, rundvindu og ur; modellens tårn bredere og høyere (visning 1,6), uten ur; g8: avvik: S (nov. 2020, 25 m): sørarmen med dør; som g6; g10: avvik: S (nov. 2020, 25 m): sørarmens ende; modellen mindre; g11: avvik: V (mai 2024, 16 m): tårnfoten med dør i omramming, ovalt vindu, ur; modellen: brun dør, runde vinduer, tårnet nærmere/større; g12: avvik: N (nov. 2020, 31 m): nordsida av vestarmen; trær foran i modellen; g14: avvik: N (nov. 2020, 31 m): nordsida; modellen mindre; g15: avvik: V (nov. 2020, 29 m): vestarmen og tårnfoten; tårnet nær og stort i modellen

**bnr-193868363**: g1: ikke lest: lastebil foran (nov. 2020); nordsida sett fra 31 Kirkegaten mai 2024 (27–37 m, 36–45°): to etasjer, sju akser, to takarker; g2: ikke lest: SØ-hjørnet sett skrått (mai 2024) og fra 28 Kirkegaten nov. 2020; g3: ikke lest: 6,9 m fra veggen, takfoten og veggens ender utenfor bildet

**bnr-193868428**: g2: stemmer etter rettingen (vinduer, luker, sokkel; rundbue tegnes som sprossevindu); g3: stemmer (vindu, rundbuet kjellerdør, valm); g4: ikke lest: 65° fra normalen; g5: avvik: veggen er et plankegjerde på mur, ikke husvegg (omrisset)

**pb-2**: g0: avvik: Provianthusets omrisspiss dekker fasaden i modellen; g4: avvik: modellens trær står foran gavlen; v3: ikke lest: eneste panorama 2019+ er svart, ingen andre innen 60 m

**bnr-13415889**: g0: vindusrad og antall stemmer, taket ikke (mansard); g1: ikke lest: nabohus/hekk i 4 panoramaer (sep. 2022, mai 2024 ×3); g3: stemmer i vinduer, sokkel; taket ikke (mansard)

**bnr-13416575**: g11: stemmer; g0: ikke lest: gjerde/Ridehusgata 3 og 8; g2: ikke lest: Cicignongata 5s port/garasje, Ridehusgata 6; g3: ikke lest: Bings gate 17/19/24 foran; g10: ikke lest: Cicignongata 5 foran; g12: ikke lest: Ridehusgata 3 og murhuset i Ove Ramms gate foran

**bnr-13416060**: g5: stemmer; g6: stemmer etter at hjørnefasaden ble lagt inn; g7: stemmer

**bnr-13416370**: g5: stemmer: tre krysspostvinduer, takfot 2,75, saltak, hvit vegg, grågrønne karmer, rød tegl; modellveggen 0,8 m for lang mot vest; g4: ikke lest: sperret av Ridehusgata 10 (mai 2024); g3: ikke lest: huset ses ikke gjennom innkjørselen (mai 2024); g7: ikke lest: som g3

**bnr-193820417**: g0: avvik: modellen viser bare garasjetilbygget (port stemmer, flatt tak nå); den høye kiosken vest for det mangler i omrisset; g1: ikke lest: hekk og trær (sep. 2022); g2: ikke lest: grått panelhus rett foran (mai 2024); g3: ikke lest: Ridehusgata 4 rett foran (sep. 2023)

**bnr-193820883**: g2: ikke lest: sperret av Ridehusgata 12 (mai 2024)

**bnr-13416362**: g0: stemmer etter rettingen: fem vinduer, takfot 3,85, saltak, farger fra fotoet; omrisset ca. 0,8 m lengre enn huset; østfløyen ikke uttrykt; g3: ikke lest: stillas og murhus foran (mai 2024); tidligere k3/k3n (2024, 2017) også sperret; g4: ikke lest: rhododendron og nabohus (nov. 2020); k4n (2009) også sperret

**bnr-13418292**: g0: stemmer (lest i denne saken); g1: stemmer; g2: usett: kaféen i Ferjestedsveien 18 står foran; prøvd 5 panoramaer til (2022, 2024)

**bnr-13416427**: g2: stemmer etter retting; g5: usett: Ridehusgata 12 og uthuset bnr-13418292 står foran

**bnr-13416559**: g2: stemmer etter retting; g3: ikke lest: bjørk og hekk foran (sep. 2022); skråfoto W viser to vinduer og dør med baldakin; g1: ikke lest: 32 m bak hekk og trær; g0: ikke lest: 70 m, 66°, bare taket

**bnr-193820409**: g1: avvik: gavlkropp + lav fløy, kartet tegner to etasjer over hele bredden; g2: stemmer; g0: usett: teglblokka Ridehusgata 4 foran; g4: usett: teglblokka Ridehusgata 4 foran; g3: ikke lest: gran og hekk foran

## Usett etter punkt 4

For hver fasade som ikke er lest, er minst kalkylens panorama og de andre panoramaene 2019+ innen rekkevidde prøvd (nabogater og løv av der de finnes); hva som ble prøvd, står i `kilder/arkiv/<id>/` og i arkets `grunn`. «Usett» gjelder panoramaene som ble prøvd.

## Merknad om regelen for forslag

bnr-13418292 og bnr-13416427: alt som er sett, stemmer, men én gatefasade (g2 og g5) er usett fordi nabohus står foran. Forslaget er satt false for å behandle dem likt med de andre husene. Godtar Fable en usett gatefasade, kan de to godkjennes slik de står.
