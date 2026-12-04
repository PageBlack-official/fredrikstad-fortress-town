# GODKJENN G1 (PAG-1973): de 14 geometrihusene etter GEOMETRI 1

Grunnlag: vinduer-2411 = rask-samlet d9b006a6. Byggetre `godkjenn-g1-bygg` (detached), verktøy `~/sot-maskin/godkjenn-g1-verktoy/`.
Ark (lokalt, ikke i git): `rapport/godkjenn-g1/ark/<id>-<NR>-<del>.jpg` (foto | modell, arket godkjent i kopi) og `<id>-9-skraa.jpg` / `pb-3-3-skraa.jpg` (skråfoto 2024 | modell).

Godkjent: 1 av 14 (pb-3).

| hus | navn | godkjent | grunn (kort) | ark |
|---|---|---|---|---|
| pb-3 | Garasjen ved Bings gate 24 | ja | leddport (tettet, beige plate i ny felt_farge) og vegg stemmer i a1n (port 150/129/112 mot 148/129/112, vegg 145/123/91 mot 146/127/96); pipe tatt ut; tak og form stemmer i skråfoto; langsider/S ikke sett | 4-a1n, 3-skraa |
| bnr-13416559 | Ove Ramms gate 10 | nei | ingen terrassemur i foto/ortofoto (gressvoll med stakitt) – ikke ført i data/murer; karnappen målt, men deler[] kan ikke henge over bakken (kodefelt mangler, CEO); q1g-kameraet treffer ikke utsnittet | geometri1 1-q2g/1-q1g/1-k2b, 9-skraa |
| bnr-193868479 | uthus I, Torvgaten 60 A | nei | trærne står (ortofoto 2024, stammen i q0i); ingen andre år ser SØ-veggen, så de nakne trærne er tatt ut av modellbildet (SKJUL). Da ses to saltakkropper i fotoet mot én vegg/tak i kartet (delen er pult) – geometri | 3-q0i, 9-skraa |
| pb-2 | Sprøytehuset | nei | modelltrær i kontrollkameraet; Provianthusets omrisspiss (48) står | 1-q1a |
| bnr-193868363 | Binggården | nei | trapesomriss, gavl over SØ-enden mot valm i foto (uendret av GEOMETRI 1) | 1-q0e, 1-q1a |
| bnr-6276482 | Heibergs gate 31 | nei | hekk i alle år, kamera under nullplanet; mansard og tverrgavl uten form | 1-q0a, 1-q1a |
| bnr-193870201 | Voldgaten 1 | nei | stopper byggingen i kopi: deler[] krever hus.takform på hovedkroppen; omrisset slår sammen tre bygg | 1-q0c, 1-q1c, 9-skraa |
| bnr-193820417 | Transformatorkiosken | nei | kontrollkameraene treffer naboen/hekken, ikke kiosken | 1-q0a, 1-q2a |
| bnr-193971210 | Kommisjonsgårdens uthus | nei | plankegjerde på naturstein foran mangler i modellen; takform per fløy kan ikke uttrykkes | 1-v5h, 1-v6h |
| bnr-193868312 | Uthus i Rosinggården | nei | ingen lest fasade (usett) | 9-skraa |
| bnr-193972411 | Sindinggården, uthus | nei | ingen lest fasade (usett) | 9-skraa |
| pb-40 | kjellernedgang | nei | ingen lest fasade (usett) | 9-skraa |
| pb-44 | bod, Heibergs gate 41 | nei | ingen lest fasade (usett) | 9-skraa |
| bnr-6246729 | garasje bak Heibergs gate 43 | nei | ingen lest fasade (usett) | 9-skraa |

## Kodeendring (bare pb-3 bruker den)
`tettet` med `felt_farge` tegner platen i den fargen (datalag: 14. plass i vektoren; src/07: palettplass i `bue` som fyllingsport, og grenen «grønn fløydør» tar bare bue 2–9). Uten `felt_farge` er `tettet` hvit som før.

## Ikke gjort, med grunn
- Ingen mur i data/murer: fotoene viser en gressvoll, ikke en mur.
- Karnappen: deler[] har ingen bunn over bakken. Den trenger et nytt felt (forslag: `deler[].bunn`, der delen tegnes fra fot + bunn uten grunnmur under). CEO avgjør.
- Trelaget er ikke rettet: trærne står i virkeligheten.
