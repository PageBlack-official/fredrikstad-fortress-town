# GEOMETRI 4 (PAG-1977): verktøyhullene fra GEOMETRI 3 + de 13 ikke-godkjente

Grunnlag: vinduer-2411 = rask-samlet 588b737e. Byggetre `~/sot-maskin/geometri4-bygg` (detached 588b737e), verktøy `~/sot-maskin/geometri4-verktoy/`. Ett løp, ingen forker.

## A. Verktøyhull
| nr | hull | status | hvordan |
|---|---|---|---|
| 1 | tillegg.tak | **lukket** | `datalag.TILLEGG_FELT` + `tak`. Regel 52 bruker samme `legg_paa_tillegg`. Prøvd på Marketenteriet: taket tegnes brunrødt (199/159/126 mot v0h 179–210/152–164/125–135), før oransje 244/120/104. Ingen andre ark har `tillegg.tak` |
| 2 | takvinduer på deler[] | **lukket** | `geometri_kutt[].takvinduer` / `takarker` (`{fasade\|kant, u, inn, b, h}`) føres av `omriss_dom.py` inn i `deler[]` med kanten fra den leste fasaden; `husark_deler` tegner dem (fantes fra OMRISS 4, men kuttet tok dem ikke med). Prøvd på Kasernegt. 55 (3 på delen, 4 + 1 i `hus.takvinduer`) |
| 3a | hjørnebit med bunn | **verktøyet lukket, ikke brukt** | `geometri_kutt[].linjer` (flere kuttlinjer + punkt) og `under_hovedtaket: true` + `bunn`: biten er vegger fra bunn til takfot med flat topp, og hovedtaket regnes over hovedkroppen ∪ biten (`legg_paa_husark`). I tegningen for et ugodkjent hus tas biten ikke med (ellers hull i kjedens tak). Raadhusgt. 18s åpne hjørne er ikke målt |
| 3b | vindu over halvvalm klippes | **lukket** | element `klipp: "tak"`: toppen settes 0,1 m under takflaten 0,4 m inn fra veggen, under 0,3 m igjen tas det ut. Bare der arket ber om det. Satt på vestgavlen i Raadhusgt. 18 |
| 4 | port/åpning utenfor omrisset | **lukket** | `geometri_kutt[]` med `utenfor: true, fasade, u0, u1, tykk, hoyde`: tynn mur i forlengelsen av en lest fasade (type mur), åpninger på fasaden med u i spennet følger muren. Muren regnes ikke med i omrisset før verktøyet (idempotent). Færgeportgt. 85: panelveggen u 10,71–13,2, 3,9 m, porten 1,5 × 2,0 |
| 5 | farge på dør/skodder/listverk | **lukket for godkjente ark (fantes), nytt: `tillegg.listverk`** | element `farge` på dør, `skodde` med `ut`, `hus.listverk`. Brukt på Smedjegt. 86 (dør brun, listverk, tak) og uthuset i Cicignongt. 7 (hvite skodder, mørk åpen dør). Listverk per fasade er ikke laget (én listverkfarge per hus) |
| 6 | 1. etasje i annen farge | **lukket** | `hus.sokkel {h, farge}` fantes for godkjente ark; nytt: `tillegg.sokkel` for ugodkjente. Rådhusgt. 16: h 2,7, 242/230/204 mot fotoets 247/236/205 |
| 7 | glassveranda som lett del | **ikke lukket** | krever ny deltype i src/07 (glassvegger + hvit ramme). Ikke gjort i denne runden |

## B. Per hus
| hus | hva verktøyet endret | godkjent | grunn |
|---|---|---|---|
| bnr-193867715 Kasernegt. 55 | 4 + 4 takvinduer (skråfoto 2024 W/N, `u_fra_px.py`), vegg fersken 216/184/166 (3 runder) | **ja** | ark v4h, v2h, v3h og skråfoto stemmer; gårdsveggene står ikke sett (PAG-1976). Skyggesida (v2h) er lysere i renderen enn i fotoet |
| bnr-193870333 Kruttårnet | N-veggen kontrollert i nov. 2020 (r0c, løv av) og mai 2024 (r0a); Ø-veggens døråpning lagt inn; tak lysere | **ja** | begge kildene i fasaden (`kilder_nyere`); S/V usett |
| bnr-193868029 Færgeportgt. 85 | porten «85» i egen mur utenfor omrisset, veggfarge | nei | NV-veggen 295° ikke prøvd i alle dører (regel 44 FEIL godkjent i kopi) |
| bnr-193867936 Rådhusgt. 16 | grå 1. etasje (sokkel/tillegg.sokkel), blek gul vegg | nei | SØ-veggen usett |
| bnr-193868037 Marketenteriet | tak brunrødt via tillegg.tak | nei | SØ/SV sett, ikke lest; NØ usett |
| bnr-193867359 Smedjegt. 86 | dør, listverk og tak etter v3h | nei | NV usett; trappa mangler |
| bnr-193820832 uthuset Cicignongt. 7 | hvite skodder, åpen dør | nei | skoddene ikke målt hver for seg; V usett |
| bnr-193867987 Raadhusgt. 18 | klipp mot halvvalmen | nei | hjørnebiten ikke målt; N usett |
| bnr-13415897, -193867952, -193869580, -193820557, -193867847 | uendret (bare `godkjent.grunn`) | nei | glassveranda / takarker ikke målt / usette fasader; dørene ikke prøvd på nytt i denne runden |

## Merk
- `omriss_dom.py --skriv` på hus uten `geometri_kutt` kan legge inn flytt og bort-deler (Kruttårnet fikk en bort-del på 11,4 m²). Kjør bare `--skriv` på husene med kutt; de andre ble satt tilbake.
- Arkene ligger lokalt i `ark/` (foto | modell, `<id>-foer-etter.jpg` = skråfoto 2024 | FØR | ETTER).
