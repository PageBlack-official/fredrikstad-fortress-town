# GEOMETRI 10 (PAG-1987): kontroll

## Del A (cad052c6)
Fire takformhull fra GEOMETRI 9: `_halvplan` langt fra origo (Bings gate 22), `takform.skjev_ende` (Prestegården), `takform.dybde`/`ender[].dybde` + `felt_kilder.valm_dybde` (Raadhusgt. 18) og `fasader[].lest_u: []` = sett, ikke målt (Salamandergården N). Regler: 44/48/52 OK (0/4761, 314 bygg, 113 godkjent), dom_sjekk OPPFYLT, diffhus 534 → 534: 112 godkjente uendret. Én er endret: bnr-13416060~1 (Cicignongt. 9) var flat på grunn av feilen og er nå valm, som arket sier.

## Del B: 1 av 10 godkjent
| hus | godkjent | stopper |
|---|---|---|
| Prestegården bnr-193868142 | JA | (skjev_ende, farge, bånd, listverk etter f5pb; F2.md) |
| Cicignongt. 7 bnr-13415897 | nei (trukket av hovedløpet) | regel 44: to målte vinduer (sor_ost z 4,41; hjorne_no z 5,8) står over østfløyas takfot 4,8. Piper, glass og tak er ført (F4.md) |
| Raadhusgt. 18 bnr-193867987 | nei | valmdybde målt 3,85 i DOM (ikke 4,5–5: det var pipa), pipa flyttet; valmtoppen står fortsatt ca. 20 px av i v7h (F1.md) |
| Majorens bnr-193868622 | nei | takform sal + bakfløy pult lest; gårdsfasaden sett, ikke målt; SV usett (F1.md) |
| Bings gate 22 bnr-13416419 | nei | valm ført; trappet V-ende gir gavltrekanter; ingen kamfit for g7a; V usett (F2.md) |
| Salamandergården bnr-193868150 | nei | N hvit med lest_u: []; fotoet har ca. ti vinduer på N, modellen fire, kan ikke måles (F2.md) |
| Voldgt. 11 bnr-193867952 | nei | 8 arker plassert etter kamfit; arkfronter uten vinduer, lav gavl i hjørnet, NV-lyshet, usette gårdsvegger (F3.md) |
| Toldbodgt. 36 A bnr-193868711 | nei | gul gårdsside og S-gavl ført; gårdssidas åpninger sett, ikke målt (F3.md) |
| Smedjegt. 86 bnr-193867359 | nei | NØ-gavlen har 4 vinduer, men gavlen er 9,06 m i fotoet mot 10,87 i omrisset: delingen mot pb-71 må flyttes (F4.md) |
| Kasernegt. 50 bnr-193867804 | nei | hele bygget rosa etter Vegars dom 10.11, Bethania delt i to deler med DOM-høyder; Bethanias gatevegg ikke målt (F5.md) |

Regler etter del B: 44/48/52 OK (0/4766, 317 bygg, 114 godkjent), dom_sjekk OPPFYLT, diffhus del A → del B 534 → 537: bare Prestegården, Kasernegt. 50 og Majorens (tegning) er endret; de 113 godkjente er uendret.

## Funnet i hovedløpet
- Regel 52 krasjet (`KeyError: 'hvorfor'`) på tre gamle `ikke_uttrykt`-poster uten `hvorfor`. Regelskriptet viste da den committede rapportfila («OK, 98 godkjent»). Postene er rettet. `regler_v.sh` melder nå krasj.
