# GODKJENN 6 (PAG-1816), kontroll 23.11.2026

Grenen godkj6 står på **14f6ff2** (hus-2011 etter FLETT 6, PAG-1815 done). Lesingen startet 09:31 på et worktree fra d1e977d mens FLETT 6 gikk. FLETT 6 rørte ingen av de fem husene, så grenen ble flyttet til 14f6ff2 før noe ble committet, og byggingen og kontrollen er gjort på 14f6ff2. Bare data er endret: `kilder/husark/<id>.json`, `kilder/arkiv/<id>/` og denne fila.

## Prøvebygging (ikke committet)
- Byggetre `~/sot-maskin/godkj6-bygg` (detached 14f6ff2). De fem arkene er kopiert inn. De to med forslag true er satt til `ja: true` i kopien (bnr-193971288 og bnr-193972438), og begge gikk gjennom `legg_paa_husark`, `bygg.py enkel` og `server`. De tre usette har ingen fasader og er ikke godkjent i kopien.
- **Regel 52:** OK (351 hus, 71 med godkjent husark, 0 tegner utfylling). **Regel 48:** OK (0 overlapp over 5 % i 2 773 vinduer). **dom_sjekk:** oppfylt, Del A urørt. **Lastetest:** lastet true, feil [].
- **Bildetid** (`PW_GPU=1 PROVER=dra RUNDER=3 node verktoy/ytelse_maal.mjs`, 4096×1854, trinn 1 i alle runder; før = 14f6ff2, etter = de to godkjent; papirtoningen urørt i begge):
  - før: 20,4 / 20,5 / 20,4 ms, median 20,4
  - etter: 20,3 / 20,4 / 20,6 ms, median 20,4
  - ×1,00, under grensen ×1,05. Rådata: `~/sot-maskin/godkj6-verktoy/ytelse.json`.

## Arkene
11 ark i `rapport/godkj6/ark/<id>-<n>-<del>.jpg`. Ark 1 er det beste vinkelrette arket der huset fyller bildet, for de usette det som viser hvorfor. Kontaktarket ligger i `rapport/godkj6/kontaktark.jpg`. Arkene viser Street View og skråfoto og committes ikke (info/exclude). Kontrollbygget har papirtoningen tatt ut. Nederste panel har kameraet 7 m bak langs blikket, på Kasernegt. 50 ark 2 8 m fram, fordi kameraet bak står inne i naboen.

| id | forslag | rettet | ikke_uttrykt (kort) |
|---|---|---|---|
| bnr-193971288 Voldportgt. 71, uthus I | true | Takformen er satt til saltak med `mone_langs` langs gata. Den var «motsagt»: DOM leste valm, mens foto og skråfoto viser gavl i begge ender. Pipa er flyttet til u 2,3 etter fotoet (modellen hadde den midt på). Taket er satt etter fotoet: 118/96/86 tegnet 111/85/71, nå 71/65/59 mot fotoets 63/64/63 | opphøyde gavler med beslag, portmuren mot NV, blomsterkassebeslag. Naboen i SØ (bnr-193868258) tegnes høy og blank, men det hører til naboens ark |
| bnr-193972438 Kasernegt. 50, uthus i bakgården | true | Pulttak med høy side mot plassen (NØ), møne 8,0 og takfot 6,4. Modellen hadde sal+sal, og PAG-1740 hadde byttet om lav og høy side. To små luker på langsida. Modellens to piper er tatt ut (skråfotoet viser ingen). Veggen er satt så modellbildet treffer fotoet: 81/84/81 → 113/110/106 mot 106–112. Taket er satt etter skråfotoet: 196/77/54 → 194/129/99 | stående panel, rosa plankegjerde og naboens lave fløy foran gavlen |
| bnr-193971261 Torvgt. 62, uthus I | false (usett) | dørene er prøvd og skrevet i `dorer.json` og `street-view.json` | – |
| bnr-193972381 Tøihusgt. 45, anneks | false (usett) | dørene er prøvd og skrevet | – |
| bnr-193972497 Torvgt. 67, uthus | false (usett) | dørene er prøvd og skrevet | – |

## Dører for de usette
- **Torvgt. 62:** Torvgata i apr. 2010, aug. 2010, okt. 2019, nov. 2020 og mai 2024 (port nr. 62 og plankegjerdet er lukket i alle), Raadhusgata og Voldportgata i mai 2024 (gatehusene står foran), skråfoto 2024 N/Ø/S/V, DOM (25 piksler), kvartaltegningen (ikke tegnet) og Dropbox-indeksen.
- **Tøihusgt. 45:** parkeringen ved Voldgata og Tøihusgata i mai 2024, nov. 2020 med løvet av og eldre år fra HUS 14. Plankegjerdet rundt hagen og det røde uthuset bnr-193870244 står foran. Skråfoto 2024 N/Ø/S/V, DOM (4 piksler), kvartaltegningen (ikke tegnet) og Dropbox-indeksen.
- **Torvgt. 67:** Torvgata i apr. 2010, aug. 2010, juli 2017, okt. 2018, okt. 2019, nov. 2020 og mai 2024. Den oker plankeveggen med grønn port foran pb-45 er lukket i alle år. Skråfoto 2024 N/Ø/S/V avgjør ikke. DOM (12 m²), Kvartal9 vegg 2 (ingen elementer) og Dropbox-indeksen.

Ikke prøvd: digitaltmuseum i nettleser og Østfoldmuseene. NB-søket og Dropbox-fotoene fra HUS-sakene ga ingen bakgårdsuthus (GAMLEBYEN, PAG-1786).

bnr-193972497 mangler `hus.takform` (SEFRAK sier pult, fallretningen er ukjent) og stopper byggingen hvis det godkjennes (FLETT 1787). Arket er usett og skal ikke godkjennes. Jeg har ikke rettet det, fordi fallretningen ikke kan leses.
