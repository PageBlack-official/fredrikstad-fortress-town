# PAG-1792 GODKJENN 3: kontroll før sluttkommentar

Gren godkj3 fra 667f98d (hus-2011), worktree ~/sot-maskin/godkj3. Prøvebyggingen er gjort på samme maskin i samme kjøring 23.11 og er ikke committet: de 8 arkene med forslag true ble satt til ja i en kopi, så ble `bygg.py enkel` og `server` kjørt, deretter ble arkene gjenopprettet og `ut/` satt tilbake med checkout.

Forslag true (8): bnr-6247822 bnr-193868223 bnr-193867979 bnr-193868088 bnr-193868274 bnr-193974686 bnr-193868231 pb-6
Forslag false (7): pb-5 bnr-193971369 bnr-6242812 bnr-193868126 bnr-193868541 bnr-193867855 bnr-193868312

## Regel 52 (husark tegnet), prøvebygging

`OK 52_husark_tegnet (husregisteret: 351 hus, 60 med godkjent husark, 0 tegner utfylling)`: 52 godkjente før og 8 nye.

    OK bnr-193867979 Voldportgata 74 (Rokkes hotell): alle 24 elementer, farger, sokkel, bånd og takform tegnet
    OK bnr-193868088 Rådhusgaten 22: alle 8 elementer, farger, sokkel, bånd og takform tegnet
    OK bnr-193868223 Muldvadgården, Kirkegata 30: alle 24 elementer, farger, sokkel, bånd og takform tegnet
    OK bnr-193868231 Balaklava (Færgeportgaten 78B / Kirkegaten 31): alle 23 elementer, farger, sokkel, bånd og takform tegnet
    OK bnr-193868274 Torvgata 62: alle 15 elementer, farger, sokkel, bånd og takform tegnet
    OK bnr-193974686 Toldbodveien 40 (Smedjegata 86): alle 13 elementer, farger, sokkel, bånd og takform tegnet
    OK bnr-6247822 Voldgaten 12, hovedbygning: alle 14 elementer, farger, sokkel, bånd og takform tegnet
    OK pb-6 Færgeportgata 85 (uten matrikkelnummer i modellen): alle 10 elementer, farger, sokkel, bånd og takform tegnet

## Andre vakter i samme prøvebygging
- 48 (vinduer ikke oppå hverandre): OK, 0 overlapp over 5 % i 2764 vinduer.
- dom_sjekk: DOM OPPFYLT, Del A urørt.
- last-test (ut/enkel): lastet true, ingen feil.
- 41 (sokkel skjuler ikke): FEIL på bnr-193870317 (Provianthuset, «vindu/dør i sokkelen står 14,38 m fra veggen»). Feilen er arvet fra PAG-1758 (GAMLEBYEN), står i et hus denne saken ikke har rørt, og er ikke ny.

## Bildetid i bevegelse (dra), `PW_GPU=1 PROVER=dra RUNDER=3 node verktoy/ytelse_maal.mjs`, 4096×1854, trinn 1 i alle runder

| runde | før (667f98d) | etter (8 ark ja) |
|---|---|---|
| 1 | 20,4 ms | 20,3 ms |
| 2 | 20,2 ms | 20,3 ms |
| 3 | 20,6 ms | 20,3 ms |
| median | 20,4 ms | 20,3 ms |

Etter / før = 0,995, under kravet på ≤ 1,05. Rådata ligger i ~/sot-maskin/godkj3-verktoy/ytelse.json.

## Feil funnet i prøvebyggingen og rettet i data
- bnr-193974686: `trapp.rekkverk: true` hang kartet («rgb.join is not a function» i src/07, `mat(T.rekkverk)`). Rekkverket må være RGB. Satt til [52,68,80], målt i k3.

## Arkene
- rapport/godkj3/ark/<id>-<del>.jpg: foto | modell fra samme ståsted, retning, pitch og synsvinkel (øye 2,5), pluss modellen 7 m bak langs blikket, fordi nærplanet klipper vegger nærmere enn ca. 2–6 m. Alle 13 ark med fasader ble godkjent i kopi da arkene ble laget, så modellen viser det husarket tegner, også for forslag false.
- bnr-193868541 og bnr-193868312 har ingen lest gatefasade. Arkene deres (`-usett-kartet-naa`) viser kartet slik det tegnes nå.
- rapport/godkj3/kontaktark.jpg: alle 59 arkene i små utsnitt, med id under hvert.
- Street View-bilder committes ikke (husregel, LESMEG og rapport/hus/ark i .gitignore). Jpg-filene ligger derfor bare lokalt i worktreet. Bare denne fila committes fra rapport/godkj3.

## Synsvinkelen
Lenkas fov er brukt som loddrett synsvinkel, slik husark_kontroll.py gjør. Det ble prøvd på skudd 20–34 m fra veggen (pb-5 k4, bnr-193868541 k3), der vannrett tolkning ga et for trangt bilde. Nær veggen (under ca. 8 m) ligger Googles posisjon 1–3 m feil, så øvre panel kan vise en annen vinkel enn fotoet. Les da bak-panelet.
