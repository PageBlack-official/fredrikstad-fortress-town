# PAG-1831 SOT VINDUER A: utfylling-v39 (midlertidig), 24.11

Grunnlag: rask-samlet 9f00537 (uten YTELSE 1). v39 = d6cd102, bygd på nytt i eget worktree (`bygg.py server`/`enkel`).

| | v39 d6cd102 | 9f00537 | ny |
|---|---|---|---|
| vinduer/dører/porter (regel 48) | 5 025 på 291 bygg | 2 766 på 203 | **4 833 på 297** |
| hus uten godkjent ark (276) | 3 508 | 1 458 | **3 525** |
| godkjente husark (71) | 1 454 | 1 245 | 1 245 (byte-likt 9f00537) |
| Vegars dom (4) | 63 | 63 | 63 |

- Laget: 2 067 elementer på 196 hus (2 018 fra v39, 49 fra blanke_vegger.py på dagens vegger, pb-70–74 m.fl.). Ikke lagt på: 16 over takfoten, 9 overlapp (se utfylling.md).
- **≥ 5 000 nås ikke:** hele gapet (−192) ligger utenfor laget: godkjente husark leser 209 færre elementer enn v39 hadde gjettet (husarket er sannheten, og husene skal være byte-like), og pb-1 (32, skjult etter PAG-1758), pb-57 (12) og pb-59 (18, delingene angret i PAG-1772) finnes ikke lenger. Husene uten godkjent ark har 17 flere enn i v39.
- Hus med vinduer i v39 som mangler nå: pb-1, pb-57, pb-59 (grunnene over). Ingen andre.
- Godkjente 71: alle byte-like med 9f00537 i by.json; resten av by.json likt; på de 196 husene er bare `vind` endret, og de gamle elementene står først uendret.
- Godkjenning i minnet (bnr-13384452, bnr-13394024): 0 av 10 / 0 av 11 utfyllingselementer tegnes, arket tar over.
- Regler: 48 OK (0 overlapp, 4 833), 49 OK, 52 OK (71 godkjent, 2 067 utfylling på 196 hus, 0 godkjente med utfylling), 06 OK (lastet, ingen feil), 07 OK.
  Regel 44: FEIL på to hus, begge røde også på 9f00537 og utenfor laget: Lysthuset (bnr-193867456, utenfor registeret, rødt i v39 også) og bnr-6276504 (godkjent husark, 2 vinduer over takfoten). 0 hus uten godkjent ark har blanke frie vegger (9f00537: 206).
- Bildetid dra, iMac PW_GPU=1, 3 runder, trinn 0: før 23,9/23,9/23,9 ms, etter 24,0/23,9/23,8 ms (×1,00).
- Bildene (`verktoy/vinduer_side.mjs`, samme kamera, ekte GPU): Voldportgaten, Torvet, Kirkegaten (sok), Tøihuset (sok). Blanke vegger som står igjen i bildene er godkjente husark (Rokkes hotell bnr-193867979, Torvgata 64 bnr-193867863): arket leser færre vinduer enn v39 gjettet. De røres ikke her.
- `kilder/husregister/register.json` er kjørt på nytt (sist committet ed8b2d3), så den viser også endringer fra arkene siden da.

## Retting 24.11 (Fable-mottak 07:20): godkjente hus, vegg for vegg

| | v39 d6cd102 | 32d00a6 | ny |
|---|---|---|---|
| vinduer, dører og porter (regel 48) | 5 025 / 291 bygg | 4 833 / 297 | **5 074 / 297**, 0 overlapp |
| 276 hus uten godkjent ark | 3 508 | 3 525 | 3 525 (laget uendret) |
| 71 godkjente husark | 1 454 | 1 245 | **1 486** (1 245 lest + 241 utfylling på vegger uten lesning) |

- **Per vegg:** 241 elementer på 31 godkjente hus, alle på frie vegger (≥ 3 m) uten noen fasade i arket. 175 av dem er v39-elementer. 66 er lagt med blanke_vegger.py: på 14 garasjer og uthus med takfot 1,9–2,4 m sto v39-vinduene over takfoten, og der er det lagt lave vinduer under takfoten. Tabellen per hus (vegger lest | med utfylling | blanke etter kilde | uleste med modellens elementer fra før) står i `utfylling.md`.
- **Vegger arket leser er byte-like:** by.json mot 32d00a6 har 32 endrede bygg. 31 av dem har bare nye elementer bakerst i `vind`, og alle elementene står i laget. Det 32. er bnr-6276504, der arket er rettet (punktet under).
- **bnr-6276504 (Heibergs gate 35), rettet i arket:** de to loftsvinduene i NØ-gavlen er senket fra z 5,95 til 4,8. Toppen sto på 6,95, mens takfoten er 4,44 og mønet 7,1 (DOM), og bakken foran gavlen er flat (DTM ±0,05 m). Høyden kunne ikke måles i v4 (45° skrått, 39 m). u, b og h er beholdt som lest. Endringen står i `endringer` og `z_merknad` i arket.
- **Regel 44:** rød bare på Lysthuset (bnr-193867456, utenfor registeret). 0 hus uten godkjent ark har blanke vegger, og 0 godkjente hus har blank fri vegg uten lesning. 2 vegger er blanke etter kilde (lest i arket): bnr-193870244 297° og bnr-193972438 302°.
- **Regel 52:** OK. 241 elementer på 31 godkjente hus, alle på vegger uten lesning. Regel 48 OK (5 074, 0 overlapp), 49 OK, 06 OK, 07 OK.
- **Godkjenning tar over:** prøvd i minnet. Når en fasade legges i arket langs veggen, går utfyllingen fra 24 til 0 på Rokkes hotell og fra 10 til 0 på Torvgata 64.
- **Bildetid** (dra, iMac, PW_GPU=1, 3 runder): 32d00a6 23,9 / 23,7 / 23,8 ms, ny 23,9 / 23,9 / 24,0 ms (×1,01).
- **Bilder** (v39 = /prove d6cd102, samme kamera): `Voldportgaten.jpg`, `Torvet.jpg`, `Rokkes-hotell-naer.jpg` og `Torvgata64-naer.jpg`. Råbildene ligger i `raa2/`.

## Garasjer unntatt 24.11 (Vegar 10:49: «Legg på /prove, unnta garasjer»)

| | v39 d6cd102 | 358dec1 | ny |
|---|---|---|---|
| vinduer, dører og porter (regel 48) | 5 025 / 291 | 5 074 / 297 | **5 023 / 297**, 0 overlapp |
| 276 hus uten godkjent ark | 3 508 | 3 525 | 3 525 (uendret) |
| 71 godkjente husark | 1 454 | 1 486 (1 245 + 241) | **1 435** (1 245 lest + 190 utfylling på 22 hus) |

- **Unntatt** (`vegglesning.UNNTATT_GARASJER`): 9 godkjente garasjer med takfot 1,9–2,6 m, 51 elementer tatt ut. Åtte av dem hadde
  bare lave vinduer under takfoten (47), og garasjen ved Lammers gate 2 (bnr-193870139, 2,6 m) hadde 4 fra blanke_vegger i husets
  rytme. Ingen av dem hadde v39-elementer. Hver uleste vegg står i regel 44 som blank etter kilde «Vegar 24.11 10:49: unnta garasjer».
  «14» i saken var feil telt: det var 8 med lave vinduer, og 9 garasjer med lav takfot fikk utfylling.
- **Ikke unntatt:** uthus (Uthus II Torvgaten 60 A og Uthuset i Torvgata 67 med 1 hver, Voldportgaten 71 uthus I med 10 og uthuset
  i bakgården i Kasernegata 50 med 2) og garasjer uten godkjent husark (v39-vinduene som i v39, f.eks. bnr-193874525 bak Heibergs
  gate 41).
- **Byte-likt:** by.json mot 358dec1 har 9 endrede bygg, alle i unntaket, og alle 9 er like med 9f00537 (bygget uten laget).
- **Regler:** 44 er rød bare på Lysthuset (utenfor registeret), med 0 blanke vegger uten lesning og 23 blanke etter kilde. 48 OK
  (5 023, 0 overlapp), 49 OK, 52 OK (190 på 22 godkjente, alle på vegger uten lesning), 06 OK, 07 OK.
- **Bilder** 358dec1 | ny, samme kamera: `Garasje-Lammers4.jpg` (bnr-193870163) og `Garasjer-Heibergsgate.jpg`
  (garasjene bak Heibergs gate). Råbildene ligger i `raa3/`.
