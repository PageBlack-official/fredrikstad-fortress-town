# TEGN USETT 2 (PAG-1942), 27.11.2026 – Studio

Regel (Vegar 21.11, Fable/døgnvakta 27.11): det som er sett, leses. En fasade står som LEST når to uavhengige kilder viser de samme åpningene innen 0,5 m, eller når den er lest i en kilde etter 2010. Det som bare er sett i Street View apr. 2010 og ikke er bekreftet senere, er USETT. Usette vegger tegnes blanke i husets veggfarge (behold_ulest false), uten gjettede åpninger, og de står i ikke_uttrykt med grunn og peker til dorer1/dorer2. Tak, takform og takfarge er fra skråfoto 2024, ortofoto og DOM. Regel 44, 48 og 52 er ikke endret.

Kontrollmetode (skript, Vegars dom 26.11): en affin modell av gavlplanet fra takfothjørnene og gavlspissen i skråfoto 2024 gir u og z for åpningene. Den sammenlignes med 2010-lesningen (`verktoy/proj.py`, `verktoy/grid.py`). Skråfotoet er svakt i høyden (± 0,7). Høydene tas derfor fra Street View når det står nesten rett på.

| hus | lest | usett (blank) | resultat |
|---|---|---|---|
| Kabelmagasinet bnr-193867421 | SØ-gavlen 155° (v2 apr. 2010 + skråfoto 2024 N: samme fire åpninger og innbyrdes avstand innen 0,44 m, men hele raden 0,84 m lenger mot NØ; u flyttet etter 2024, restavvik ≤ 0,35). NV-gavlen 335° (k0n 2010, kontrollert i Commons «Isegran.JPG» 29.08.2006 innen 0,34 m og i skråfoto 2024 S innen 0,30). Pipa over mønet (hus.piper). Tak fra skråfoto | langveggene 65° og 245° (jordvollen opp til takfoten) | godkjent |
| Kullboden bnr-193867405 | SV-gavlen 210° (k3n 2010 + skråfoto 2024 N innen 0,46 m). Lyst bindingsverk som felt i gavlens farge. Takfarge 108/110/104 fra skråfoto 2024 (før 72/69/77 fra 2010). Pipa på mønet (skråfoto 2024 W og S, inn 7,1 ± 0,7; modellen hadde ingen) | NØ-gavlen 30°, SØ 120°, NV 300° (bare 2010; 2024 slagskygge/trær) | godkjent |
| Annekset bnr-193867448 | SV-gavlen (skråfoto 2024 N), SØ-langveggen (skråfoto 2024 W), NØ-gavlen (k1n 2010 + skråfoto 2024 S innen 0,37 m; gavlvinduene løftet 0,65 m, de sto under takfoten i 2010-lesningen). Pipa tatt ut (ingen i skråfoto 2024) | NV-langveggen 300° (to vinduer i skygge mot E, ikke målbare; som SØ-veggen på Vollmesterboligen i PAG-1914) | godkjent |
| Widdingstua bnr-193867480 | NV-langveggen 316° (k1n 2010; to av fem akser kontrollert i skråfoto 2024 S og E innen 0,36 m, tre i slagskygge, ikke motsagt). SV-gavlen 227° (skråfoto 2024 N og E: blank panelvegg, gavlvindu med hvit ramme under mønet, ± 0,3; MÅL USETT 2 hadde det som «ikke målt»). Pipefarge mørk grå (skråfoto E; modellen tegnet den knallrød) | SØ 139°, NØ-gavlen 43° | godkjent. NB: NV er bare delvis bekreftet; Fable kan kutte |
| Sanitærhuset bnr-193971199 | ingen etter 2010 | alle | holdt tilbake (usett.csv) |
| Isegran uthus bnr-193867472 | ingen etter 2010 | alle | holdt tilbake (usett.csv) |

Rettelse til DØRER 2: Commons «Isegran.JPG» (29.08.2006, John Erlandsen, public domain) viser Kabelmagasinets **NV-gavl** (døra midt i, i flukt med vollmuren mot Mindre-Alvs vei), ikke SØ-gavlen. SØ-gavlen med pipepilasteren står bare i v2 2010 og skråfoto 2024 mot N.

Med de fire godkjent (byggetre fra 0f17d391 med arkene godkjent i kopi): 44 OK, 48 OK, 52 OK. Før (0f17d391): 44, 48 og 52 OK. dom_sjekk OPPFYLT før og etter. 97 godkjente ark (93 + 4).

Ark (ark/): <id>-1/2-<del> foto | modell (Street View 2010, øyehøyde som i GODKJENN 10, trær i siktlinja skjult der modellen dekket), bnr-193867421-2b-c05 Commons 2006 | modell, <id>-3-skraa skråfoto 2024 | modell fra fire retninger, <id>-4-usett modell alene med de usette veggene (trær innen 16 m skjult). Arkene <id>-0-skraa for de to husene som er holdt tilbake, viser skråfotoet.
