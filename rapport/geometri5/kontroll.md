# GEOMETRI 5 (PAG-1978): glassveranda + de 11 ikke-godkjente fra GEOMETRI 4

Grunnlag: vinduer-2411 = rask-samlet 7c04562c. Byggetre `~/sot-maskin/geometri5-bygg`, verktøy `~/sot-maskin/geometri5-verktoy/`. Tre forker (F1–F3, rapportene `F1.md`, `F2.md` og `F3.md`) og ett eget løp.

## A. Verktøyhull
| nr | hull | status | hvordan |
|---|---|---|---|
| 7 | glassveranda som lett del | **lukket** | `geometri_kutt[].glass` + `glass_kilde` → `deler[].glass {ramme, glass, felt, brystning, bryst_farge, etasjer}` (omriss_dom fører feltet over). datalag gir delen glassfarge; src/07 `bygGlass` tegner stolper, losholt, svill og brystning på kantene som ikke står mot hovedkroppen, i husets nett, og gavlen i treverkets farge. Regel 44 leser glassvegger som glass etter kilde. Uten `felt_kilder.glass` stopper byggingen. Idempotent: andre `--tegning` gir «1 uendret», og arket er byte-likt etter omriss_dom + tegning en gang til. Prøvd på Cicignongt. 7 S (glassdel 9,4 m², to etasjer, ark 1-skraa). NØ-hjørnet er ikke målt (se B) |
| 3b | hjørnebiten i Raadhusgt. 18 | **lukket** | F3: 3,2 m², bunn 2,6, `under_hovedtaket`, linjene fra hjørneåpningene, innerveggen lest i v7h. Kodefeil rettet: `omriss_dom.skriv_ark` lagret ikke en del uten takform, så verktøyet fra GEOMETRI 4 virket ikke |
| 5b | listverk per fasade | **verktøyet lukket, ikke brukt** | `fasader[].listverk` + `listverk_kilde`: karmfargen på 13. plass med merket `'karm'`, så foringen ikke slås på. Smedjegt. 86 har samme brune karm på begge fasadene; det fotoet viser (hvite rammer i brun karm), var vindustypen `sprosser_hvit_ramme` (11 vinduer). Marketenteriets lyse karmer på SØ-sida (F1) kan nå føres når de er målt |

## B. Per hus
| hus | endret | godkjent | grunn |
|---|---|---|---|
| bnr-193820832 uthuset Cicignongt. 7 | Ø-langsida målt hver for seg i ua mai 2024 (18 m, 11°) og uc sep. 2023: dør u 3,23, vindu u 5,46 b 0,82, lite vindu u 1,45, åpent dørblad og én vindusskodde flate mot veggen (i stedet for fire skodder) | **ja** | ark 1-ua stemmer; V-veggen står 0,1 m fra bnr-193820824 og er ingen fri vegg (0 frie av 66) |
| bnr-13415897 Cicignongt. 7 | glassverandaen i S-gavlen som glassdel | nei | S-veggene ved verandaen er sett (skråfoto, sa/sb/sc), men ikke lest; NØ-hjørnet er ikke målt; V er ingen fri vegg |
| bnr-193867359 Smedjegt. 86 | sprosser_hvit_ramme | nei | NV usett etter alle dører; trappa er ikke målt (skråfotoet er for uskarpt) |
| bnr-193868037 Marketenteriet | SØ-langside og SV-gavl lest (F1) | nei | NØ-gavlen usett; venstre SØ-vindu bare sett i skråfoto; SV-arket kan ikke kontrolleres |
| bnr-193867952 Voldgt. 11 | fem kobberarker på delen (F1) | nei | kobbertak på takarker kan ikke tegnes (kodehull); gårdsveggene usett eller ikke lest (NV 298° i lys i skråfoto mot E, ikke lest) |
| bnr-193869580 Ravelinvakten | NV-gavlen lest i 2010 (F2) | nei | bare 2010 (Kruttårnet-regelen, Fable avgjør); SØ/NØ usett |
| bnr-193820557 Cicignongt. 8 garasje | uendret (F2) | nei | S sett bak hekk/voll, N/Ø 0 frie |
| bnr-193867847 Kasernegt. 51 | kontrollkamera g4a, tre takvinduer (F2) | nei | takflaten mot gården (glass, takvinduer), tre piper og NV-loftsvinduer er sett, men ikke i modellen; bakveggen usett |
| bnr-193867936 Rådhusgt. 16 | dører (F3) | nei | SØ usett etter alle dører; karmene er lyse i modellen og mørke i fotoet (listverk ikke målt) |
| bnr-193867987 Raadhusgt. 18 | hjørnebiten (F3) | nei | veggen tegnes mettet gul mot fotoets blekere oker; fargen er Vegars (02.11) og er ikke endret; N usett |
| bnr-193868029 Færgeportgt. 85 | årsaken til 44-feilen var data (NV uten vegger_ikke_sett), og den er rettet (F3) | nei | ark 1-q0d: veggen over porten «85» har et vindu, mens modellens mur er 3,9 m og uten vindu |

Dørene per usett fasade står i arkenes `felt_kilder.vegger_ikke_sett` (prefiks GEOMETRI 5) og i F1–F3.

## Krav
- Før (rask-samlet 7c04562c): 44 OK, 48 OK (0/4774, 311 bygg), 52 OK (109 godkjent), dom_sjekk OPPFYLT.
- Etter (vinduer-2411, tørrprøve): 44/48/52 OK (0/4776, 312 bygg, 110 godkjent), dom_sjekk OPPFYLT.
- diffhus: bare bnr-13415897~2–5, bnr-193820832, bnr-193867952~1 og bnr-193867987 (529 → 530 bygg).
- Bildetid dra 23,9 → 23,9 ms (PW_GPU, RUNDER=5).
- Ark før | etter og foto | modell ligger i `rapport/geometri5/ark/` (lokalt, ikke committet).
