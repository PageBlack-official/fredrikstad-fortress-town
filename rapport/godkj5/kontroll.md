# PAG-1796 GODKJENN 5: kontroll før sluttkommentar

Grenen godkj5 er laget fra 667f98d (hus-2011), i worktreet ~/sot-maskin/godkj5. Prøvebyggingen ble gjort 23.11 på samme maskin og i samme kjøring, i byggetreet ~/sot-maskin/godkj5-bygg (detached 667f98d), og er ikke committet. De 15 arkene ble kopiert inn, arket med forslag true ble satt til ja i kopien, og deretter kjørte `bygg.py enkel` og `server`. Byggetreet er satt tilbake etterpå med checkout.

Forslag true (1): bnr-193972187
Forslag false (14): bnr-13394024 bnr-193867707 bnr-193867596 bnr-193867723 bnr-16308102 bnr-193870252 bnr-193868533 pb-13 bnr-194006187 bnr-193972225 bnr-193971903 bnr-193971873 bnr-193972004 bnr-193971989

## Regel 52 (husark tegnet) i prøvebyggingen
`OK 52_husark_tegnet (husregisteret: 351 hus, 53 med godkjent husark, 0 tegner utfylling)`. Det er 52 fra før og 1 ny.

    OK bnr-193972187 Voldportgaten 72A, kremhvitt pusset murhus med pulttak, butikkvindu, dør og to lunettvinduer mot Voldportgaten (SEFRAK: hovedhus, butikkbygning): alle 5 elementer, farger, sokkel, bånd og takform tegnet

## Andre vakter i samme prøvebygging
- 48 (vinduer ikke oppå hverandre): OK. 0 overlapp over 5 % i 2714 vinduer.
- dom_sjekk: DOM OPPFYLT, Del A er urørt.
- last-test (ut/enkel): lastet true, ingen feil.
- test_legg (legg_paa_husark med ja=true i minnet): 15 av 15 går gjennom. Før saken stoppet bnr-193971989 på takformen.

## Bildetid i bevegelse (dra)
Målt med `PW_GPU=1 PROVER=dra RUNDER=3 node verktoy/ytelse_maal.mjs`, 4096×1854, trinn 1 i alle runder.

| runde | før (667f98d) | etter (1 ark ja) |
|---|---|---|
| 1 | 20,3 ms | 20,5 ms |
| 2 | 20,2 ms | 20,2 ms |
| 3 | 20,3 ms | 20,3 ms |
| median | 20,3 ms | 20,3 ms |

Etter / før = 1,00. Kravet er ≤ 1,05. Rådata ligger i ~/sot-maskin/godkj5-verktoy/ytelse.json.

## Arkene
- rapport/godkj5/ark/<id>-<n>-<del>.jpg: 46 ark. Hvert viser foto | modell fra samme ståsted, retning, pitch og synsvinkel, med husarket godkjent i en kopi. Under ligger modellen med kameraet 7 m bak, fordi nærplanet klipper vegger nærmere enn ca. 2–6 m. n = 1 er det beste vinkelrette arket per hus, så det kommer først når de sorteres på navn.
- Usette ark (bnr-193971873, bnr-193972004) viser kartet slik det tegnes nå, og overskriften sier det.
- Husene i Vegars dom (bnr-193867723, bnr-194006187) tegnes fra fryset. Kontrollarket viser derfor dommen, ikke arket.
- rapport/godkj5/kontaktark.jpg: alle 46 i små utsnitt, med id under hvert.
- Street View-bilder committes ikke (husregel). Arkene og kontaktarket ligger bare lokalt i worktreet, og bare denne fila committes fra rapport/godkj5.

## Hovedløpets kontroll av løpenes forslag true
Løpene foreslo true på tre hus. Hovedløpet leste arkene selv og satte to av dem til false:
- bnr-193867707: etasjebåndet manglet, og det er lagt inn. Langsida mot Kasernegata kan likevel ikke kontrolleres ≥ 6 m vinkelrett (gata er 3–4 m), og vinduene der er plassert ±0,5 m etter skråfoto.
- bnr-193867596: på e4jh står modellkameraet et annet sted enn fotoet, fordi Toldbodgata ligger 1,5–2 m under nullplanet. Langsida kan derfor ikke vises på et ark som stemmer.
