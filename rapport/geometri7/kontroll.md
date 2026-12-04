# GEOMETRI 7 (PAG-1981): seks kodehull + 13 rest + DØRER 8 (nr 22–23)

Grunnlaget er vinduer-2411 = rask-samlet 86e61890. Del A ligger i 2062cf60, del B/C i commiten etter. Byggetreet er `~/sot-maskin/geometri7-bygg` (gamle geometri6-bygg, flyttet). Verktøyene står i `~/sot-maskin/geometri7-verktoy/` (BRIEF.md, F1–F5, R1, R2).

Det gikk fem løp i første runde (F1–F5) og to i andre (R1 på F1-husene, R2 på F5-husene). Rapportene er `F1.md`–`F5.md` (R1 står i F1.md, R2 i F5.md). Lenkene til digitaltmuseum står i `digitaltmuseum.md`.

## A. Kodehull
| nr | hull | status | hvordan | prøvd på |
|---|---|---|---|---|
| 1 | glass bare i øvre etasje | **lukket** | `deler[].glass.tett = [z]` (z må stå i `etasjer`): etasjen tegnes som tett treverk i `bryst_farge` fra svillen til neste etasje. Endringen er i datalag og src/07 bygGlass | Cicignongt. 7: `tett [0.0]`, 1. etg i treverk (ark `foer-etter-sb`). De spissbuede glassfeltene i 1. etg kan ikke uttrykkes |
| 2 | skrå veggtopp | **lukket** | `vegg_topp = [{a, b, za, zb, kilde}]` på en del (via `geometri_kutt[]`, omriss_dom fører det over) eller på `hus`. Veggen tegnes fra takfoten opp til linja (gavl2) | Cicignongt. 7, østfløyas S-vegg: 6,7 → 4,8, målt i sb (86 px, 44,7 px/m) |
| 3 | mansard med halvvalm | **lukket** | `hus.takform.mansard: true` + `hus.knekk {d, z}` med halvvalm, valm eller sal. `gavl_til` (en høyde) regnes om langs knekkprofilen | Raadhusgt. 18: knekk {d 2,05, z 7,1} etter homografi i v7h (10 punkter, rest ≤ 0,18 m), `gavl_til` 8,3 → 7,1. Ark 4-v7h med kamfit: mansard og valmtrekant står som i fotoet |
| 4 | form: felt som ikke vises | **lukket** | Årsaken: fasaden `gavl_nv` hadde `hoyre` 0,31 m inne i huset, og feltet står bare 3,5 cm ut fra fasadens linje. `verktoy/fasade_plan.py` viser avviket per fasade. `legg_paa_husark` stopper nå et godkjent ark med skjult felt | Kasernegt. 51: hoyre er rettet til omrisset, og loftsvinduene er regnet om mot gavlspissen (u 4,40/6,29). Ark `foer-etter-g4a`: gavlen er beige før og hvit etter, som fotoet. I hele byen var dette eneste felt-tilfellet, og ingen godkjente hus har det |
| 5 | kantindeks i dorer | **lukket** | `dorer8.py <id>:k<N>:<L>` og `--kanter <id>`. Huset regnes nå som hovedkropp ∪ deler | Cicignongt. 7 NØ k1 51°: dorer7 ga 0 frie, dorer8 gir 30 av 49. Hjørnet er målt for første gang (`hjorne_no`) |
| 6 | mur og stakitt som hinder/objekt | **verktøyet lukket, data ikke tatt inn** | dorer8 regner gjerder, murer og teglmurer fra data som hindre med høyde (DTM + h mot siktlinja) | Bakeriet: muren (2,1 m) og stakittet (1,4 m) er målt (F3), men står bare i `gjerder-bakeriet-utkast.json`. Regel 33 sa at begge krysser gateareal eller hus (krysninger 1 → 3, presisjon 95,2 → 64,3 %). Med dem ga dorer8 18 → 18 frie: begge står under siktlinja. Det som stenger, er frukthagen, og vegetasjon er ikke hinder |

## B/C. Per hus (godkjent: 0 av 15)
| hus | endret i arket | godkjent | grunn |
|---|---|---|---|
| bnr-193867987 Raadhusgt. 18 | `hus.knekk`, `takform.mansard`, `gavl_til` 7,1, hvitt `hus.baand` z 3,95–4,30; kamfit på v7h (Googles posisjon lå 2,0 m og 4,6° feil) | nei | Pipa står ved vestgavlen i fotoet, men lenger øst i modellen. Det lille venstre gavlvinduet er ikke kontrollert. NØ-veggen står 1,30 m innenfor DOM-kanten (ikke avgjort). N 12° er usett: 108 panoramaer, 0 frie |
| bnr-193867847 Kasernegt. 51 | `gavl_nv` er rettet (kodehull 4). Ny fasade `bakvegg` 200° med fem åpninger, målt i skråfoto 2024 mot N (affin, u ± 0,3) | nei | Ingen vegg er lenger usett. Taket tegnes mørk grå (95/98/95) mot skråfotoets 146/131/117 (ikke avgjort). Bakveggen tegnes beige mot lysegrå i fotoet. Båndet under 2. etg mangler |
| bnr-193868037 Marketenteriet | bare tekst (dører) | nei | NØ 47° er usett etter alle dører (0 panoramaer, skråfoto i fire retninger: slagskygge og krone). Takfargen kan ikke avgjøres med nabometoden: ingen godkjent nabo med tegltak står i samme skråfoto |
| bnr-193867952 Voldgt. 11 | bare tekst | nei | NV 298° hører til huset (DOM−DTM: tak 8,9–9,7 innenfor, åpen gård utenfor), men er ikke målt (utsnittets forskyvning er ukjent). Hjørnet er ikke vurdert mot de nye feltene |
| bnr-13415897 Cicignongt. 7 | `glass.tett`, `vegg_topp`, ny fasade `sor_ost` (2 vinduer), ny fasade `hjorne_no` (vindu, tredelt gavlvindu, gavl med spiss 10,07) | nei | De spissbuede feltene i 1. etg kan ikke uttrykkes. Veggfargen tegnes mørkere og mer oransje enn i fotoet (ark 2-n2). Kameraet i sb er ikke tilpasset. Veggen vest for verandaen står bak en busk |
| bnr-193867359 Smedjegt. 86 | bare tekst | nei | NV er usett: de 2 frie linjene viser bnr-193867332 og pb-42 når omrissene projiseres inn. Trappa er 3 m bred i skråfotoet mot 1,45 m i v3h; dybden kan ikke måles, så den er ikke ført |
| bnr-193820557 garasjen Cicignongt. 8 | bare tekst | nei | S: 20 «frie», men sju panoramaer 2009–2024 viser gressvoll, hekk og trær foran (mangler i data og DTM). N og Ø: 0 frie |
| bnr-193868460 Kjørbogårdens sidebygning | `hus.takform` valm mot NØ, gavl mot SV, møne 8,4 (tak_til_ark; skråfoto mot S og N bekrefter) | nei | SØ-langsida er usett: 0 frie av 36. Mot W ses den mellom nakne greiner, men er ikke målt |
| bnr-193868711 Toldbodgt. 36 A | Fugen er målt på nytt (u 11,96, ikke 10,6), alle 15 elementer har ny u, og omrisset er delt (`geometri_kutt`): panelhuset er en del på 110,4 m² med saltak | nei | S er usett: 0 frie av 39. Delingen er ikke kontrollert i foto \| modell: skuddet med pitch 95 ga et modellbilde ovenfra |
| bnr-193870295 Bakeriet | `hus.takform` halvvalm i S, gavl i N, `gavl_til` 5,39 (DOM avgjør bare gavl mot ikke-gavl) | nei | Ø-veggen er ikke lest. f42a (59 m) er beste dør. Takvinduene og gavlene er ikke målt, og endene er ikke kontrollert i skråfoto |
| bnr-193972047 Uthus II bak Tøihusgata 43/44 | Omrisset er delt etter DOM−DTM: hovedkropp 87,7 m², hale 18,8 m², flik 8,9 m², alle med pulttak; 3,4 m² er tatt bort | nei | Ingen fasade er lest. Kilen ved NØ står 0,78 m utenfor (omrisset kan ikke vokse) |
| bnr-13416419 Bings gate 22 | pipe u 4,8 / inn 4,5 (150/131/117, skråfoto mot N); frontispisens dybde 3,8 → 4,5 | nei | Takformen per kropp kan ikke måles (DOM gir ni kropper med naboene). V k0 er usett |
| bnr-193867804 Kasernegt. 50 | gatefasadens høyre hjørne er flyttet til omrisset (fasade_plan 0,00/0,00), `lest_u` 0–11,29 | nei | Omrisset tar med Bethania etter Vegars dom 10.11 og er ikke overprøvd. SV 212° er usett: 0 frie av 71 |
| bnr-193868142 Prestegården | NV-kortveggen er målt på nytt (to bilder mai 2024, sprik ≤ 0,37 m): døra u 1,51 og grønn, vindu u 1,15, akser, kjellerluke. Gårdsveggene `gaardsvegg_k1` og `gaardsvegg_k0` er målt i skråfoto mot S (± 0,4) | nei | Gårdstaket har en stor hvit takark som modellen mangler. Taket er mørkt gråbrunt mot arkets 170/108/92. Skråmodellen står ikke i samme utsnitt |
| bnr-193868150 Salamandergården | SV-gatefasaden er lest for første gang (fem akser). Vegg, tak, karm, takfot 5,6, møne 9,9 og saltak er målt. Én fargerunde: vegg 220/193/184 (tegnes 227/191/175, fotoet 226–234/183–200/165–183) | nei | SØ-gavlen er sett i aug. 2010 (rød tegl, to vinduer), men ikke målt. N-sida er sett i skråfoto, men ikke målt. Modellen har to takarker, fotoet én |

## Dører per usett fasade
Dørene står i `felt_kilder.vegger_ikke_sett` med prefiks «GEOMETRI 7 (PAG-1981):» (R2: «GEOMETRI 7 R2») og i F1–F5. Prøvd for alle: dorer8 (alle panoramaår og standpunkter, `fri_n` med voll, gjerder og husets eget omriss), skråfoto 2024 i fire retninger, ortofoto og DOM−DTM. Gårdsrom er prøvd der panoramaer finnes. Kvartaltegning, SEFRAK og Askeladden er prøvd av F1, F4 og F5. F2 og F3 viser til GEOMETRI 5/6 for SEFRAK, kvartaltegning og Askeladden; F3 åpnet ikke skråfoto på nytt for Toldbodgt. 36 A. Digitaltmuseum er ikke åpnet: 22 lenker står i `digitaltmuseum.md`.

## Funn
- **Kalkylens «usett» var feil for to hus.** Prestegården NV (52 frie av 52) og Salamandergården SV (51 av 98) ses tydelig i mai 2024. Kasernegt. 51-bakveggen ses i skråfoto mot N, som GEOMETRI 5/6 skrev at den ikke gjorde.
- **`fasade_plan.py` flagger nå også en snudd fasade** (normalen inn i huset). I hele byen er det ett godkjent tilfelle, bnr-13416060 `hjorne_so`. Det kan være falskt (hjørnevegg); det er ikke undersøkt og ikke endret.
- **Hindre som mangler i data:** hekken og gressvollen S for garasjen i Cicignongt. 8, plankegjerdet ved Smedjegata 88, og den gule plankeporten foran Salamandergårdens SØ-gavl.
- **Omrisset kan ikke vokse i husarket.** Det gjelder Uthus II (+0,78 m), Bings gate 22 N (+0,70 m) og Raadhusgt. 18 NØ (+1,30 m, ikke avgjort).
- **Kantnummer flytter seg når et hus deles.** Kjør `dorer8.py --kanter` etter at geometrien er skrevet.
- **Arkene for Marketenteriet, Voldgt. 11, Kjørbogården og Bakeriet** er kopier fra GEOMETRI 5/6 (`*-uendret-g5/g6.jpg`): modellen deres er uendret (diffhus). Arkene fra GEOMETRI 5 for Voldgt. 11 viser ikke kobbertaket fra GEOMETRI 6.
