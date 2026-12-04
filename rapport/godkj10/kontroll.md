# GODKJENN 10 + MÅL USETT 2 (PAG-1898)

Ark ligger i `rapport/godkj10/ark/` og er committet etter bestillingen (jpg: foto | modell og skråfoto | modell).

## Del A: GODKJENN 10
| hus | hva | forslag/godkjent | ark |
|---|---|---|---|
| bnr-193868266 Raadhusgt. 17 | Garasjeporten (u 14,04) har nå fotoets farger: fire røde fyllinger per fløy med lys list og mørk grønn-grå ramme, rigler og midtfals. Det er en ny form, `fyllingsport` (datalag + src/07, fyllingsfarge på 14. plass). Fotoet (h0 mai 2024, porten i skygge) har rammen 31–35/38–40/36–41 og fyllingene 60–72/31–39/30–35 rått; i arket står 52/62/60 og 110/56/50 | godkjent | 1-h0 |
| bnr-6251323 Raadhusgt. 20 | Lest selv mot h0 mai 2024: 2+dør+2+port i 1. etasje og seks vinduer i 2. etasje stemmer, brun dør og brun port. Overlyset over gårdsporten manglet og er lagt til (liggende, z 2,93) | godkjent | 1-h0 |
| bnr-193972144 Uthus III, Voldportgt. 71 | Veggen er nå mørk tegl 96/85/82 (skråfoto S, hvitbalansert mot vindusrammene i samme skygge, disen trukket fra). Modellbildet viser 93/95/90 der fotoet viser 79/80/83 | false: regel 52 blir rød når arket godkjennes (2 utfylling-v39), høydene er regnet fra radavstanden og foten er skjult | 1-skraa |
| bnr-193867456 Lysthuset | Nytt ark fra skråfoto 2024: pyramidetak (møne 4,9 fra DOM), lys oker puss, dør i S-veggen og vindu i N-veggen (± 0,3). Ø- og V-veggen er ikke sett (slagskygge). Takfoten er modellens | godkjent (regel 44) | 1-skraa |
| bnr-13418292 garasjen, Bings gate | `tillegg.vind`: tegningens dør på 2,5 m over takfoten 2,1 er byttet med arkets port fra g0 (3,6 × 2,0). Gavlvinduet står i `ikke_uttrykt` | ikke godkjent (uendret false) | – |
| pb-67~1, bnr-193867855~1 (mur-deler) | Regel 44 behandler nå mur-deler som murer: blanke vegger der er blanke etter kilde (`deler[].type mur`), og en port eller dør i muren kan gå opp til murens topp | – | – |

Regel 44 før (3b0cf90): FEIL på 4 linjer (Lysthuset med 4 blanke vegger, pb-67~1 med 2, bnr-13418292 med 1 vindu over takfoten, bnr-193867855~1 med 1). Etter: OK.
Regel 48: OK før og etter. Regel 52: OK før (84) og etter (87). dom_sjekk: OPPFYLT. Lastetest: OK.
Bildetid dra (PW_GPU, 3 runder): før (live 78858b6) 23,8/23,9/23,9 ms, etter 24,0/23,8/23,9 ms.

## Del B: MÅL USETT 2 (10 nye hus, bare data)
Utvalget er registerarkene der forslag ikke er satt og kalkylen sier at alle gatefasadene er sett i et år (`n_noen` lik antall gatefasader). Det er 12 hus; de 10 første er tatt. Tre løp leste husene, og koordinatoren leste arket til det ene huset med forslag true. Ingen er godkjent. Uleste vegger står i `vegger_ikke_sett` med grader, og `rapport/usett2/usett.csv` lister dørene som er prøvd.

| hus | forslag | grunn (kort) | ark |
|---|---|---|---|
| bnr-193870309 Offisersvakten | **true** | Alle fire veggene er sett. Ø-fasaden er lest i okt. 2019 på 4,9 m: olivengrønn dør med overlys og to høye vinduer. S, V og N er blanke (Street View 2010–2020, skråfoto 2024). Takfot 4,2 fra kamerageometrien, møne 6,3 fra DOM, helvalm. Koordinatoren rettet veggfargen (modellen 197/195/183 → 139/124/117 mot fotoets 142/128/121). Med arket godkjent i kopi: 44, 48 og 52 OK for huset | 1-k2i, 2-k3i |
| bnr-193870325 Hovedvakten | false | Bare midtpartiet av Ø-veggen (u 8–27,8 av 33 m) er lest, ± 0,5. V-veggen ses bare i 2010 og bak biler, og gavlene ses bare fra 12–90 m | 1-k2i |
| bnr-193820557 Cicignongt. 8, garasjen | false | Bare V-fronten er sett (mai 2024, 16 m, bak stakitt). N, S og Ø er ikke sett. Omrisset må rettes (PAG-1768) | 1-k5i |
| bnr-193971199 Sanitærhuset, kaia | false | Alle fire veggene er lest, men bare i apr. 2010. Mai 2024 ser ikke huset. Taket er mørkt forvitret i skråfoto 2024 | 1-k0n, 2-u2, 3-k2n |
| bnr-193867405 Kullboden, Isegran | false | Bare 2010-panoramaer, 26–36 m unna. Det lyse bindingsverket på SV-gavlen kan ikke uttrykkes | 1-k3n, 2-k2n |
| bnr-193867421 Kabelmagasinet, Isegran | false | Gavlene er lest, 55 m unna (± 0,4). Langveggene står i jordvollen, som ikke kan tegnes | 1-k0n, 2-k3n |
| bnr-193867448 Annekset, Isegran | false | NV-veggen er ikke sett. Vindushøydene er 2,3–2,7 m i skråfotoet mot 1,8 i Street View | 1-skraa, 2-k1n |
| bnr-193867472 rødt plankeuthus, Isegran | false | Bare NV-veggen er sett (2010); resten står bak trær. Det er ikke avgjort om taket er skiftet | 1-k0n |
| bnr-193867480 Widdingstua, Isegran | false | NV-veggen er lest 50° på skrå bak greiner (2010, ± 0,5). Tre vegger er ikke sett | 1-k1n, 2-skraa |
| pb-17 rød bod, Isegran | false (usett) | Bygd etter 2010, og panoramaene fra 2019 er svarte. Skråfotoet gir bare tak og farge | 1-skraa |

Isegran og kaia ligger under kartets nullplan. Kontrollarkene er derfor tegnet med øye = −bakke + 0,6, som står i overskriften.
