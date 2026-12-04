# GODKJENN 9 + MÅL USETT 1 (PAG-1897)

Ark (skråfoto | modell) ligger lokalt i `rapport/godkj9/ark/` og committes ikke (skråfoto, lisens ikke avklart).

## Del A: GODKJENN 9
Forslag true fra PAG-1896 var tre ark, ikke fem: Bingsgt. 17 (bnr-13416370), Færgeportgt. 81 (bnr-193868096) og Cicignongata 9 (bnr-13416060). bnr-6242812 og Gamlebyen Hotell (bnr-193868207) har forslag false med grunn fra PAG-1896 og er ikke rørt.

Med de tre godkjent i kopi meldte regel 44 fire blanke frie vegger uten lesning (de fem i PAG-1896 gjaldt alle fem ark):

| hus | vegg | kilde | lesning |
|---|---|---|---|
| bnr-13416370 Bingsgt. 17 | Ø-gavlen 97°, 7,3 m | skråfoto 2024 mot W | ett vindu midt under mønet (z 3,8, h 0,95, ± 0,3); veggen under takfoten skjult av pb-3/tilbygget |
| bnr-13416370 Bingsgt. 17 | V-gavlen 277°, 7,3 m | skråfoto 2024 mot E | ett vindu midt under mønet (z 3,2, h 1,2, ± 0,3); nedre del skjult av uthuset |
| bnr-193868096 Færgeportgt. 81 | NØ mot gården 36°, 4,8 m | g7a mai 2024, skråfoto 2024 S/E/W | ikke sett: slagskygge under trekronene (også med autokontrast), plankegjerde og tre i g7a. `felt_kilder.vegger_ikke_sett` |
| bnr-13416060 Cicignongata 9 | N i innhakket 6°, 3,2 m | skråfoto 2024 mot S | to vinduer over hverandre (u 1,2; z 1,6 og 4,97). Vindu nr. 2 i 2. etg (u ca. 3,1, i knekken) og døra nederst (bakken ses ikke) står i `ikke_uttrykt` |

Etter godkjenning (på grenen):
- Regel 44: 0 blanke frie vegger uten lesning på godkjente ark (før: 0 med 81 godkjent; 4 med de tre i kopi). Regelen står FEIL som før på Lysthuset, plankeveggen pb-67~1 og to «vinduer over takfoten» (bnr-13418292, bnr-193867855~1), som ikke er i denne saken.
- Regel 48 OK, regel 52 OK (84 godkjent), dom_sjekk OPPFYLT, lastetest OK.
- Bildetid dra (PW_GPU, 3 runder): før 23,8/23,8/23,9 ms, etter 23,8/23,8/23,9 ms.

## Del B: MÅL USETT 1 (10 hus fra usett1 9d72212)
usett1-dataene er flettet inn som data i 1df9d1c. Utsjekkingen tok også med de tre GODKJENN 9-arkene i gammel versjon; de ble satt tilbake i 027d5e2. Husarkene er målt i tre løp (A: Street View, B og C: skråfoto 2024). Ingen er godkjent, og kartet er uendret (ugodkjente ark tegnes fra registeret). Ark ligger i `rapport/godkj9/ark/<id>-<nr>-<del>.jpg`.

| hus | kilde | forslag | grunn (kort) |
|---|---|---|---|
| bnr-193868266 Raadhusgt. 17 | Street View h0 mai 2024 | true | Hele gatefasaden er lest. Porten og vinduet over den er lagt til, og pipene er plassert langs strålen. Koordinatoren rettet rammene til sprosser_hvit_ramme (hvite rammer i blågrå foring) |
| bnr-6251323 Raadhusgt. 20 | Street View h0 mai 2024 | true | Kameraet er tilpasset begge hjørnene, og de to venstre aksene er lagt til. Koordinatoren rettet døra til en brun tofløyet dør; overlyset står i ikke_uttrykt |
| bnr-6251218 Raadhusgt. 19 | Street View h0 mai 2024 | false | SV-enden er ikke avgjort (u 0,55 eller 0). Takfargen er modellens (umålt) og tegnes mettet laksrød |
| bnr-193987397 rekka i kvartal 5 | skråfoto N/W | false | Omrisset slår sammen to bygg og må deles. Ingen fasade er ført; lesningen står i ikke_uttrykt |
| bnr-6251765 Uthus I, Torvgt. 57 | skråfoto E | false | V-veggen er lest bare ovenfra (± 0,3). Den flate grå takdelen kan ikke tegnes |
| bnr-300279164 rødt panelhus | skråfoto S/N | false | Den nedre delen av N-veggen ligger i skygge. Ø-gavlen ses svært skrått. usett.csv sier «vestgavlen», men det er østgavlen (126°) |
| bnr-193972624 sidebygningen Voldgt. 8 | skråfoto N | false | Den nedre etasjen mot hagen (stolper, felt, trolig svalgang) kan ikke leses eller tegnes |
| bnr-193972179 Uthus I, Færgeportgt. 84 | skråfoto S | false | Bare de øverste 2–3 m ses over det flate taket foran (± 0,5) |
| bnr-193972144 Uthus III, Voldportgt. 71 | skråfoto S/E | false | Høydene er regnet ut fra radavstanden. Foten av 1. etasje og døra er skjult. Veggen tegnes grå-beige (120/116/112), mens fotoet viser mørk tegl (81/80/83) |
| bnr-193867995 Raadhusgt. 18, uthus II | skråfoto N | false | 1. etasje står under svalgangstaket og bak et tre |

- Uleste vegger er ført som `vegger_ikke_sett` med grader på alle husene.
- Med alle ti godkjent i kopi tegner bnr-193972144, bnr-193972179 og bnr-6251765 utfylling-v39 på uleste vegger, og regel 52 blir rød der (alle tre har forslag false).
- Med de to husene som har forslag true godkjent i kopi er regel 44, 48 og 52 grønne for dem, og lastetesten er OK.
- På grenen: 44 er uendret (0 blanke uten lesning på godkjente ark). 48 og 52 er OK (84 godkjent), dom_sjekk er OPPFYLT og lastetesten er OK.
- De 5 som fortsatt er usett, er ikke rørt (bnr-193972152, bnr-193868630, bnr-193972519, bnr-6275109, pb-14). Fila `usett.csv` står.
