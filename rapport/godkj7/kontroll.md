# GODKJENN 7 (PAG-1883), kontroll 25.11.2026

Grenen godkj7 står på **de1e3dd** (vinduer-2411 = /prove). Worktree `~/sot-maskin/godkj7`. Bare data er endret: `kilder/husark/<id>.json` og `kilder/arkiv/<id>/` for de 15 id-ene i saken, og denne fila. Ingen kode, ingen push, ingen .rask-klar.

Lesingen gikk i fire parallelle løp (A–D) 15:33–16:22, med felles byggetre `~/sot-maskin/godkj7-bygg` (detached de1e3dd, mkdir-lås). Koordinatoren leste ark 1 for alle tre forslag true før commit.

## Prøvebygging (ikke committet)
- Alle 15 ark er kopiert inn i byggetreet. De tre med forslag true er satt til `ja: true` i kopien: bnr-193868673, bnr-193867774 og pb-24. Alle tre gikk gjennom `legg_paa_husark`, `bygg.py enkel` og `server`.
- **Regel 52:** OK (351 hus, 74 med godkjent husark, 0 tegner utfylling uten merke).
- **Regel 48:** OK (0 overlapp over 5 % i 5 021 vinduer, 297 bygg).
- **dom_sjekk:** oppfylt, Del A urørt. **Lastetest:** lastet true, feil [].
- **Bildetid** (`PW_GPU=1 PROVER=dra RUNDER=3 node verktoy/ytelse_maal.mjs`, 4096×1854, perfNivaa 0 i alle runder; før = de1e3dd, etter = de tre godkjent; papirtoningen tatt ut i begge):
  - før: 27,0 / 26,4 / 28,2 ms, median 27,0
  - etter: 26,4 / 26,2 / 26,5 ms, median 26,4
  - ×0,98, under grensen ×1,05. Nivået er høyere enn i GODKJENN 6 (20,4), trolig fordi GODKJENN 8 brukte GPU-en samtidig; før og etter er målt i samme kjøring. Rådata: `~/sot-maskin/godkj7-verktoy/ytelse.json`.

## Forslag
3 true, 12 false.

| id | forslag | kort |
|---|---|---|
| bnr-193868673 sidebygningen til Raadhusgt. 22/23 | true | begge gatefasadene lest og målt (før ingen); tak mørk gråbrun, takfot 2,6, møne 4,9 |
| bnr-193867774 Torvgaten 65 | true | takform sal (skråfoto; DOM-pyramiden var nabotakene), etasjebånd, vegg og tak satt etter foto |
| pb-24 bod bak Heibergs gate 32 | true | NV-veggen sett fritt gjennom innkjørselen apr. 2024; pult med høy side mot NØ |
| bnr-193870201 Voldgaten 1 | false | omrisset slår sammen tre bygg; vinkeltaket kan ikke tegnes før deling |
| bnr-16324507 Cicignongata 9 B | false | hjørnehuset Ferjestedsveien 14 mangler i modellen; to takkropper i omrisset |
| bnr-193868479 Torvgaten 60 A, uthus I | false | ses bare på 30–38 m bak trær, gjerde, telt og bil |
| pb-46 murport mot Rådhusgata 13 | false | arket stemmer, men gårdsmuren mu-1 tegnes tvers over porten |
| pb-51 murport mot Kasernegata 47 | false | porten tegnes fra data/porter.json, ikke fra arket |
| pb-31 servicetelt | false | usett 2019+, ikke et hus |
| pb-40 kjellernedgang ved Provianthuset | false | usett 2019+ (brukerbildene fra 2019 er borte); husfeltene rettet etter 2010 og skråfoto |
| pb-50 glasspaviljong | false | bak plankegjerdet i alle år |
| pb-36 drivhus | false | usett (trær, busker, stakitt) |
| pb-39 pergola | false | usett, ikke et hus |
| pb-44 bod | false | usett (hekk) |
| pb-49 drivhus | false | usett (gjerde); buet glasstak |

## Arkene
36 ark i `rapport/godkj7/ark/<id>-<n>-<del>.jpg`; ark 1 per hus er det beste vinkelrette der huset fyller bildet, for de usette det som viser hvorfor. Kontaktark: `rapport/godkj7/kontaktark.jpg`. Arkene viser Street View og skråfoto og committes ikke (info/exclude). Nederste panel har kameraet 3–7 m bak langs blikket (nærplanet).
