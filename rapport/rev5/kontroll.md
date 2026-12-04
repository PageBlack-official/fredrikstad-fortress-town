# REVISJON 5 (PAG-1798), kontroll 23.11.2026

Grunnlag: grenen rev5 fra **c5697c3** (hus-2011 etter FLETT 4). Arkene og arkivet er hentet fra rev4 (03317c2) for bnr-13416060 og bnr-193874363, og fra godkj4 (c425318) for de elleve andre. Bare data er endret: `kilder/husark/<id>.json` og `kilder/arkiv/<id>/`, pluss denne fila. Ved fletting: ta rev5 sin side for disse 13 arkene.

## Prøvebygging (ikke committet)
- Byggetre `~/sot-maskin/rev5-bygg` (detached c5697c3). De 13 arkene er kopiert inn, og de fire med forslag true er satt til `ja: true` i kopien: bnr-13416060, bnr-193874363, bnr-193868002, bnr-193867944. Alle fire gikk gjennom `legg_paa_husark`, `bygg.py enkel` og `server`.
- **Regel 52:** OK (351 hus, 63 med godkjent husark, 0 tegner utfylling). **Regel 48:** OK (0 overlapp over 5 % i 2 774 vinduer). **dom_sjekk:** oppfylt, Del A urørt. **Lastetest:** lastet true, feil [].
- Arkene er laget med alle 11 ark som har fasader godkjent i kopi (`rev5-verktoy/ark.sh`, med lås), så de viser hva en godkjenning ville tegne. Papirtoningen er tatt ut i kontrollbygget.
- **Bildetid** (`PW_GPU=1 PROVER=dra RUNDER=3 node verktoy/ytelse_maal.mjs`, 4096×1854, trinn 1 i alle runder; før = c5697c3, etter = de fire godkjent; papirtoningen urørt i begge):
  - før: 21,4 / 21,2 / 21,4 ms, median 21,4
  - etter: 21,4 / 21,3 / 21,3 ms, median 21,3
  - ×0,995, under grensen ×1,05. Rådata: `~/sot-maskin/rev5-verktoy/ytelse.json`.

## Arkene
44 ark i `rapport/rev5/ark/<id>-<n>-<del>.jpg` (1 = beste vinkelrette, 1600 px) og `rapport/rev5/kontaktark.jpg` (ark 1 for hvert hus). De er Street View og skråfoto og committes ikke (info/exclude).

| id | forslag | rettet i rev5 | ikke_uttrykt (kort) |
|---|---|---|---|
| bnr-13416060 Cicignongata 9 | true | Takform fra DOM og skråfoto: møne øst–vest 11,0 m, gavl mot vest, valm mot gata (`ender` + `mone_langs`). Tak 155/131/117 → 182/146/138, som tegnes terrakotta 216/126/95 mot fotoets 222/167/142 (sol, 35 m sør). Nye ark: solsida 6 m (ark 1), 35 m sør der taket ses i foto og modell (ark 2), skråfoto mot modell (ark 5). Blåhvitt målt: samme vegg tegnes 237/236/223 i sol og 201/218/222 på østveggen (skyggelys) | tårn og karnapp, omramminger, mønet ca. 1 m for langt nord (omrisset tar med nordfløya) |
| bnr-193874363 garasje bak Heibergs gt. 33 | true | Ark 1 er gavlen med modelltrærne tatt ut: garasjen står på samme sted og i samme størrelse i foto og modell. Sep. 2026-arket er tatt ut, fordi nr. 33 står foran garasjen i modellen. Ingen data endret | lampe, gangdør i `port`, takutstikk, markise |
| bnr-193868002 Færgeportgata 83 | true | Vegg 210/182/150 → 192/160/110, hvitbalansert i sol (g6b) og overskyet (g7b): oker 1 : 0,84 : 0,55–0,62. NØ-veggen ses bare fra 4 m (ark 4, nedre panel) | stående panel, mansard etter SEFRAK, brunt overlys |
| bnr-193867944 Therese M | true | Butikkdelen mot Rådhusgata u 13–28,7 lest (2018–2024), `lest_u` 0–28,7; takfot 4,85 avklart (g7a målte takrenna) | markiser, tegl på gårdssida, lykter |
| bnr-193867928 Voldportgata 75 | false | NØ-veggen målt på selve veggen, fire trapper talt, port 2,9 × 3,0 | L-omrisset gir én takkropp (ca. 18° mot 28–29° i DOM); omrisset må deles (PAG-1738) |
| bnr-13414904 Torvgata 61 | false | Omrissfeilen målt på nytt i DOM: tilbygg 1,35 × 6,6 m (ikke 9,0 m gavl) | tilbygget i full høyde; omrisset må deles (PAG-1738) |
| bnr-193868096 Færgeportgata 81 | false | Vegg 242/225/208 → 236/226/214 (hvitbalansert); pb-62 vist å være valmflaten (DOM 7,3 → 4,9) | delingen pb-62 må angres (PAG-1738) |
| bnr-193868207 Gamlebyen Hotell | false | `takform: valm` (skråfoto + DOM) | mansardfløya mot Rådhusgaten i samme omriss (PAG-1738) |
| bnr-193868282 Rosinggården | false | Omrisset målt i DOM: 0,6–1,3 m for langt | omrisset + teglmuren mangler (PAG-1738) |
| bnr-193971970 galleriet ved Tamburen | false | Ark 1 fra 28 m med modelltreet tatt ut; DOM-funnet ført | to takkropper i omrisset (PAG-1738) |
| bnr-193972136 uthus Kirkegata 29A | false | Ikke lenger usett: N-veggen ses gjennom åpen port nov. 2018 | veggen ikke målt (33 m, 57°); teglmuren mangler |
| bnr-193972314 Feiergården-boden | false | Tak → 130/120/104 (lys grå takstein, synlig over gjerdet), vegg → 104/52/47; standpunkt 12 m | sammensatt omriss, ingen vinkelrett ≥ 6 m |
| bnr-193972411 Sindinggården | false | Ikke usett: NV-gavlen mot Toldbodgata ses 2020/2024 (okergul plank, bordport) | veggen ikke målbar (1,6–2,5 m); omrisset dekker flere uthus (PAG-1738) |

Dørene per hus står i `kilder/arkiv/<id>/dorer.json`. Kvartaltegning, SEFRAK og kulturminnesøk er ikke åpnet på nytt for de ti GODKJENN 4-husene; dørene fra PAG-1795 står. To Dropbox-foto ga tidsavbrudd (CloudStorage, 60 s).

## Funn utenfor de 13 husene (ikke rettet)
- `felt_kilde` (entall) står fortsatt i 12 andre ark (bl.a. bnr-193867626, bnr-193868088, bnr-6247822, pb-3).
- Naboen vest for Cicignongata 9 tegnes krem med rødt tak; fotoet viser hvitt trehus med mørkt tak.
