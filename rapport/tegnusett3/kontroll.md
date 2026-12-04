# TEGN USETT 3 (PAG-1950 DEL C): utvalg og utfall

Utvalget er husene uten godkjent ark der `rapport/hus2/kalkyle.csv` sier at alle gatefasader er sett i dag: 78 hus, alle med `godkjent.forslag` false.

Hvert hus ble prøvd mot to krav i bestillingen:
1. Alle gatefasader er faktisk lest. Kalkylens gatevegger (retning og lengde) ble sammenlignet med arkets fasader (utsidens normal innen 35°, minst 60 % av lengden): `~/sot-maskin/r52-verktoy/dekning.py`.
2. Det som stopper huset, er bare usette gård- eller bakvegger, eller vegger bak trær eller naboer. Grunnen i `godkjent.grunn` ble lest hus for hus.

Bestillingen holder omriss-/deler-saker, Kirka, særhus, pb-18 og pb-22 utenfor. Vegars dom-hus er også holdt utenfor, fordi de tegnes fra fryset og en godkjenning ikke endrer kartet.

## Utfall: 0 hus godkjent

| kategori | antall |
|---|---|
| gatefasade ikke lest (minst én av kalkylens gatevegger mangler i arket) | 38 |
| unntatt: deler[] 11, omriss 10, særhus 7 (telt, pergola, glasspaviljong, to drivhus, to murporter), Vegars dom 3, Kirka 1 | 32 |
| alle gatefasader lest, men stopper på noe annet enn usette vegger | 8 |

Ingen av de 78 oppfyller begge kravene. De åtte der alle gatefasader er lest, står fast på kontrollen eller det leste, ikke på usette vegger. Å tegne de usette veggene blanke løser derfor ikke noe for dem:
- bnr-193868347: butikkvinduer og glassdør uten form, gesims, og z er målt over en fot som DTM motsier.
- bnr-193972373 (Smedjegata 91, sidebygningen) og bnr-193971369 (Torvgata 57, sidebygningen): ingen standpunkt ≥ 6 m i en gate på 4–7 m, og terrenget.
- bnr-193974686 (Toldbodveien 40): kartets bakke ved NV-gavlen ligger 0,4–0,7 m for lavt (PAG-1738).
- bnr-193867707 (Kasernegata 56): langsida har ingen standpunkt ≥ 6 m under 47° i noe år.
- bnr-193867596 (Vennehaabet): Toldbodgata ligger under kartets nullplan, så kontrollkameraet bommer.
- pb-73 (Voldgaten 2, sidebygningen): to takkropper i ett omriss.
- bnr-193972225: teglhuset i smuget dekker vindu og dør i modellen.

Bjarne Aas gate 1 (bnr-13416435) har seks fasader i arket, men en av kalkylens seks gatevegger, vestgavlen (V, 11 m), er ikke lest. Den ses i v8h (rev6-ark 3, mai 2024: 2 + 2 vinduer og en dør) og er dermed ikke usett. Etter TEGN USETT-regelen (Cicignongata 7) kan en vegg som er sett, ikke tegnes blank.

Hele lista med grunn per hus står i `utvalg.csv`. Ingen ark er endret i del C, og `usett.csv` og `ark/` er ikke laget, fordi ingen hus ble godkjent.

## Hva som ville gitt utbytte
- **Ny regel for de åtte:** godkjenn når det leste stemmer, også der kontrollkameraet ikke treffer (smal gate, gate under nullplanet), med skråfoto 2024 som kontroll. Det er en endring av mottakskravet, og den må avgjøres av Fable eller Vegar.
- **Lese gatefasaden som mangler** på de 38. For mange av dem står fasaden bak hekk eller nabohus (se grunnen). En TEGN USETT-runde som også tar gatefasader bak trær og naboer som usette, ville gitt flere hus. Bestillingen sier «alle gatefasader lest».
