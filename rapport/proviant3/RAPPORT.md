# PAG-1758, retting etter Fables mottakskontroll 22.11 17:10 (Provianthuset, bnr-193870317)

Grenen er `proviant3` fra hus-2011 d1e977d. Kanonretningen fra d9758fe (229,6°) er med og er ikke endret.
Fasiten er Vegars foto fra vollen 22.11 (`kilder/arkiv/bnr-193870317/proviant-gavl-plattform-vegar-22112026.jpg`).

## Ståstedet
Ståstedet er tilpasset på nytt, fordi det gamle (-201,1; -164,5) bommet 133 px på plattformens sørhjørne i nærfeltet.
Med minste kvadraters metode mot gavltoppen, de to gavlhjørnene ved takfoten og plattformens sørhjørne fikk jeg (-200,5; -162,0), øye 1,6 m over bakken, retning 349,9° og 50° loddrett. Gavlen og hjørnet treffer nå innenfor ca. 10 px i bredden.
Gavltoppen står ca. 40 px lavere enn i fotoet. Det er kjent fra 22.11: et foto tatt ovenfra overdriver gavlen, og mønet er satt fra DOM.

## 1. Pipene
- Fotoet viser bart møne fra gavlen og innover, og to piper helt til høyre (x ca. 972 og 1015 av 1024).
- Projisert fra ståstedet står modellens piper 0, 1, 7, 2 og 3 (x 698–960) der fotoet viser bart møne. De er tatt ut.
- Pipe 8 (x 984) og pipe 6 (x 1013) treffer de to pipene i fotoet og står.
- Pipe 4 og 5 står utenfor bildet (x 1039 og 1069) og er ikke vurdert. Ortofoto 2024 har en pipetopp mellom dem, ved (-173,0; -99,2).
- Endringen ligger i `data/rettelser.json` (piper, Studio 23.11).

## 2. Vannet ved plattformen
- Vannkanten (vn-1) gikk langs plattformens nordvestmur. Kartverkets DTM 1 m (rå) har en hylle 2–5 m ut fra nordvest- og vestkanten, på -5,5 til -4,5 m, altså 1–2 m over vannflaten. Ortofoto 2024 viser den samme flaten mørk i husets skygge, og derfor leste fotomasken den som vann. Vegars foto viser berg og stein utenfor brystningen.
- Ny vannkant: DTM-koten vannflaten + 0,3 m (-6,25), glattet og flyttet 1,2 m ut, som kanten av den mørke hylla i ortofotoet. Den står i `data/vann.json` og er ført for hånd i `kilder/vann-maalt.json` med grunn.
- `vannfelt.json` (`vann.py felt`) og `bakke.json` (`bakke_dtm.py`) er laget på nytt:
  - 14 ruter i bakken er endret, alle ved plattformen.
  - Vannflaten ble -6,54 i stedet for -6,55, fordi medianen flytter seg 1 cm.
- Fra vollen (ark 1) ser du nå bare en stripe vann helt til venstre, som i fotoet. Det store blå feltet i det gamle arket kom av ståstedet: brystningen mot sørvest skal ses nesten på langs.
- Ved murfoten er hylla tegnet som bar bakke (lys) og gress, siden terrengnettet bare har de to. Steinene er ikke uttrykt.

## 3. Småhusene til høyre for gavlen
- **pb-31** er det mørke skuret eller teltet. Det var oransje (lånt fra nabohuset) og har nå farger målt i fotoet: vegger 50/47/45 og tak 140/143/140. Formen er uendret.
- **pb-40** er den skrå platen (luke eller rampe i tre) foran skuret. Den var et oransje hus og er nå tegnet slik:
  - en skrå flate fra 0,35 m over foten mot stien (sørvest) til 1,7 m mot nordøst;
  - høyden er anslått fra fotoet, ±0,4 m;
  - platen 122/98/77 og mørke sider.
- Begge er lest inn i arkets `tegning` (`husregister_ark.py --tegning`), med klasse foto.
- `husregister.py` kjenner nå «Vegars foto» som klasse foto. Bare disse to husene og pb-1 (skjul) har slike rettelser.
- Arkene er ikke godkjent.

## 4. Trærne
- Trærne 1153, 1169 og 1390 står i bildet: 6,9 m foran, 28° til venstre, rett foran, og 13 m foran ved sørhjørnet. Fotoet viser åpent gress uten stamme på alle tre stedene, så de er tatt ut av `data/traer.json` og ført i `kilder/bakke-maalt.json` (fjernet og dommer).
- DOM−DTM har krone over punktene. Den kommer fra et stort tre utenfor bildet til venstre, og det er greinene fra det som henger inn øverst i fotoet.
- 1196 (til venstre for bildet), 775 (til høyre for bildet) og 1226 (ståstedet står under det) står. Fotoet kan ikke si noe om dem.
- Arket viser kartet med alle trær, ingen er skjult i bildet.

## Regel 41
Åtte vinduer fra langsida, i to rader på fire, sto igjen over kanonplattformen etter at omrisset ble avsluttet i gavlen. De var 3–14 m fra veggen. Regel 41 var rød på live siden cb1164f.
`legg_paa_husark` tar nå ut gamle elementer (`behold_ulest`) som står mer enn 0,6 m fra husets vegger. Bare Provianthuset blir berørt av det, og husene som teller `husark_uten_vegg`, er like før og etter.

## Kontroll
Regel 41, 48 og 52 er grønne. Vaktene står i sluttkommentaren.

## Ark
- `ark-1-gavl-fra-vollen.jpg`: foto | modell etter | modell før (live a126909), fra samme ståsted.
- `ark-4-ovenfra.jpg`: før | etter, ovenfra (pipene, pb-31 og pb-40).
- `ark-5-fra-elva.jpg`: før | etter fra elva i nordvest (hylla, og vinduene på plattformen).
