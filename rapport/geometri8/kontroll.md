# GEOMETRI 8 (PAG-1982): stoppunktene fra GEOMETRI 7, digitaltmuseum-foto og DØRER 9 (nr. 24–30)

Grunnlaget er vinduer-2411 = rask-samlet 17610b64. Løpene var F1–F6, og rapportene deres er `F1.md`–`F6.md`. Verktøyene ligger i `~/sot-maskin/geometri8-verktoy/` (BRIEF.md, F1–F6). Arkene ligger lokalt i `ark/`. Søkeordene til Fable står i `digitaltmuseum-sok.md`.

Den første kjøringen døde 07:46 fordi disken var full. F6 var da ferdig. F1–F5 ble startet på nytt fra kopiene `<id>-foer.json`, og ingenting var halvgjort.

## Hvorfor 0 (GEOMETRI 7: 0 av 15, GEOMETRI 8: 0 av 21)
Dette er andre runde på rad uten godkjente hus. Under står hva som stoppet husene, gruppert etter årsak. Én årsak er nok til å stoppe et hus, og de fleste husene har mer enn én.

1. **Kodehull: én veggfarge og ett bånd per hovedkropp.** Fem hus stopper på dette:
   - Salamandergården: N-sida er hvitpusset.
   - Voldgt. 11: gata har rødt panel og gården grå puss.
   - Kasernegt. 50: Bethania tegnes rosa.
   - Raadhusgt. 18: båndet går ikke over det åpne hjørnet.
   - Kasernegt. 51: båndet er brunt på bakveggen, mens fotoet viser det lyst og lavere.

   Arket kan ikke uttrykke det som ses, så foto | modell kan aldri stemme. Ingen rettelse i dataene hjelper. Det som trengs, er `fasader[].vegg` og `fasader[].baand`, eller tilsvarende per del, i datalag og src/07.
2. **Kameraet: modellbildet rammer ikke fotoet.** Seks hus stopper på dette: Smedjegt. 86 v3h, Kasernegt. 51 g4a, Toldbodgt. 36 A f3a, Cicignongt. 7 sb, Raadhusgt. 18 v7h (40 px til siden) og Majorens. Googles posisjon gir feil utsnitt. På Cicignongt. 7 ga kamfit rms 8,4 px, men kontroll.py tegnet likevel feil. Det tyder på at kamfit og kontroll.py bruker ulik konvensjon for fov/pitch eller posisjon. Så lenge dette ikke er rettet, kan den sette fasaden ikke kontrolleres i foto | modell, selv når dataene trolig stemmer.
3. **Det finnes ikke foto av en fasade: 0 frie siktlinjer etter alle dører.** Det gjelder alle sju DØRER-husene (nr. 24–30) og fem av de 15. Bakgårdsuthus uten en eneste målt fasade kan ikke godkjennes etter regelen. Digitaltmuseum ga ingen bakgårdsvegger. De 17 lokale bildene viser gatesidene.
4. **Modellen tegner noe annet enn fotoet viser.**
   - Voldgt. 11: hjørnet blir en høy vegg der fotoet viser valm, og de seks kobberarkene tegnes ikke.
   - Bings gate 22: en lav kropp står der fotoet viser en plankevegg, og takenden er valm.
   - Prestegården: NV-valmen går ned til takfoten.
   - Bakeriet: 7 vinduer mot fotoets dør og 6 vinduer, og fotoet kan ikke måles.

   Dette er enkeltfeil som kan rettes med mål. De fleste mangler et målbart bilde.

**Det må gjøres før neste hus.** Hvis målet om minst 5 godkjente skal nås, trengs en kodesak for 1 og 2 før en ny husrunde:
- veggfarge og bånd per fasade,
- kamfit-kameraet inn i kontroll.py med kontroll mot Cicignongt. 7 sb.

DØRER-husene uten noen målt fasade (nr. 24–30, og nr. 31+ med samme mønster) kan ikke gi godkjente hus etter dagens regel. De bør ikke telles mot godkjent-målet.

## B. fasade_plan-flagget (bnr-13416060 `hjorne_so`): ekte, rettet
- **Feilen:** `venstre` og `hoyre` var tatt i skuddets a->b-rekkefølge. Normalen pekte inn i huset, og de to vinduene sto 5 cm inne i veggen, så hjørneveggen var blank i modellen.
- **Rettelsen:** etter byttet går fasaden fra sørveggens høyre ende (-408,62/417,92) til østveggens venstre ende (-406,17/419,81). `fasade_plan.py` gir ±0,00 på alle fire fasader og ingen SNUDD.
- **Arket:** `ark/bnr-13416060-foer-etter-hjorne_so.jpg` viser FOTO (IW_oj sep. 2023: karnapp i 1. etg, vindu i 2. etg) | FØR (blank) | ETTER (vindu i begge etasjer). Endringen stemmer med fotoet.
- **Status:** huset er fortsatt godkjent. Karnappen er tegnet som et flatt vindu, som før.
- **Hvorfor det ikke ble sett:** verktøyet hadde rett. Arket ble godkjent i PAG-1894/1897 uten at noen så den blanke hjørneveggen.

## A og C. Per hus (godkjent: 0 av 21)
| hus | endret | digitaltmuseum (åpnet) | godkjent / grunn |
|---|---|---|---|
| bnr-193867987 Raadhusgt. 18 | Pipa er flyttet til mønet ved valmtoppen (u 4,6 / inn 5,95; v7h, skråfoto E/S, apex18.py). De to gavlvinduene er målt med homografi: u 1,58 z 5,34 og u 8,62 z 5,48. NØ-veggen er avgjort med DOM-DTM-profilen (5 snitt, median +0,75 − kalibrering 0,61 = +0,14 m, takskjegget; «1,30 m» var nabotaket bnr-193971318) | 021017997998: viser bare hjørnet med døra | Nei. Båndet går ikke over det åpne hjørnet (kodehull 1). Venstre gavlvindu ses ikke i modellbildet (2). N 12° er usett: 0 frie av 108 |
| bnr-193867847 Kasernegt. 51 | Tak 120/88/72 (godkjente naboer i samme skråfoto N). Bakveggen 194/198/194 (fargeverktøyet, 2 runder: 194/198/189 mot foto 195/198/187). `hus.baand` z 4,2, h 0,6, farge 160/144/132 (g4a) | 021017982525: samme profilerte bånd langs rekka | Nei. Båndet kan ikke settes per fasade (1). g4a uten kamfit (2) |
| bnr-193867804 Kasernegt. 50 | bare kilder og grunn | 021017982548: Bethania er et eget bygg med eget tak (styrker, men overprøver ikke Vegars dom 10.11); 021017982525: kan ikke skilles ut | Nei. Omrisset tar med Bethania, og huset har én veggfarge. SV er usett: 0 frie av 71 |
| bnr-193867359 Smedjegt. 86 | Trapp u 10,5, z 0,66, b 2,55 (v3h, det skarpeste bildet; skråfoto W ga ca. 3 m, begge står i `b_kilde`), dybde 1,3 og tre trinn (dm 021017982677) | 021017982677: SØ-langsida og trappa; 021017998009: NØ-gavlen | Nei. NV er usett (k3: 2 frie som viser naboene; k5 prøvd første gang: 0 av 47). v3h uten kamfit (2). pb-71 tegnes blågrå mot rød i fotoet |
| bnr-193867952 Voldgt. 11 | Ny fasade `hjørnevegg` (dør + vindu, u0 mai 2024). Ny `gaardsvegg_nv` (21,3 m, 6 kolonner × 3 rader fra skråfoto E, u ± 0,5, z fra takfoten ± 0,5) | 011015154436: samme hjørne, dør med trapp, vindu over, valm; 021018128886 (1905): ingen gårdsvegg | Nei. Hjørnet blir en høy vegg mot valm i fotoet. Kobberarkene tegnes ikke. NV-fargen kan ikke uttrykkes (1). Tre gårdsvegger er usett |
| bnr-193868037 Marketenteriet | bare tekst. Taket er prøvd mot Smedjegt. 89 i samme panorama v0h, men råverdiene er ulike, så 195/165/143 står | 021017998009: NV-langsida og SV-gavlen; NØ vender bort | Nei. NØ er usett. Veggen er laksrosa mot rødbrun tegl i v0h |
| bnr-13415897 Cicignongt. 7 | Vegg 158/124/108 → 160/132/117 (n2 mai 2024; tegnes 150/107/72 som fotoet). I arket: spissbuefeltene kan ikke uttrykkes i modellen (ikke feil) | 021018470581: inngangen i S, spissbuede glassfelt (bekreftet); veggen vest for verandaen har ett høyt tofløyet vindu, ikke målt | Nei. Kamfit i sb ga rms 8,4 px, men modellbildet stemmer ikke (2) |
| bnr-193820557 garasjen Cicignongt. 8 | S: alle 20 «frie» går gjennom voll og hekk, så 0 er frie. S/N/Ø er tegnet nøkternt som blanke pussvegger | ingen av de 17 | Nei. Bare V-fronten er sett |
| bnr-193870295 Bakeriet | bare tekst. Mur og stakitt er IKKE tatt inn i data | 021018005266 (tittel «Tøihuset», men viser Bakeriet Ø fra SØ): tilbygg med rundbuet dør, 1+2 vinduer, dør, 2 vinduer, 3 piper, 2 takvinduer; kan ikke måles. 021017274231: S-gavl med halvvalm (bekrefter takformen). 021018005295 og 011015126730: V-langsida | Nei. Ø-veggen er ikke målt (gammelt foto uten kjente punkter) |
| bnr-193972047 Uthus II | bare tekst | 0 treff | Nei. SØ er usett: 0 av 92. Ingen fasade er lest |
| bnr-13416419 Bings gate 22 | `geometri_kutt` (bakfløya er en pultdel), saltak langs gata (skråfoto E, DOM, SEFRAK) | 0 treff | Nei. Lav kropp der plankeveggen står (g7a), og takenden er valm. V k0 er usett: 0 av 70 |
| bnr-193868142 Prestegården | Gårdsarken i `hus.takarker` (skråfoto S). Tre takvinduer mot gata i stedet for to arker (u_fra_px). Tak 215/168/138 | 021017975628: gatetaket uten ark | Nei. NV-valmen går ned til takfoten i f5pb. Taket blir for lyst (ny fargerunde). Gårdssida er delvis usett |
| bnr-193868150 Salamandergården | Én takark (u 6,3 ± 0,6, f5sa/f5sb), `takarker: lest`. Den andre var Prestegårdens | 021017975628: én ark, to piper (bekreftet); 021017975608: SØ-gavlen blank tegl; 021017975611: Færgeportgt. 80 | Nei. Gatefasaden stemmer (227/191/175 i foto og modell), men N-sida er hvit mot teglfarge (1). SØ er sett, ikke målt |
| bnr-193868460 Kjørbogårdens sidebygning | bare tekst | 021018209898: tatt fra vollen; ingen vegg kan knyttes til SØ | Nei. Taket er mørk grå i fotoet mot lys gråbrun i modellen. Den hvite muren med dør mangler. SØ er usett: 0 av 36 |
| bnr-193868711 Toldbodgt. 36 A | `hus.takform`: valm mot gata, gavl mot S (skråfoto N, åpnet på nytt: teglgavl med 3 små vinduer, kilrenne). Arket går nå gjennom byggingen | 021017969689: lyst hus foran, teglhus bak (bekrefter delingen; fugen kan ikke måles) | Nei. Delingen ses i f3b i riktig rekkefølge, men fugen er ikke kontrollert (f3a ovenfra, 2). S er sett, ikke målt |
| bnr-193868444 Kirkegata 33 (nr. 24) | dører i `vegger_ikke_sett`. Bakveggen fra skråfoto E i `ikke_uttrykt` | 021017997998: ikke dette huset | Nei. NV: 0 av 75 (sett i skråfoto, ikke målt). Sju takarker mot gata mangler |
| bnr-193868622 Majorens (nr. 25) | dører. Gårdsfasaden V k9 sett i skråfoto E (i `ikke_uttrykt`) | – | Nei. SV k10: 0 av 84. Regel 48 (vindu mot naboens dør) er ikke avgjort, og takformen er ukjent |
| bnr-193971334 uthus I, Rådhusgt. 18 (nr. 26) | dører | – | Nei. SØ k6: 0 av 128. Skråfotoet viser mansard mot saltak i modellen, og omrisset er 12,4 m mot 10,5 m i bildet |
| bnr-193971342 uthus bak Raadhusgt. 20 (nr. 27) | dører | – | Nei. SV k1: 0 av 152. Ingen fasade er målt |
| bnr-193971911 garasjen Torvgt. 58 (nr. 28) | dører. Det røde feltet står utenfor omrisset og er tatt ut av `ikke_uttrykt` | ingen | Nei. Ø: 0 av 77, og ingen fasade er sett |
| bnr-193972195 uthus Voldportgt. 72 (nr. 29) | dører. N er sett i skygge i skråfoto S (tre lyse felt, ikke målt) | 021017997998: gatehuset | Nei. Ingen fasade er målt, og takformen er ikke ført |
| bnr-193972276 uthus I Færgeportgt. 77 (nr. 30) | dører | ingen | Nei. Ingen fasade er målt (NØ-gavlen med pipe er delvis sett) |

## Dører
Dørene per usett fasade står i `felt_kilder.vegger_ikke_sett` med prefiks «GEOMETRI 8 (PAG-1982):» og i F1–F6. Prøvd for alle:
- dorer8 (alle år 2010–2024, `fri_n` med voll, gjerder, murer og eget omriss)
- gårdsrom
- skråfoto 2024 i fire retninger, åpnet på nytt
- ortofoto, DOM−DTM, kvartaltegning, SEFRAK og Askeladden
- de 17 lokale digitaltmuseum-bildene

## Kodefeil og hull funnet (ikke rettet)
- Veggfarge og bånd kan ikke settes per fasade (se «Hvorfor 0» punkt 1).
- kamfit-kameraet stemmer ikke i kontroll.py (Cicignongt. 7 sb).
- `ark`-elementene (kobberarkene) på Voldgt. 11 SØ tegnes ikke.
- kontroll.py og arkC.sh: en del uten lesebilde forsvinner uten melding (v2b, v8b, v3k).
- `hent.sh` tåler ikke relativ sti. `omriss_dom.py --bilder` gir KeyError (flagget heter `--bilde`).
- `forbered_bygg` uten `GODKJ` godkjenner alle ark med fasader i kopien.
- `omriss_dom` foreslår deler uten å sjekke ortofoto (Færgeportgt. 77). dorer8 har ikke trapp og takterrasse som hinder (Voldportgt. 72).
- `ra-lokaliteter.json` ser ut til å ignorere bbox, så «Askeladden 0 treff» fra den fila betyr ingenting.
- `fe_ark.py` har en utdatert tittel (PAG-1976).
