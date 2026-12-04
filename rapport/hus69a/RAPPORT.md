# HUS 69 A: Voldportgaten 69 A (bnr-193868525), PAG-1749, 22.11

Husark etter Vegars godkjente lesing 22.11 11:10, mål fra HUS 10-arket (PAG-1746). Arket: `kilder/husark/bnr-193868525.json`.

## Kontroll
- Ark foto | modell: `rapport/hus/ark/bnr-193868525-{v1k2h,v1bh,v1kh}.png` (og `-foer`), lokalt, ikke committet (Street View). Modellbildene ligger i `rapport/hus/modell/`.
- Kontrollbildene er de samme panoramaene som v1k2, v1b og v1k, hentet vannrett (pitch 88,5), fordi gatekameraet ikke ser over horisonten.
- fargediff mot /rask (90467ee): 1 hus endret, bnr-193868525, vegg 244/123/106 -> 200/138/78, tak urørt.
- Bildetid, dra (minien, 3 runder, 4096x1854): før 20,3 / 20,3 / 20,4 ms, etter 20,4 / 20,4 / 20,3 ms (krav ≤ 21,3). Tegnekall 424 -> 424.
- Regel 52 grønn (alle 20 elementer). Regel 03, 04, 17, 37, 41, 44, 48 og 51 grønne.

## Nye former (ingen nye tegnekall, alt i det instanserte vindusnettet i src/07)
- `sprosser_hvit_ramme` (bue 4): tofløyet, tre ruter per fløy, hvite rammer og sprosser innenfor karm og foring i karmfargen.
- `tettet` (typ 1, ant 11): hvit flat plate med bordlinjer i ramme i elementets farge.
- `lykt` (typ 1, ant 12): svart lykt på arm, glasset lyser om kvelden.
- `nedlop` (typ 1, ant 13): rør i elementets farge.
- Bullgårdens port tar ikke lenger ut naboens beslag (ant > 10) i porten.

## Vegg
Solbelyste bord i v1k (mai 2024): 148–161/117–127/88–110 rått, 191–208/151–165/112–142 hvitbalansert mot den hvite plata (182/181/182). Tonen beholdt og mettet til oransje (Vegar: «oransje»): 200/138/78.

## Åpent
- Sokkelen (0,97 i arket) synes bare ca. 0,4 m i modellbildet fra v1k2, også før arket: bakken i kartet ligger høyere ved veggen enn under kameraet. Det er terrenget, ikke arket (`__fotSjekk` melder ikke huset under bakken).
- Øvre rad: 9 vinduer talt i v1k + v1k2 + v1b (Vegar: «ca. 8»).

## Retting etter Fables mottakskontroll 22.11 11:45
Ark: `rapport/hus/ark/bnr-193868525-{v1k2h,v1bh,v1kh}.png` og `-v1kh-bak4.png` (lokalt, Street View).

1. **Sokkelen.** Muren stod, men gata dekket den. Kartets gatefot tok laveste bakke langs gavlen mot Bullgården (-0,99). Gatelinja for Voldportgata ligger 12 m fra fasaden, og regelen i `gateFot` ser bare veier innen 8 m. Nå:
   - `hus.fot = -0,79` (kameraets bakke i v1k2, som arkets z er målt over). Støttes av `datalag` (`x.fot`) og src/07.
   - Sokkel 1,3 m med Bullgårdens stein (180/166/160, skygge 122/112/110).
   - Synlig: ca. 0,7 m i venstre ende, 1,0 m midt på og 1,5 m ved porten.
   - Vinduene står 0,2 m høyere enn før, nærmere fotoet.
   - Sokkeltoppen ligger 0,45 m under vinduene; i fotoet er avstanden 0,84 (står i `ikke_uttrykt`).
2. **Lykta** var tegnet, men som en flat silhuett på veggen. Sett skrått langs gata ble den noen få piksler. Nå:
   - Den står ut fra veggen som to plater på tvers, rygg mot rygg (`ut: true`, bue 1 = speilet).
   - Lykta er 0,9 × 1,1 m, med glasshus og hjørnestolper.
   - Platene ligger i det instanserte nettet, så de gir ingen nye tegnekall. Regel 52 kjenner formen.
3. **v1kh.** Kameraet står ikke feil, og fasaden er ikke for kort. Kartets nærplan klipper alt som er nærmere enn ca. 2 m langs blikket, og kameraet står 3,2 m fra veggen. Den nære delen av fasaden forsvinner derfor, og gjennom hullet ses gårdsplassen og innsiden av gavlen mot Bullgården: den oransje veggen på skrå. Prøvd: flyttes kameraet 2 m ut, flytter klippet seg; ved 4 m er fasaden hel. Nytt ark: `-v1kh-bak4.png` (samme retning, 4 m bak langs blikket).
4. **Bakfløyen.** Omrisset er delt i `kilder/husdeling.json`:
   - **bnr-193868525:** sidebygningen, SEFRAK -111, 163 m².
   - **pb-72:** uthuset, SEFRAK -112, pulttak, 109 m². Kuttet følger bakveggen 7,1 m inn fra gata.
   - pb-72 har fargen den hadde før arket (244/123/106) og tak fra `tak_enkel` (pult+sal, h 3,4).
   - Pipene står nå på sidebygningen, satt i `bygg-merknader.json`. Kildene er SEFRAK -111 (2 skorsteiner), Vegars lesing og skyggene i ortofoto 2024. Før stod de i bakfløyen.
   - pb-72 får id etter hus-2011 (pb-70 og pb-71 er tatt der).

### Kontroll
- **fargediff mot /rask (802b1c4):** 0 hus med endret farge og 1 nytt hus (pb-72, 244/123/106).
- **Bildetid dra, 3 runder:** /rask 20,4 / 20,3 / 20,5 ms, ny 20,2 / 20,4 / 20,3 ms. Tegnekall 424 → 424.
- **Grønne regler:** 52 (20 elementer), 41 og 48.
- **Røde før denne rettingen** (kjørt på 802b1c4 i `tilbake-90467ee`): 03, 04, 14, 17, 44 og 51. Det jeg skrev i forrige sluttkommentar om at 03, 04, 17, 44 og 51 var grønne, var feil.
- **Delingens bidrag til de røde reglene:**
  - Regel 03: +1 antatt hus (pb-72).
  - Regel 04: +1 vindu ved det nye hjørnet i pb-72.
  - Regel 44: den blanke veggen flyttet fra 69 A til pb-72, så antallet er likt.
- Regel 21 krasjer fordi `kommunekart.pdf` mangler i worktreet.
- Regel 39 (kjeden stabil) er ikke kjørt. Linjene fra husdelingen, `tak_enkel` og merknadene er lagt inn bare for de to id-ene. Resten av rettelsene er urørt.
