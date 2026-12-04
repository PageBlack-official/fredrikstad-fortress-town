# PAG-1889 SOT REVISJON 6: kontroll

Gren `rev6` fra vinduer-2411 @ de1e3dd. Bare data: `kilder/husark/<id>.json` (15) og `kilder/arkiv/<id>/dorer-rev6.json` (15). Ingen kode, ingen skudd, ingen /rask.

## Forslag
0 true, 15 false. Grunnen står i `godkjent.grunn` i hvert ark, og det som ikke kan uttrykkes, står i `ikke_uttrykt`.

## Prøvebygging (byggetre `rev6-bygg`, detached de1e3dd, arkene kopiert inn)
- **Med forslagene slik de står (ingen satt til ja):** regel 52 OK (351 hus, 71 med godkjent husark, som basen).
- **Med alle 15 ark godkjent i kopien** (strengere enn saken ber om): `legg_paa_husark` går gjennom for alle 15, byggingen går, og lastetesten gir `lastet: true feil: []`. Regel 52 er FEIL på to hus. Begge står i arket:
  - bnr-6276016: Vegars dom 09.11 tegnes foran arket (`del_a_frys.json`), så arkets vinduer og farge «ikke tegnet». Kjent fra PAG-1791; Vegar avgjør.
  - bnr-193820832: «godkjent, men tegner 4 elementer utfylling-v39» på de uleste veggene (gavlene og baksida). Uthuset står ikke i `vegglesning.UNNTATT_GARASJER`.
- **Bildetid** (`PW_GPU=1 PROVER=dra RUNDER=3`, samme kjøring, nivå 0, 4096×1854): før (arkene ikke godkjent) 23,8 / 23,9 / 23,9 ms, etter (alle 15 godkjent i kopi) 23,8 / 23,8 / 23,8 ms. Forhold ×1,00 (≤ ×1,05).

## Kontrollark
`rapport/rev6/ark/<id>-<nr>-<del>.jpg` (40 ark, foto | modell + modell 7 m bak) og `rapport/rev6/kontaktark.jpg`. Ark nr. 1 per hus er det beste vinkelrette. Arkene inneholder Street View og committes ikke (lokalt i worktreet, info/exclude). Kontrollbygget har papirtoningen tatt ut (`smoothstep(3800.,6000.,rr)` i den bygde HTML-en), ellers tegnes husene i Cicignon nesten hvite.

## Fargene etter retting (modellbildet, median over veggflaten)
| hus | arket før → nå | tegnet før → nå | foto |
|---|---|---|---|
| bnr-193820832 uthuset Cicignongt. 7 | 237/212/181 → 232/193/170 | 226/188/111 (gul-oker; registerets tegning rosa) → 230/164/110 | oransjeoker, 113/77/45 i skygge (k0a) |
| bnr-13416435 Bjarne Aas gate 1 | 146/121/112 → 140/112/97 | 128/100/88 (nordveggen, skygge) | 140/112/97 (k11a, overskyet) |
| bnr-13416427 Bings gate 24 | 192/189/179 → 166/165/168 | 191/184/151 (khaki) → 158/158/163 | 125/124/127 (v2h) |
| bnr-13416362 Bings gate 15 | 161/136/110 → 178/160/150 | 150/113/16 (okerbrun) → 159/137/118 | 181/153/121 (k0a) |

Renderen tar ned blått kraftig og løfter metningen mest der den er svak (src/01 punch). Nær-nøytrale farger må derfor settes med B ≥ R for å bli grå. Det beige på Bjarne Aas gate 1 i kartet er papirtoningen (src/01, 380–600 m), ikke arket.
