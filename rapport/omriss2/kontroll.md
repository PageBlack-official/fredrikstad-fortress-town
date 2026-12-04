# OMRISS 2 (PAG-1893): omrissdeling for 12 hus, data i husark med deler[]

Ingen kode. Ingen godkjent.ja. Arkene (foto | modell, skråfoto | modell) ligger lokalt i rapport/omriss2/ark/ (Street View, committes ikke).
Fire løp (A–D, tre hus hver) med felles byggetre ~/sot-maskin/omriss2-bygg, 21:40–22:15. Hovedløpet leste ark 1 for alle forslag true og rettet takfarge på Bingsgata 17 og vegg/tak på Smedjegt. 89.

| hus | delt | deler | forslag | grunn |
|---|---|---|---|---|
| bnr-6276466 Heibergs gt. 29 | ja | hus: karnappen/risalitten 3,66 × 1,7, flatt 3,8; frontispisen som ny fasade i hovedveggens plan | true | 1-k9a/2-v7h: mansardflanker, lav karnapp, frontispis, åpninger og farge stemmer. Regel 52 krever at utfylling_v39.py kjøres på nytt ved godkjenning |
| bnr-13416370 Bingsgata 17 | ja | bort: flik 0,8 m i V-enden (fronten 8,3); hus: bakfløy, pult 3,9/2,6 | true | 1-v5h: bredde, tre vinduer, takfot, takflate og pipe; taket rettet til 172/119/90 mot fotoets 168/123/106 |
| pb-67 Rådhusets nordfløy | ja | mur: den grønne plankeveggen rundt rådhushagen, 3,8 m, 41 m langs Rådhusgaten og Kasernegaten; hus.fot 1,5 | true | 1-v3h/3-k1a: plankeveggen fyller bildet mot begge gater; farge, høyde, lengde. Hjørnet mot Kasernegaten satt etter linjene |
| bnr-193868126 Smedjegt. 89 | ja | bort: bakre stripe (OMRISS 1); hus: 1,6 m i SV-enden tegnet som enden av nabohuset Smedjegt. 87 (grått panel, sal 5,3/8,4) | true | 1-v1h: langside 3/3 med dør og gavl 1+2+2; langsida 9,34 m mot 9,3; vegg og tak rettet. Naboens bit står i dette arket (bnr-193868134 har ingen fasader) |
| bnr-13384452 Heibergs gt. 33 | ja | hus: glassverandaen 4,8 × 1,8, valm 3,2/4,3 | false | målene anslått, veggene tegnes som panel og ikke glass, SV-enden er gavl i k3a mot helvalm i modellen, NV-fløya mangler |
| bnr-13416060 Cicignongata 9 | ja | hus: nordenden av østfløya 5,2 × 2,6, valm 8,3/9,5; mønet nå der DOM har det | false | tårnet med spisst tak kan ikke tegnes (pyramide finnes ikke i husarkveien; valm på små omriss blir flat) |
| bnr-193868002 Færgeportgt. 83 | ja | hus: fløya langs Færgeportgata, kuttet langs diagonalen ytterhjørne–innerhjørne, sal 3,5/7,2 | false | valmhjørnet er løst (grat og kilrenne), men NØ-veggen ses bare fra 4 m eller bak nabohuset |
| bnr-193868207 Gamlebyen Hotell | ja (OMRISS 1) | hus: mansardfløya, knekken målt (z 5,5, d 0,8), egen veggfarge 142/123/108 (tegnes 117/104/88 mot 117/104/91) | false | takark og takvindu kan ikke stå på en del; skjevt omriss gjør at taket ser bort fra mone_langs_xy |
| pb-5 Lageret, kvartal 8 | nei | ingen: teglmuren står allerede som Rosinggårdens mur-del (bnr-193868282~2) | false | porten i muren kan ikke tegnes, og huset ses bare gjennom porten fra 28 m |
| bnr-193972160 gårdshuset bak Rådhusgt. 18–19 | ja | hus: rød tegltakkropp i nord, pult 3,8/7,5; hus: carport med takterrasse, flatt 3,2; hovedkroppen grå boks, pult 5,6/6,7 | false | ses bare gjennom passasjen fra 25 m; vinduene bak terrassen står på en kuttvegg uten fasade |
| pb-61 hjørnet Raadhusgt./Smedjegt. | delvis (i naboarket bnr-6242812: lavt tilbygg i vest som del, flatt 3,2) | – | false | stripa må slås sammen med bnr-6242812; deler[] kan bare trekke fra et omriss |
| pb-62 Smedjegata mot plassen | nei | – (bare møne 7,2 fra DOM) | false | stripa er nederste del av valmen til bnr-193868096; deler[] kan ikke legge til |

## Det som trenger kode (datalag.husark_deler / tak), ikke skrevet
1. En del som legges TIL hovedkroppen fra et annet omriss (`type: inn`), og et ark som tar bort sitt eget bygg (pb-61, pb-62).
2. `deler[].takarker` / `takvinduer` (Gamlebyen Hotell).
3. Pyramide/spir for en del (Cicignongata 9).
4. `deler[].aapninger` i en mur-del (porten i Rosinggårdens mur foran pb-5, døra i hageveggen ved Kasernegt. 51).
5. Fasade på en kuttvegg mellom deler (bnr-193972160).
6. Glassvegger på en del (verandaen på Heibergs gt. 33).
7. Tak over skjeve firkanter som følger mone_langs_xy (Gamlebyen Hotell).

## Regler med de fire true godkjent i kopi (959b977 + arkene)
- Regel 52: FEIL (Heibergs gt. 29 tegner 21 elementer utfylling-v39). Etter `verktoy/utfylling_v39.py`: OK, 82 godkjente. Verktøyet endrer vinduene på 7 hus (de nye godkjente får v39 på uleste vegger), så det kjøres i flettingen, ikke her.
- Regel 48: OK. dom_sjekk: OPPFYLT. Lastetest: OK.
- Regel 44: 19 FEIL-linjer (15 etter FLETT 9): + Bingsgata 17-bakfløya (3 vegger), plankeveggen pb-67~1 (4 sider), Bingsgata 17 hovedkropp 97°/277° og pb-67 305°.
- Bildetid (dra, 3 runder, samme kjøring): før 23,8 ms, etter 23,8 ms.
