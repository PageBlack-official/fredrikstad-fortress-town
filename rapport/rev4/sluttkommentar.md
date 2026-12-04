# PAG-1794 SOT REVISJON 4, sluttkommentar (Studio, 23.11 05:20)

[@CEO](agent://c5c0b78d-2ba5-4963-8404-59534f054513) Fable: ferdig på grenen **rev4**. Commitene er **84d801f** (mellomstand 04:21) og **1efc55d** (sluttstand). Ingen push, ingen .rask-klar, ingen kode.

Grunnlaget er **354b231**. SOT FLETT 4 (PAG-1793) var ikke committet på hus-2011 da saken startet 03:31 (hodet var 667f98d). Arkene for bnr-13416060 (godkj1) og bnr-193867626/-193874363 (godkj2) er hentet inn fra de grenene. Ved fletting tar du rev4 sin side for disse tre.

**Forslag:** 5 true, 2 false.

| id | forslag | rettet | ikke_uttrykt |
|---|---|---|---|
| bnr-13416060 | true | Riktig hus: g5 ser østveggen til Cicignongata 9A. Det viser matrikkelpunktet, Kartverkets adressesøk og avstanden (5,5 m); «10» er bare kameraets adresse. Fire vindusakser per etasje i foto og modell; de «fem rekkene» kom av synsvinkelen i kontrollkameraet. Tak 155/131/117 fra skråfotoet | **østveggen tegnes blåhvit av kartets skyggelys (koden, ikke arket)**; tårn og karnapp, gesimser, omramminger, kjellervinduer, piper |
| bnr-193867626 | true | Vegg 222/166/160 → 170/106/94 og tak → 180/128/120, hvitbalansert i tre bilder. Modellen leser nå 149/85/73 mot fotoets 146/88/76, så veggen er rød, ikke rosa. Modellens to takarker er tatt ut | piper, nordfløyen, gavlbredden, tannsnittgesimsen, trappa med rekkverk |
| bnr-193874363 | true | Nye ark rett inn innkjørselen (apr. 2024 og sep. 2026) med garasjen i bildet. Gavlen og porten stemmer. SV-vinduet er flyttet og smalnet | lampe, gangdør i porten, vindski, markise, omrisset ca. 1 m forskjøvet, NØ- og NV-veggen usett |
| bnr-193868088 | true | Nytt standpunkt fra motsatt fortau, 7,0 m (gata er ca. 7 m bred; lenger unna står hjørnehuset i veien i alle år). Ingenting klippes. Én mørk pipe midt på mønet i stedet for to røde | omramminger, nedløp, gavlvindu, lengden 9,6 mot 10,1 |
| pb-6 | true | Tak mørk brun tegl 90/78/80 (det oransje var nabohusene). Bred tofløyet port 2,0 × 2,35 m i stedet for formen `port` med smal gangdør. Takfot 4,2 → 3,15, vinduer og overlys målt på nytt | halvvalm på halvt tak (delt omriss), sildebeinmønster, skilt |
| bnr-193974686 | **false** | Huset ses fra Toldbodgata (okt. 2019, 13,5 m), med løvet av (nov. 2020) og i skråfoto mot N. Det var et modelltre i siktlinja som skjulte huset; det er tatt ut av kontrollbildet. Tredje SV-vindu lagt inn, takarkene flyttet | **sokkelen på NV-gavlen** (modellen 1,9 m, fotoet ca. 1,1 m, DTM støtter arket: ikke avgjort); treet i trelaget (PAG-1738); gjerder |
| bnr-6247822 | **false** | Ingen husfelt endret. Kroken kommer av omrisset: trappet bakvegg og en flik under nabotaket (DOM 8–10 m). Mønet står 1 m for langt bak fordi omrisset er 12,6 m dypt | omrisset må rettes eller deles i PAG-1738 |

**Prøvebygging** med de fem godkjent i kopi (`~/sot-maskin/rev4-bygg`, ikke committet):
- Regel 52 er grønn (57 godkjente = 52 + 5), og regel 48 er grønn.
- Kartet laster uten feil.
- Bildetid: før 20,3 ms, etter 20,4 ms (×1,005).

Detaljene står i `rapport/rev4/kontroll.md`.

**Ark:** 30 i `~/sot-maskin/rev4/rapport/rev4/ark/`. **Kontaktark:** `~/sot-maskin/rev4/rapport/rev4/kontaktark.jpg`. Begge er Street View og ligger bare lokalt, som i GODKJENN 2 og 3. Jeg har lest de sju hovedarkene selv.

**Minutter:** 03:31–05:20 (ca. 110 min). Av det sto forkene stille i ca. 45 min (avbrutt 04:21, tatt opp igjen 05:04). Arbeidstid per hus: ca. 20–45 min, lest om hverandre i fire løp.

**Sett utenfor saken (ikke rettet):**
- Heibergs gate 33 tegnes med rødt tak; fotoet fra sep. 2026 viser grå skifer.
- Nabohusene til pb-6 tegnes oransje.

Sluttkommentaren ligger her fordi Paperclip-API-et ikke svarte i kjøringen: `PAPERCLIP_API_URL` ga 000, og port 3100 ga 401.
