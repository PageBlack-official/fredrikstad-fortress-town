# GODKJENN 11 + MÅL USETT 3 (PAG-1903)

Ark i `rapport/godkj11/ark/` (jpg committet etter bestillingen).

## Del A: GODKJENN 11
| hus | lest | godkjent | ark |
|---|---|---|---|
| bnr-193870309 Offisersvakten | Lest selv i k2i (okt. 2019, 4,9 m) og k3i. Målt i arket mot fotoet: døra z 0,14 / h 2,86 (foto ca. 0,18 / 2,8), overlyset 0,62 (0,6), vinduene z 1,4 / h 2,2 / b 1,25 (1,42 / 2,2 / 1,2), takfot 4,2 (4,05 under gesimsen). Olivengrønn tofløyet dør med overlys til venstre, to høye vinduer med mørke karmer, helvalm med rødbrun tegl og pipe. S-gavlen blank i begge. Granittrappa foran døra er ikke tegnet (står i ikke_uttrykt), og den lyse gesimsen var der fra før | ja | 1-k2i, 2-k3i |
| bnr-193972144 Uthus III, Voldportgt. 71 | Regel 52 var rød fordi `behold_ulest` holdt to utfylling-v39-vinduer på den usette S-veggen 212° (u 0,85 fra V-hjørnet, z 1,6 og 4,6). De sto 0,85 m fra den leste V-gavlen, og grensen er 0,6. Det var ikke høydene. Vinduene er ikke lest, så `behold_ulest` er satt til false (ingen andre modellelementer sto på uleste vegger), og de står i ikke_uttrykt. Foten: DTM langs N-veggen er flat (1,4–1,6, 0,5–4 m ut), og DOM − DTM 1 m innenfor veggen er 6,3, som takfoten. Høydene står derfor på DTM-bakken (± 0,3). Regelen er ikke endret | ja | 1-skraa |

Regel 44: OK før og etter (0 uten lesning på godkjente; ikke sett 19 → 20, S-veggen 212° på 193972144). Regel 48: OK før og etter. Regel 52: OK før (87), FEIL med 193972144 godkjent slik arket sto, OK etter (89). dom_sjekk: OPPFYLT. Lastetest: OK.
Bildetid dra (PW_GPU, 3 runder): før (live 89ca5fd) 24,0/23,7/24,0 ms, etter 23,9/23,9/24,0 ms.

## Del B: MÅL USETT 3 (10 nye hus, bare data)
Utvalg: de to siste fra 1898-utvalget (pb-18, pb-22). Registerark uten forslag med alle gatefasader sett i kalkylen fantes det ikke flere av. De 8 neste er derfor registerark uten forslag der kalkylen ser alle gatefasader unntatt én (flest sett i dag først). Den siste fasaden ble prøvd i skråfoto og gårdsrom. Fire løp (07:48–08:04, `date`). Ingen er godkjent, og alle 10 har forslag false. Dørene som er prøvd står i `rapport/usett3/usett.csv`.

| hus | forslag | grunn (kort) | ark |
|---|---|---|---|
| pb-18 Isegran, åpent treskur | false (usett) | Bygd etter apr. 2010, og panoramaene fra 2019 er svarte. Skråfotoet gir bare tak og farge, og et åpent skur kan ikke tegnes i husarket | 1-skraa |
| pb-22 Kruttmagasinet, Isegran | false | Bare apr. 2010. Skråfoto 2024 viser bare gresstaket i vollen. Fronten med portene er ikke sett i dag, og den kan ikke tegnes uten at terrenget foran senkes | 1-skraa |
| bnr-193867537 Infanterikasernen | false | Seks av ti fasader står bak teglmuren mot kasernegården (111 m, porten lukket i alle år). Torvet-sidene og Torvgaten er sett, men ikke lest. Midtrisalitten med trekantgavl kan ikke uttrykkes. Takfoten 10,0 (Street View) mot 9,2 (DOM) er ikke avgjort | 1-k14i, 2-k16i, 3-k17i, 4-k3i |
| bnr-13415897 Cicignongata 7 | false | N-veggen og Ø-gavlen stemmer. S ses bare på 27–54 m bak hekk, V ikke. Godkjent i kopi blir 44 rød (frontispisvinduet over takfoten) og 52 rød (`behold_ulest` holder 8 v39). Fargene er rettet (vegg 158/124/108, tak 84/84/86) | 1-k2i, 2-k4i |
| bnr-193868401 Kirkegata 31 A | false | SØ-fasaden er godt sett, men omrisset slår sammen hovedhuset og et lavt uthus i NØ (taket får flere valmede kropper, og 44 blir rød på 122°). NV og NØ er ikke sett | 1-u1, 2-k2i |
| bnr-300506942 garasje bak Heibergs gate 37 | false | Ingen fasade kan leses: 35 m bak hekk og stakitt. k-bildene viser nabohus. Skråfotoet gir form og farge, men ingen mål | 1-skraa, 2-u0 |
| bnr-193867324 Artillerismien | false | Bare SV-langsida er lest (kontrollert i u0 mai 2024). NØ-langsida har ikke noe panorama og står i slagskygge, og gavlene ses bare på 38–52 m. Halvvalmen er ikke målt | 1-u0, 2-k2n |
| bnr-193867502 Kjørbogården | false | Bare u 0–21 av 28,8 m av N-fasaden er lest, og fasaden mangler `lest_u` (står i ikke_uttrykt). S-veggene mot gården ses bare i skråfoto, og Ø-gavlen bare på 65 m | 1-k4i, 2-k5i |
| bnr-193867634 Vollmesterboligen | false | NV-langveggen er lest på nytt (sju vinduer, aksene 3,0 m; den gamle lesingen hadde 2,55). SØ-veggen ses bare i skråfoto. Gavlene ses bare på 25–34 m, og takformen er modellens | 1-u1, 2-u0 |
| bnr-193867952 Voldgt. 11 | false | Begge gatefasadene er sett i dag, men SV-fasaden står i `pb-59.json`. Vinkeltaket med valmet ytterhjørne og kobberarker krever deler[], og hjørneveggen med døra er ikke målt | 1-u0, 2-k3i |

Regel 44, 48 og 52 og dom_sjekk er uendret etter del B, fordi ingen ark er godkjent: 44 OK, 48 OK, 52 OK (89), dom_sjekk OPPFYLT.
