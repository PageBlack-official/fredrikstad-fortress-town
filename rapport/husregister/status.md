# Husregisteret: status

351 hus i Gamlebyen-avgrensningen (samme utvalg som husark-kalkylen).

## Tilstand per hus

| tilstand | hus |
|---|---|
| ferdig | 0 |
| ukontrollert | 45 |
| ukjent | 218 |
| roedt | 88 |

## Hva kartet tegner huset fra

| grunnlag | hus |
|---|---|
| arkets tegning | 276 |
| husark | 71 |
| dom | 4 |
| mangler | 0 |

Tegning eldre enn råmaterialet (leses inn på nytt med `husregister_ark.py --tegning <id>`): 13 hus.

## Kilde per felt (antall hus)

| felt | dokument | husark | maalt | tegning | foto | dom | utfylling | ukjent | justering |
|---|---|---|---|---|---|---|---|---|---|
| omriss | 0 | 0 | 262 | 74 | 1 | 4 | 2 | 8 | 0 |
| hoyde | 0 | 71 | 209 | 1 | 2 | 5 | 56 | 7 | 0 |
| takform | 0 | 52 | 2 | 204 | 78 | 6 | 0 | 9 | 0 |
| vegg | 0 | 71 | 0 | 151 | 77 | 13 | 36 | 3 | 0 |
| tak | 0 | 71 | 0 | 108 | 153 | 9 | 4 | 6 | 0 |
| sokkel | 0 | 23 | 0 | 0 | 57 | 1 | 0 | 0 | 0 |
| piper | 0 | 10 | 2 | 189 | 59 | 9 | 0 | 2 | 0 |
| vinduer | 0 | 15 | 0 | 14 | 21 | 7 | 239 | 55 | 0 |

## Vinduer, dører og porter: 5073 elementer

- utfylling: 2471 (49 %)
- foto: 1020 (20 %)
- husark: 717 (14 %)
- tegning: 689 (14 %)
- dom: 151 (3 %)
- ukjent: 25 (0 %)

## Felt uten kilde (antall hus)

- vinduer: 294
- hoyde: 63
- vegg: 39
- omriss: 10
- tak: 10
- takform: 9
- piper: 2

## Rødt: kilden i husarket motsier kartet

- Marketenteriet (bnr-193868037): kilden sier halvvalm (kilde: RA 116956-25: «avstumpet valmtak»; SEFRAK 0106-1105-289: «Halvvalmtak»; v0 viser halvvalm ), modellen tegner sal
- Sprøytehuset / Proviantboden (pb-2): kilden sier valm (kilde: Street View g0 mai 2024 (SØ-sida: takflaten er et trapes, mønet kortere enn takfoten) og g), kartet tegner gavler (opptil 1.7 m)
- Artillerismien (bnr-193867324): kilden sier halvvalm (kilde: SEFRAK 0106-1105-290: «Halvvalmtak»; v3 og v2 viser valmede ender (SØ-enden helt valmet, j), modellen tegner valm
- bnr-13416575 (bnr-13416575): kilden sier saltak (kilde: SEFRAK 0106-0301-092: «Vanlig saltak»; v11 og v10 viser gavl mot øst og vest), kartet tegner valm uten gavler
- bnr-13384452 (bnr-13384452): kilden sier valm (kilde: Street View sep. 2026 v2nh (pano h4fi-mX6bPjePgRsgD8UIQ, fra Heibergs gate, 3° på veggen, ), kartet tegner gavler (opptil 2.87 m)
- bnr-13384460 (bnr-13384460): kilden sier valm (kilde: Street View v3b apr. 2024: takutstikk rundt alle hjørner, ingen gavl mot gata eller endene), kartet tegner gavler (opptil 0.6 m)
- bnr-6276520 (bnr-6276520): kilden sier mansard (kilde: Street View v6b apr. 2024 (bratt nedre takflate med knekk ved z 6,9 mot Heibergs gate) og ), modellen tegner valm
- bnr-13384401 (bnr-13384401): kilden sier valm (kilde: Skråfoto Blom/Terratec Urbex 2024 (kommunekartet, opptak 02.05.24), retning N, Ø, S og V (), kartet tegner gavler (opptil 0.93 m)
- bnr-6276393 (bnr-6276393): kilden sier valm (kilde: Street View v1 sep. 2026 og v0b apr. 2024: fire takflater, pipe midt på), kartet tegner gavler (opptil 0.82 m)
- bnr-193972152 (bnr-193972152): kilden sier pult (kilde: DOM − DTM (stiger jevnt fra NØ-veggen til SV-veggen) og Street View v1l mai 2024 (takflate), modellen tegner sal
- bnr-6242812 (bnr-6242812): kilden sier valm (kilde: skråfoto Urbex 02.05.2024 mot S og mot W: helvalm i begge ender over hovedhuset), kartet tegner gavler (opptil 5.11 m)
- bnr-193868541 (bnr-193868541): kilden sier pult (kilde: SEFRAK 0106-1105-137: «Pulttak», 2 etasjer, 5,0 × 3,8 m; Street View k3: rett takkant mot ), modellen tegner sal
- bnr-193867855 (bnr-193867855): kilden sier mansard (kilde: SEFRAK 0106-1105-142: «Mansardtak», 12,8 × 8,0 m; knekken i gavlen ses i Street View k4 ma), modellen tegner sal
- bnr-6251323 (bnr-6251323): kilden sier mansard (kilde: SEFRAK 0106-1105-201 (mansardtak) + DOM − DTM tverrprofil (bratt nedre del 2 m, slakere øv), modellen tegner sal
- bnr-193868630 (bnr-193868630): kilden sier pult (kilde: Fredrikstad kommunes skråfoto 2024 (N, S, V, E; hus21-verktoy/skraa, ikke committet): én t), modellen tegner valm
- bnr-6251765 (bnr-6251765): kilden sier pult (kilde: Fredrikstad kommunes skråfoto (Blom/Terratec Urbex) 2024, retning N/Ø/S/V (hus24-verktoy/s), modellen tegner sal
- bnr-193971970 (bnr-193971970): kilden sier pult (kilde: skråfoto 2024-05-02 (kamera mot S) og Street View g1a okt. 2022 / g1b mai 2024: takflaten ), modellen tegner sal
- bnr-193972624 (bnr-193972624): kilden sier pult (kilde: Kartverket DOM1 − DTM1 (planfit: jevnt fall 8,6 → 5,1 mot SSV fra nordveggen v4, rest-std ), modellen tegner sal
- bnr-193972179 (bnr-193972179): kilden sier pult (kilde: Skråfoto 2024 ser mot S (takflaten stiger fra den brune NØ-veggen mot SV) og DOM − DTM (je), modellen tegner flatt
- bnr-193868398 (bnr-193868398): kilden sier halvvalm (kilde: SEFRAK 0106-1105-172 (halvvalmtak); skråfoto Blom/Terratec Urbex 02.05.2024 retning S og V), modellen tegner vinkel:sal+sal
- pb-7 (pb-7): kilden sier pult (kilde: Street View v0 mai 2024 (takprofilen stiger mot NØ i gateveggen) og DOM k4 (faller fra 4,8), modellen tegner sal
- bnr-193867693 (bnr-193867693): kilden sier valm (kilde: skråfoto Urbex 02.05.2024 (kamera mot N og E): valm mot SV, takflaten går inn i naboen mot), kartet tegner gavler (opptil 3.0 m)
- bnr-193867707 (bnr-193867707): kilden sier valm (kilde: Urbex skråfoto 2024 mot V og S (lokalt, ikke committet)), kartet tegner gavler (opptil 2.34 m)
- bnr-193867790 (bnr-193867790): kilden sier valm (kilde: SEFRAK 0106-1105-076 «Helvalmtak»; valmen over hjørnet ses i v5 mai 2024), kartet tegner gavler (opptil 3.09 m)
- pb-8 (pb-8): kilden sier saltak (kilde: skråfoto 02.05.2024 mot N og V: hovedkroppen langs gata har takflate mot gata og møne para), kartet tegner valm uten gavler
- bnr-193870252 (bnr-193870252): kilden sier valm (kilde: Street View v1b apr. 2010 + skråfoto 2024 + SEFRAK), kartet tegner gavler (opptil 2.44 m)
- Færgeporten (pb-9): kilden sier valm (kilde: skråfoto 02.05.2024 (Ø og V): hel valm i begge ender over portalene; Street View v2 og v0b), kartet tegner gavler (opptil 2.87 m)
- Kongeporten (pb-10): kilden sier pyramide (kilde: Askeladden 116956-54 («tegltekket pyramidetak … fløystang og fløy») og Street View v2 mai ), kartet tegner gavler (opptil 1.69 m)
- Mellomporten (pb-11): kilden sier pyramide (kilde: Askeladden 116956-53 («tegltekket pyramidetak som krones av en dreiet knapp») og Street Vi), kartet tegner gavler (opptil 1.29 m)
- pb-13 (pb-13): kilden sier pult (kilde: Street View v2b nov. 2020 (taklinja faller fra V mot Ø over gatefasaden) og DOM tvers 7,5 ), modellen tegner valm
- bnr-193974767 (bnr-193974767): kilden sier pult (kilde: Fredrikstad kommunes skråfoto (Blom/Terratec Urbex) 02.05.2024, N og W (hus21-verktoy/skra), modellen tegner sal
- bnr-193972144 (bnr-193972144): kilden sier pult (kilde: skråfoto 2024 ser mot S (takflaten stiger fra N-veggen bort fra kameraet, vindski med besl), modellen tegner sal
- bnr-193972128 (bnr-193972128): kilden sier pult (kilde: Fredrikstad kommunes skråfoto (Blom/Terratec Urbex) 2024, ser mot S (hus24-verktoy/skraa, ), modellen tegner sal
- bnr-193971911 (bnr-193971911): kilden sier pult (kilde: SEFRAK 0106-1105-058 (pulttak); skråfoto 2024 viser én mørk, nesten flat takflate; DOM fla), modellen tegner sal
- bnr-193972004 (bnr-193972004): kilden sier pult (kilde: Urbex skråfoto 2024 mot Ø og S (lokalt, ikke committet)), modellen tegner sal
- bnr-193971989 (bnr-193971989): kilden sier pult (kilde: SEFRAK 0106-1105-169, DOM − DTM 1 m (stigning mot N)), modellen tegner sal
- bnr-193971377 (bnr-193971377): kilden sier pult (kilde: skråfoto 2024 mot S: én grå takflate som faller mot NØ over den hvite NØ-veggen; DOM (B_do), modellen tegner sal
- bnr-193971350 (bnr-193971350): kilden sier pult (kilde: SEFRAK 0106-1105-258 (pulttak); skråfoto 02.05.2024 mot S viser én mørk takflate som falle), modellen tegner sal
- bnr-193971342 (bnr-193971342): kilden sier pult (kilde: SEFRAK 0106-1105-204 (pulttak); skråfoto 02.05.2024 viser én takflate uten møne og gavl, b), modellen tegner sal
- bnr-193971385 (bnr-193971385): kilden sier pult (kilde: SEFRAK 0106-1105-157 (pulttak); skråfoto 02.05.2024 mot W og mot N viser én stor takflate ), modellen tegner sal
- bnr-193971229 (bnr-193971229): kilden sier pult (kilde: SEFRAK 0106-1105-024 (pulttak); skråfoto 02.05.2024 viser én slak, grå takflate uten møne ), modellen tegner sal
- bnr-193971202 (bnr-193971202): kilden sier pult (kilde: skråfoto 2024 mot V og N: én stor brungrå takflate med tre takvinduer som faller mot SØ (u), modellen tegner flatt
- bnr-193971253 (bnr-193971253): kilden sier pult (kilde: skråfoto 02.05.2024 mot N og mot S: én takflate som faller fra den høye okergule SV-veggen), modellen tegner sal
- bnr-193868010 (bnr-193868010): kilden sier pult (kilde: omrisset er den bakre halvdelen av et saltak: mønet (7,5–7,8 i DOM − DTM) går langs NØ-kan), modellen tegner sal
- bnr-193971296 (bnr-193971296): kilden sier pult (kilde: SEFRAK 0106-1105-215 (pulttak); skråfoto 02.05.2024 mot S viser én teglflate med takvindu ), modellen tegner sal
- bnr-193972772 (bnr-193972772): kilden sier pult (kilde: SEFRAK 0106-1105-067 (pulttak, 2 etasjer, 5,0 × 3,6 m); DOM−DTM stiger mot sør inn mot gat), modellen tegner vinkel:sal+sal
- bnr-193972578 (bnr-193972578): kilden sier pult (kilde: SEFRAK 0106-1105-086 (pulttak, 1 etasje, 3,0 × 2,4 m); DOM stiger mot sør (2,0–2,4 → 3,1),), modellen tegner sal
- bnr-193972543 (bnr-193972543): kilden sier pult (kilde: DOM − DTM stiger jevnt fra 6,0 ved V-kanten til 7,4–7,8 ved Ø-kanten mot det høye grå take), modellen tegner sal
- bnr-193972535 (bnr-193972535): kilden sier pult (kilde: SEFRAK 0106-1105-160 (pulttak); DOM−DTM stiger jevnt fra vest (2,7) mot øst (3,9) i alle r), modellen tegner sal
- bnr-193972616 (bnr-193972616): kilden sier pult (kilde: SEFRAK 0106-1105-147 (pulttak, 6,0 × 3,0 m, 1 etasje, 1975–99); DOM − DTM faller jevnt fra), modellen tegner sal
- bnr-193972349 (bnr-193972349): kilden sier pult (kilde: DOM−DTM faller fra nordvest (6,8) mot sørøst (4,1) i alle rader i nordre del, og utenfor n), modellen tegner sal
- bnr-193972454 (bnr-193972454): kilden sier pult (kilde: skråfoto 2024 (kamera mot N og mot V): ett takfall fra NV (høy) ned mot gården i SØ; DOM s), modellen tegner sal
- bnr-193972497 (bnr-193972497): kilden sier pult (kilde: SEFRAK 0106-1105-144 UTHUS, TORVGT. 67 (pulttak); DOM kan ikke måles (12 m²); skråfoto 02.), modellen tegner sal
- bnr-193868665 (bnr-193868665): kilden sier pult (kilde: Street View v0b okt. 2022 og s1 mai 2024: gavlen mot gata har én takkant som stiger fra po), modellen tegner sal
- bnr-193868681 (bnr-193868681): kilden sier pult (kilde: Street View v1/v2 mai 2024 (takkanten stiger mot nabogavlen i V) og skråfoto 2024 (én takf), modellen tegner flatt
- bnr-193868584 (bnr-193868584): kilden sier pult (kilde: SEFRAK 0106-1105-012 (pulttak); Street View juli 2017 (s1a) viser én takflate som faller m), modellen tegner sal
- bnr-193868657 (bnr-193868657): kilden sier pult (kilde: SEFRAK 0106-1105-232 (pulttak); DOM − DTM faller jevnt fra SV-veggen (ca. 4,4) mot NØ-vegg), modellen tegner sal
- bnr-193868614 (bnr-193868614): kilden sier pult (kilde: SEFRAK 0106-1105-163 (pulttak); skråfoto 02.05.2024: mot S ses hele takflaten fallende mot), modellen tegner sal
- bnr-193868401 (bnr-193868401): kilden sier valm (kilde: skråfoto 2024 (Urbex W og N, 02.05.24) og Street View v5b apr. 2010 / v2 mai 2024: helvalm), kartet tegner gavler (opptil 3.77 m)
- bnr-193867987 (bnr-193867987): kilden sier halvvalm (kilde: skråfoto Urbex 02.05.2024 (kamera mot Ø) og Street View v7 mai 2024), modellen tegner sal
- bnr-193867553 (bnr-193867553): kilden sier pult (kilde: SEFRAK 0106-1105-040 (pulttak); skråfoto 2024 viser én nesten flat takflate med hvit kant ), modellen tegner sal
- bnr-6246753 (bnr-6246753): kilden sier pult (kilde: skråfoto 02.05.2024 mot S og Ø: én takflate i rød tegl som faller fra muren til bnr-193867), modellen tegner vinkel:sal+sal
- bnr-300506942 (bnr-300506942): kilden sier valm (kilde: skråfoto 02.05.2024 (N, Ø, S) og 10.05.2024 (V): vinkelhus med valmet teglsteinstak over h), kartet tegner gavler (opptil 3.2 m)
- bnr-193820557 (bnr-193820557): kilden sier pult (kilde: Street View v5 mai 2024 og skråfoto 02.05.2024; DOM-profilet faller mot vest), modellen tegner sal
- bnr-193972047 (bnr-193972047): kilden sier pult (kilde: skråfoto 02.05.2024 (Urbex, kamera mot V): takflaten stiger jevnt fra SØ-veggen til beslag), modellen tegner vinkel:sal+sal
- bnr-193868649 (bnr-193868649): kilden sier pult (kilde: SEFRAK 0106-1105-213 (pulttak, 4,0 × 3,8 m, 1 etasje); DOM faller jevnt fra V-veggen mot Ø), modellen tegner sal
- pb-23 (pb-23): kilden sier flatt (kilde: Fredrikstad kommunes skråfoto (Blom/Terratec Urbex) 2024, retning N/Ø/S/V (hus24-verktoy/s), modellen tegner sal
- bnr-193870287 (bnr-193870287): kilden sier pyramide (kilde: SEFRAK 0106-1105-272 (pyramidetak), bekreftet i skråfoto 2024 (Urbex N/Ø/S/V: fire like ta), kartet tegner gavler (opptil 1.55 m)
- pb-24 (pb-24): kilden sier pult (kilde: skråfoto 2024 retning W og N: én plan takflate med hvit kant, ingen møne; modellen har sal), modellen tegner sal
- pb-25 (pb-25): kilden sier pult (kilde: Street View v2q1 og skråfoto 2024 (Blom, retning Ø og S)), modellen tegner sal
- pb-27 (pb-27): kilden sier pult (kilde: Street View v0q1 og skråfoto 2024 (Blom, retning Ø og S)), modellen tegner sal
- pb-28 (pb-28): kilden sier flatt (kilde: Fredrikstad kommunes skråfoto (Blom/Terratec Urbex) 02.05.2024, retning N/S/W (hus21-verkt), modellen tegner sal
- bnr-300002508 (bnr-300002508): kilden sier pult (kilde: Fredrikstad kommunes skråfoto (Blom/Terratec Urbex) 2024, retning N og Ø (hus26-verktoy/sk), modellen tegner sal
- pb-34 (pb-34): kilden sier pult (kilde: skråfoto 2024 (Urbex N og V, 02.05.24): ett takfall fra nabobygget i N ned mot gården i S;), modellen tegner sal
- pb-35 (pb-35): kilden sier flatt (kilde: Fredrikstad kommunes skråfoto (Blom/Terratec Urbex) 02.05.2024, S og W (hus21-verktoy/skra), modellen tegner sal
- pb-37 (pb-37): kilden sier pult (kilde: Street View v1q1 og skråfoto 2024 (Blom, retning Ø og S)), modellen tegner sal
- pb-39 (pb-39): kilden sier flatt (kilde: skråfoto 02.05.2024 N og S: vannrett åpent lekteverk over stolper), modellen tegner sal
- pb-41 (pb-41): kilden sier flatt (kilde: skråfoto 2024 (Blom, N/Ø/S/V) og Street View v3), modellen tegner sal
- pb-43 (pb-43): kilden sier pult (kilde: Fredrikstad kommunes skråfoto (Blom/Terratec Urbex) 2024, retning N og V (hus24-verktoy/sk), modellen tegner sal
- pb-45 (pb-45): kilden sier flatt (kilde: Fredrikstad kommunes skråfoto (Blom/Terratec Urbex) 2024, retning N og V (hus26-verktoy/sk), modellen tegner pult
- pb-47 (pb-47): kilden sier flatt (kilde: Fredrikstad kommunes skråfoto (Blom/Terratec Urbex) 2024, retning N/Ø/S/V (hus24-verktoy/s), modellen tegner sal
- pb-50 (pb-50): kilden sier valm (kilde: skråfoto 02.05.2024 N/S/V: firesidig glasspyramide (valm over kvadratisk grunnflate) med h), kartet tegner gavler (opptil 1.65 m)
- pb-52 (pb-52): kilden sier pult (kilde: Street View v0q2 nov. 2020 og v0c apr. 2010; skråfoto 02.05.2024 retning Ø), modellen tegner sal
- pb-53 (pb-53): kilden sier pult (kilde: Fredrikstad kommunes skråfoto (Blom/Terratec Urbex) 2024, retning N og V (hus24-verktoy/sk), modellen tegner sal
- pb-54 (pb-54): kilden sier flatt (kilde: Fredrikstad kommunes skråfoto (Blom/Terratec Urbex) 2024, retning N og Ø (hus26-verktoy/sk), modellen tegner sal
- pb-61 (pb-61): kilden sier pult (kilde: skråfoto 2024 (Urbex S og W, 02.05/10.05.24) og Street View v2 juli 2017: stripa ligger un), modellen tegner sal
- pb-62 (pb-62): kilden sier pult (kilde: skråfoto 2024 (Urbex W, 10.05.24) og Street View v2 mai 2024: stripa ligger under hovedhus), modellen tegner sal
- pb-65 (pb-65): kilden sier pult (kilde: skråfoto Urbex N, E og W 02.05.2024: én grå takflate som faller mot gata, høy side mot går), modellen tegner sal

## Lest i husark som ikke er godkjent ennå (231 hus, tegnes ikke)

- foto: 244 felt
- dokument: 172 felt
- tegning: 55 felt
- maalt: 9 felt
- husark: 4 felt
- ukjent: 2 felt
- usett: 2 felt
