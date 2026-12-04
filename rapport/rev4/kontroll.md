# REVISJON 4 (PAG-1794), kontroll 23.11.2026

Grunnlag: grenen rev4 fra **354b231** (GODKJENN 3). SOT FLETT 4 (PAG-1793) var ikke committet på hus-2011 da saken startet 03:31 (hus-2011 sto på 667f98d). Arkene til bnr-13416060 (GODKJENN 1, godkj1) og bnr-193867626/-193874363 (GODKJENN 2, godkj2) er hentet inn fra de grenene før rettingen. Ved fletting: ta rev4 sin side for disse tre. Bare data er endret: `kilder/husark/<id>.json` og `kilder/arkiv/<id>/`.

To commits: 84d801f (04:21, mellomstand) og commiten med denne fila (05:2x, sluttstand etter at løpene var ferdige). Tallene under gjelder sluttstanden.

## Prøvebygging (ikke committet)
- Byggetre `~/sot-maskin/rev4-bygg` (detached 354b231). De sju arkene er kopiert inn, og de fem med forslag true er satt til `ja: true` i kopien (`~/sot-maskin/rev4-verktoy/bygg.sh <id…>`). Alle fem gikk gjennom `legg_paa_husark` og `bygg.py enkel` + `server`. Lastetest: lastet true, feil [].
- bnr-193974686 og bnr-6247822 har forslag false og ble bygd ikke-godkjent. (Arkene deres er laget med alle sju godkjent i kopi, så de viser hva en godkjenning ville tegne.)
- **Regel 52:** OK (351 hus, 57 med godkjent husark = 52 + 5, 0 tegner utfylling). **Regel 48:** OK (0 overlapp over 5 % i 2 732 vinduer).
- **Bildetid** (`PW_GPU=1 PROVER=dra RUNDER=3 node verktoy/ytelse_maal.mjs`, 4096×1854, trinn 1 i alle runder; før = 354b231 slik den står, etter = de fem godkjent; papirtoningen urørt i begge):
  - før: 20,2 / 20,7 / 20,3 ms, median 20,3
  - etter: 20,5 / 20,4 / 20,4 ms, median 20,4
  - ×1,005, under grensen ×1,05. Rådata: `~/sot-maskin/rev4-verktoy/ytelse5.json`.

## Arkene
30 ark i `rapport/rev4/ark/<id>-<fasade>.jpg` (1600 px) og `rapport/rev4/kontaktark.jpg`. De er Street View og committes ikke (info/exclude), som i GODKJENN 2 og 3. Hvert ark har foto | modell fra samme ståsted, med modellen 3–8 m bak langs blikket under, fordi nærplanet klipper. Papirtoningen er tatt ut i kontrollbygget (Cicignon ligger 530 m ute). Ark merket «uten-traer» har modelltrærne i siktlinja tatt ut av kontrollbildet, ikke av kartet.

| id | forslag | rettet i rev4 | ikke_uttrykt (kort) |
|---|---|---|---|
| bnr-13416060 | true | Identiteten er kontrollert: g5 (nov. 2020) ser østveggen til dette huset, 5,5 m unna. Matrikkelpunktet og Kartverkets adressesøk gir Cicignongata 9A; «10 Cicignongata» er kameraets adresse hos Google. Fire vindusakser per etasje i både foto og modell. De «fem rekkene» kom av at kontrollkameraet bruker lenkas synsvinkel som loddrett (se arket ost-2020-fovh). Vegg 238/238/235, tak 182/158/145 → 155/131/117 (skråfoto 2024, hvitbalansert) | **Østveggen tegnes blåhvit** fordi den står i kartets skyggelys. Det er belysningen i koden, ikke arkets farge, og dataene kan ikke rette det. Ellers: tårnet og karnappen, omrammingene, hjørnekassene og gesimsene, kjellervinduene og pipene |
| bnr-193867626 | true | Vegg 222/166/160 → 170/106/94, hvitbalansert mot karmer og hjørnebord i tre bilder (mai 2024, nov. 2020), kulør 1 : 0,62 : 0,55. Modellen leser 149/85/73 mot fotoets rå 146/88/76. Tak 231/170/148 → 180/128/120. Takarker: lest (de to arkene i modellen finnes ikke i noe bilde). Det rosa kom fra arkets tall, ikke fra renderen | piper, teglfløyen i nord, gavlbredden 11,1 mot 9,4 i SEFRAK, tannsnittgesimsen, trappa med rekkverk ved døra, hvite karmer tegnes grå (kode) |
| bnr-193874363 | true | Nye ark rett inn innkjørselen (apr. 2024, 32 m, og sep. 2026) med garasjen i bildet. Gavlen stemmer: hvit, tofløyet port (78 % av bredden i foto, 76 % i modell), saltak, mørkt tak. SV-vinduet er flyttet fra u 3,0 til 4,0 og smalnet fra 1,5 til 1,1 m (de venstre 2–2,5 m står bak en busk) | lampe; porten tegnes med gangdør; vindski; markise; omrisset ca. 1 m mot nr. 33; NØ- og NV-veggen er usett i alle år (skråfotoet viser hvit vegg og mørkt saltak) |
| bnr-193868088 | true | Nytt standpunkt fra motsatt fortau (mai 2024, 7,0 m, 24°), så ingenting klippes. Lenger unna finnes ikke: gata er ca. 7 m bred, panoramaene fra SV står bak hjørnehuset i alle år, og jul. 2025 er svart. Pipene er rettet: én mørk pipe midt på mønet (u 5,6, siktlinjer fra to panoramaer i mai 2024; nov. 2020 viser det samme) i stedet for to røde. Vinduene 3 + 1 per etasje stemmer | brune omramminger, hjørnebord og kroner; nedløp; vindu i NØ-gavlspissen; høyre hjørne 9,6 mot 10,1 i omrisset; kvartaltegningen har fire jevne vinduer (fotoet gjelder) |
| pb-6 | true | Tak 96/84/82 → 90/78/80, mørk brun tegl (modellen leser 75/64/67 mot fotoets rå 72/62/68). Det oransje Fable så, er nabohusene på begge sider. Porten var formen `port` med smal gangdør; nå er den en bred tofløyet port (`dor`, to like brune fløyer, midtfals, hvit omramming) på 2,0 × 2,35 m. Takfot 4,2 → 3,15 (gesimsen 3,1 over porterskelen, DOM 3,2). Vinduer, overlys, lykter og nedløp målt på nytt | halvvalm på et halvt tak (omrisset er delt langs mønet med bnr-193868010, SEFRAK -216); sildebeinmønsteret i porten; skilt; nabohusene tegnes oransje |
| bnr-193974686 | **false** | Nye standpunkter der huset ses: okt. 2019 13,5 m fra Toldbodgata (NV-gavlen hel), nov. 2020 med løvet av (NV-gavlen), og skråfoto mot N (hele SV-fasaden). Et modelltre (80,6/241,1) står i siktlinja; i fotoet står det bare en busk der. Treet er tatt ut av kontrollbildet. Tredje SV-vindu (u 10,75) lagt inn, lest_u 0–13,1, takarkene flyttet til u 8,3/11,6 (skråfoto N og E, Street View) | **Sokkelen på NV-gavlen** tegnes ca. 1,9 m; nov. 2020 viser ca. 1,1 m ved N-hjørnet. DTM støtter arket, så avviket er ikke avgjort. Ellers: treet i trelaget (PAG-1738), gjerdene, arkenes form |
| bnr-6247822 | **false** | Ingen husfelt endret. Kroken i takkanten kommer av omrisset: bakveggen er trappet i fire knekk, og takets bakflate følger dem. Den sørvestre delen ligger under nabotaket (DOM 8–10 m, `kilder/arkiv/bnr-6247822/dom-rev4.txt`). Mønet står 5,6–6,2 m inn fra gatefasaden mot 4,4–5,3 m i DOM, fordi omrisset er 12,6 m dypt (SEFRAK 14,0 × 8,4). Nordgavlen er dekket av det lave nabohuset bnr-193868029 | omrisset må rettes eller deles i PAG-1738; teglbuer; nedløp |

Dørene som ble prøvd per hus står i `kilder/arkiv/<id>/` (`rev4-dorer.json`, `rev4-doerer.json`, `dorer.json`, `dom-rev4.txt`).

## Funn utenfor de sju husene (ikke rettet)
- Heibergs gate 33 (huset foran garasjen til bnr-193874363) tegnes med rødt tak; fotoet fra sep. 2026 viser grå skifer.
- Nabohusene til pb-6 i Færgeportgata tegnes oransje; i fotoet fra mai 2024 er huset til venstre brunt treverk (huset til høyre er ikke med i bildet).
