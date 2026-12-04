# GEOMETRI 3 (PAG-1976), løp E: Laboratoriet og Kruttårnet (del B)

`date`: start 21:46, slutt 22:43. Husene ble lest om hverandre, så minuttene per hus er anslått: Kruttårnet ca. 20 min, Laboratoriet ca. 37 min.
Bare de to arkene er endret, og ingenting er committet. Det finnes ingen kodeendring. Hjelpeskriptene ligger i `geometri3-verktoy/E/`: `prof.py` (DOM−DTM tvers inn fra en vegg), `gavl.py`, `fit.py` og `fit0.py` (kameraet tilpasset hjørnene, u for elementene) og `dtmkam.py` (DTM under kameraet, til OYE).

## bnr-193870333 Kruttårnet: godkjent ja (forslag true)
- **N-veggen er lest i q0a aug. 2010** (CIHM0ogKEICAgICMirChXg, 34–39 m, 13° på veggen, fov 30).
  - Hjørnene står ved x 497/868, og 371 px tilsvarer 11,08 m. Høydene er målt ned fra takfoten.
  - Rundbuet nisje: u 5,32, z 3,36, b 0,6, h 1,54, mørk (`aapning` med rund bue). Den grå steinomrammingen rundt nisjen kan ikke uttrykkes.
  - Liten lufteåpning: u 0,99, z 2,69, 0,39 × 0,25.
  - Usikkerhet: u ± 0,3 og z ± 0,5. Foten er skjult av bilene og gressbanken.
- **Takfot 5,6:** DOM−DTM tvers inn fra N-veggen. Flaten fra 1 til 3 m inn er forlenget til veggen (6,0), og 0,4 er trukket fra. omriss_dom sier det samme (5,6).
- **Møne 10,0 ± 0,5 regnet fra fotoet,** med kameraet utledet av bildet selv: avstand 39,1 m og horisont ved y 325. Toppen ligger 5,5 m bak veggplanet.
  - DOM leser 8,9 (p90) og 8,6 (flaten forlenget), altså lavt, som en spiss gjør i 1 m-ruter (GAMLEBYEN PAG-1896).
  - Ark 1 viser samme takprofil som fotoet med 10,0.
- **Takform:** `hus.takform` pyramide etter foto, RA og SEFRAK. Taket er mørk grå tegl [80,80,84] og tegnes 67/69/74 mot fotoets 51/55/57 i skygge. Modellen hadde rødt tak.
- **Veggfargen:** kartet tegner veggen med steinmønster (109/105/103), og den endrer seg ikke med `hus.vegg`. Fotoet er 61/59/64 i dyp løvskygge. Fargetonen (nøytral grå) stemmer, men kartet er lysere fordi det ikke har løvskyggen.
- **Ø, S og V (109°, 199°, 289°) er ikke sett.** Alle skråfotoene viser dem i slagskygge, og ingen panorama ser dem. De står etter TEGN USETT med `behold_ulest: false`, så de 26 gjettede registervinduene er tatt ut.
- **44/48/52 er grønne** med arket godkjent i kopi. Ark `bnr-193870333-1-q0a.jpg` (trærne i siktlinja tatt ut, OYE 3,6 = DTM 1,13 + 2,5) og `-foer-etter.jpg`.
- **Forbehold for mottaket:** den eneste leste fasaden er fra 2010. Skråfotoet fra 2024 bekrefter bare taket.

## bnr-193870198 Laboratoriet: godkjent ja (forslag true)
- **Takform:** `verktoy/tak_til_ark.py` ga `hus.takform` halvvalm med `ender` i begge ender, `gavl_til` 6,0 og møne 8,6 fra DOM (tak_dom endefall 0,21/0,29).
  - Foto: Ø-enden i v0h mai 2024 og skråfoto mot W, V-enden i E1c nov. 2020.
  - Kartet tegnet gavler før.
- **V-gavlen (254°) er nå lest.** DØRER 6 sa at det var 0 panoramaer innen 60 m. dorer6.py med retting C fant 20 frie innen 60 m (56–75°), og fire er hentet (E1a–d).
  - E1c nov. 2020 (54 m, løv av) viser fire vinduer: oppe u 4,72 og 7,87 (z 4,33, h 1,3), nede u 3,72 og 8,9 (z 1,28).
  - u er regnet med kameraet tilpasset tre hjørner, ± 0,5. Bredden 1,1 er tatt fra Ø-gavlen. De øvre vinduene står på samme z som på Ø-gavlen (4,34).
- **S-veggen og V-gavlen er lyse i 2024:**
  - V-gavlen er 224/222/220 i sol i E1b mai 2024, mens N-veggen i samme bilde er rød tegl. I nov. 2020 og 2010 var gavlen rød tegl.
  - S-veggen er krem i skråfoto 2024.
  - Begge er ført som `felt` [232,226,218] over hele veggen, med gavltrekanten på V. V-gavlen tegnes 223/215/203.
  - Når de ble lyse, og om det er kalk eller puss, står i `ikke_uttrykt`.
- **Farger etter modellbildet:**
  - Vegg [150,108,92] tegnes 129/89/71. Fotoet viser 143/123/104 (E1b i sol) og 115/87/62 (v3 i sol).
  - Tak [118,108,104] tegnes 113/99/92 mot fotoets 120/105/83. Taket er brun tegl, ikke grått: v0h-utsnittet i DØRER 6 tok med himmel.
  - Før tegnet kartet laks vegg og rødt tak.
- **Regel 52 var rød i DØRER 6** fordi arkets N-vindu ved u 24,72 (`ulest`, kopiert fra modellen) var nøyaktig samme vektor som utfylling-v39.
  - Vestre del av N-veggen er nå lest: tre vinduer etter døra i både v0h 2024 og E1c 2020.
  - v0h-kameraet er tilpasset tre hjørner og stemmer med v3 innen 0,4 m på de tre østre vinduene. Det ga døra u 11,79 (v3 sa 10,73) og vinduene 15,34, 18,83 og 22,62 (v3 sa 13,39 for det første).
  - Modellens 21,75 og 24,72 er tatt ut. `behold_ulest: false`, fordi alle fire veggene er lest.
- **Regel 44 på 254° er grønn** fordi gavlen er lest. 44/48/52 er grønne godkjent i kopi.
- **Ark:**
  - `bnr-193870198-3-E1c.jpg` og `-4-E1b.jpg` (trærne i siktlinja tatt ut) stemmer i rekkefølge, form og farge.
  - I `-1-v0h.jpg` og `-2-v3h.jpg` klipper nærplanet øvre panel; kameraet står 1,9–2,1 m over nullplanet, og jeg satte OYE 4,35/4,6.
  - `-foer-etter.jpg`: skråfoto | før | etter.

## Begge
- dom_sjekk er ikke kjørt i løpet. Ingen av husene er i Del A.
- `kilder/husregister/omriss_dom.json` er skrevet av `omriss_dom.py` uten `--skriv` for de to id-ene. Hovedløpet kjører verktøyet på nytt.
- Hentede bilder: `rapport/geometri3-sv/sv/bnr-193870198-E1a..d.jpg` + `hent-E1.json` (lenket mappe = dorer6-sv).

## VERKTØY MANGLER
- **Steinmuren følger ikke arkets veggfarge.** Kruttårnet tegnes med steinmønster i fast farge uansett `hus.vegg`. Det må avgjøres om det er riktig for naturstein.
- **Ingen form for omramming rundt en åpning** (nisjens steinramme).
- **kontroll.py bruker øye 2,5 over nullplanet.** Der bakken under kameraet ligger 1–2 m over nullplanet (Laboratoriegaten, parkeringen ved Kruttårnet), havner modellkameraet under bakken. Øyet bør settes til DTM under kameraet + 2,5 som standard (`E/dtmkam.py` gir tallet).
