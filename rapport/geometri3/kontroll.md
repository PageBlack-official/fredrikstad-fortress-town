# GEOMETRI 3 (PAG-1976): 12 geometrisaker fra DØRER 6 + 2 fargesaker + Kruttårnet

Grunnlag: vinduer-2411 = rask-samlet 5e41a3ed. Tid: 21:29–23:05 (`date`). Fem løp (A–E) 21:46–22:43, hovedløpet før og etter. Uke 9 % ved start, 11 % ved 21:24Z (siste logglinje).

## C. Verktøyfeil (først)
- `dorer3/4/5/6.py` og `dorer6vid.py` (i `~/sot-maskin/dorer*-verktoy/`, kopi `verktoy/dorer6.py` her): husets eget omriss minus 0,3 m regnes nå som hinder i `fri_n` og `sperret` (id `selv:<id>`). Voldgt. 11 NØ: 23 → 0 «frie» panoramaer, Cicignongata 7 S: 24 → 1.
- `kilder/gate/sv_borte.json`: CIABIhCRKg9_GonMFFqvhYpb6sPK (jul. 2025, svart) og CIHM0ogKEICAgICMirChugE (Provianthuset, borte) lagt inn.

## Verktøyet (utvidet, deterministisk)
- `verktoy/omriss_dom.py` (omriss_dom 2): **`geometri_kutt`** i arket. Kuttlinja kommer fra data: på tvers av en lest fasade ved u, parallelt med en lest fasade (inn m), eller en linje med målt kilde (DOM-profil, ortofoto, SEFRAK). Biten måles i DOM − DTM (takfot p25 av kantrutene + 0,4 eller pultplanet, møne p90, form planfit). Formen kan komme fra skråfoto (`takform` + `takform_kilde`, `mone_langs: <fasade>`). Kilde per felt i `deler[].felt_kilder`. Måler mot omrisset før verktøyet (FRA_ARK=False eller hovedkropp ∪ deler for godkjente ark), så andre kjøring er lik.
- `verktoy/husregister_ark.py`: IndexError i `_kilde` når en del har vinduer (løp B).
- `datalag.utfylling_deler` + `regler/52`: utfylling-v39 på en vegg som er blitt en del, følger delen (bare hus med `geometri_kutt`, merket `utfylling_deler` i tegningen; toppen 0,1 m under delens takfot). Ellers mistet Cicignongata 7 alle elementene på den leste N-veggen.
- `verktoy/geometri_dom_tegning.py`: setter merket.

## Per hus
| hus | hva verktøyet endret | godkjent | grunn |
|---|---|---|---|
| bnr-13415897 Cicignongata 7 | 4 kutt: østfløy (sal Ø–V, 4,8/7,9), tverrgavl N–S (6,6/8,2), V-fløya som to pult (4,8 og 3,0/6,4); SV-delen pult 4,4/6,3 | nei | glassverandaene S og NØ (med sval) er sett og kan ikke uttrykkes; V usett |
| bnr-193867952 Voldgt. 11 | kutt langs diagonalen hjørnepunkt–innerhjørne: SV-fløya 118,8 m² sal 6,7/10,8 (DOM), hovedfløya sal; pb-59-fasaden kopiert inn | nei | ca. 11 kobberarker ikke målt; NØ 29° og NV 299° usett |
| bnr-193868037 Marketenteriet | tverrgavlene målt i DOM (`tverrgavler_dom`), halvvalm begge ender (gavl_til 5,64), vegg i `tillegg.vegg` | nei | SØ og SV sett, ikke lest; tverrgavl mot SØ kan ikke føres uten lest fasade; tak fortsatt oransje (`tillegg` tar ikke tak) |
| bnr-193868053 Undervisningsbrakka | kutt ved u 15,0: tilbygget i NØ sal 2,3/4,5 (DOM-profil, formen etter skråfoto) | **ja** | alt sett stemmer (q0d, v2h, v3h); delens 32°/125° usett; 44/48/52 grønne |
| bnr-193869580 Ravelinvakten | kutt 7,5 m inn fra SV: lave tilbygg pult 1,8/2,6; hovedkropp valm, møne 6,5 (stopper ikke byggingen lenger) | nei | bare SV lest; NØ usett |
| bnr-193820557 Cicignongata 8 garasje | bort-stripe 1,0 m mot V (DOM-kant 0,73–1,01 inn, ortofoto sterkest ved 1,0); fronten flyttet med | nei | fronten sett 16 m bak stakitt, åpen front tegnes rundbue; N/S/Ø usett. S-veggen står (ortofoto har ingen kant ved DOM-kanten) |
| bnr-193867359 Smedjegata 86 | «langside uthus» flyttet til pb-71 (`flytt_fasade.py`, 23,9 av 23,9 m på pb-71s omriss) | nei | døra og tak/listverk har feil farge; NV usett |
| bnr-193867715 Kasernegaten 55 | kutt langs diagonalen: fløya langs Kasernegaten sal 7,6/10,4; hovedkropp sal med gavl mot naboen i N (taket stikker ikke lenger opp) | nei | 4 + 4 takvinduer ikke ført (deler mangler takvinduer i kuttet); vegg laks mot brunoransje. Hjørnet står (DOM d −0,15) |
| bnr-193867847 Kasernegaten 51 | kutt 10,4 m inn (SEFRAK-bredden, DOM-renna): S-fløya pult 7,9/10,7 (rms 0,17); omriss_doms falske del (takfot −3,4) erstattet | nei | gatefasaden kan ikke kontrolleres fra kameraet; NV-gavlen delvis |
| bnr-193867936 Rådhusgata 16 | langsida delt ved u 14,8: teglhusdelen til pb-70; halvvalm mot SV, gavl_til 8,4 (v5h + DOM) | nei | veggen mettet oker mot blek gul, grå puss i 1. etg ikke uttrykt; SØ usett |
| bnr-193867987 Raadhusgaten 18 | takarken (u 10,6–13,2, tre vinduer) ført som frontispis fra skråfoto | nei | det åpne hjørnet krever en hjørnebit med bunn (kuttet tar én linje); vestgavlens vindu står over halvvalmen. Veggfargen er Vegars (2026), ikke endret |
| bnr-193868029 Færgeportgata 85 | DOM: grensa mot bnr-193868665 stemmer (u 13,2), ingen bort; lav kropp i smuget som del sal 3,0/3,4; sal med gavl mot gata; tak 116/110/112 | nei | porten «85» står utenfor begge omrissene (deler kan ikke legge til); DØRER 6s «nabogavl» var den lave kroppen |
| bnr-193870198 Laboratoriet | halvvalm begge ender (tak_til_ark, gavl_til 6,0, møne 8,6); V-gavlen lest (E1c nov. 2020); S og V lyse i 2024 (felt); farger etter modellbildet; regel 52-feilen (v39-vindu) rettet | **ja** | alt sett stemmer (E1c, E1b, v0h, skråfoto) |
| bnr-193820832 uthuset Cicignongata 7 | vegg 250/234/218 (tegnes 231/212/182 mot foto 248/237/211), tak mørkt grått | nei | døra på Ø-langsida tegnes brun; mai 2024 åpen med hvite skodder, 2022 grønn (farge satt fra 2022); skoddene ikke målt. V usett |
| bnr-193870333 Kruttårnet | N-veggen målt i q0a aug. 2010 (nisje u 5,32, lufteåpning u 0,99), takfot 5,6 (DOM), pyramide topp 10,0 (foto), tak mørk grå | nei | eneste leste fasade er fra 2010; skråfoto 2024 viser bare taket (Isegran-regelen). Kan godkjennes hvis Fable godtar 2010 |

## Regler (rask-samlet før, vinduer-2411 etter = det som publiseres)
- Før (rask-samlet 5e41a3ed): dom_sjekk OPPFYLT; 44 OK; 48 OK (4833 vinduer); 52 OK (105 godkjent).
- Etter: dom_sjekk OPPFYLT; 44 OK; 48 OK (4802 vinduer, 311 bygg); 52 OK (107 godkjent).
- diffhus før → etter: bare husene i saken (bnr-13415897, -820557, -867715, -867847, -867952, -868029, -868037, -868053, -869580, -870198 og delene `~n`). De 105 godkjente er uendret.
- Bildetid dra (PW_GPU, RUNDER=5): 24,1 → 24,0 ms.

## VERKTØY MANGLER (fra løpene)
- `geometri_kutt` kan bare kutte resten av omrisset (ikke en tidligere del), og bare langs én linje (hjørnebit med `bunn` på Raadhusgt. 18).
- Takvinduer/takarker på deler fra kuttet (Kasernegt. 55, Voldgt. 11), `hus.takarker` med `kant` uten lest fasade (Marketenteriet).
- `tillegg.tak` (takfarge på ugodkjente hus).
- Mur/port utenfor omrisset (porten «85»).
- Saltak med to takfothøyder; valmede ender på en pultdel; `aapning` med rett overkant.
- `kontroll.py`: øyet bør være DTM under kameraet + 2,5.
- Tegningens «ikke sett»-tekst på delenes vegger gjelder også vegger som er lest, men ikke godkjent (Cicignongata 7).

Arkene ligger lokalt i `ark/` (foto | modell per fasade, `<id>-foer-etter.jpg` = skråfoto 2024 | modell FØR | ETTER for alle 15, `<id>-dom.jpg`). Løpenes rapporter i `verktoy/rapport-A..E.md`.
