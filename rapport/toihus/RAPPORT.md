# TØIHUSET: tre fløyer i tegl etter Vegars foto (PAG-1756, 22.11)

Arkene: `kilder/husark/pb-68.json` (nordfløya, museet), `kilder/husark/bnr-193870279.json` (østfløya, Atelier & Galleri) og `kilder/husark/pb-69.json` (sørfløya). Alle tre er godkjent etter oppdraget («Kun sten og slike vinduer/innganger»), med samme konstruksjon. Fotoene ligger i `kilder/arkiv/pb-69/` (foto 1 og 2) og `kilder/arkiv/pb-68/` (foto 3). Generatoren er `rapport/toihus/lag_ark.py`.

## Hvilken fløy fotoene viser
- **Foto 1 (langsida):** sørveggen på pb-69 mot vollen. Pipa, arken og takvinduene stemmer med SV v3c apr. 2010, og feltet med glassdøra med HUS 12s måling (u 17,9–22,0).
- **Foto 2 (porten og valmen):** den østre delen av samme vegg. Valmen til høyre er ytterhjørnet i sørøst. Porten står ved tegningens port (u 48,6).
- **Foto 3 (rampene):** vestgavlen på pb-68 mot elva, som vender 285°. Bakken ligger der 2,2 m under østenden (DTM). Vestgavlen på pb-69 (SV v2) har ingen ramper.

## Konstruksjonen (alle tre fløyene)
- **Vegg:** rød tegl 176/106/88, hvitbalansert. Murstein er tegnet i veggflaten og forsvinner på avstand.
- **Sokkel og gesims:** grå natursteinssokkel 0,5 m som går ned til bakken. Lys gesims (bånd 4,05–4,3).
- **Tak:** 122/110/100, forvitret, med røde flekker og mose. Taket er felles for hele omrisset og beholdt. Nordfløya har fått valm i begge ender (`hus.valm_ender`); før var det gavl.
- **Vinduer og innganger:** rundbuevinduer med rutenett nede og strålende sprosser i buen. Inngangene har pussede felt (hvite og blekgule), rundbuet glassdør, rundbuet plankeport og tettet rundbue.
- **Vestgavlen på pb-68:** lasteluker med panel, åpne skodder, ramper på stolper og små dører i sokkelen.
- **pb-69 mot vollen:** ark, to takvinduer og en pipe i rød tegl.
- **Vegger uten foto:** kvartaltegningens plassering med fotoets form.

## Nye former (ingen nye tegnekall)
- **I vindusnettet:** `rundbue_straaler` (bue 5), `port_rund` (14), `dor_rund` (15), `tettet_rund` (16), `skodde` (17, står ut som to plater) og `luke_rund` (18).
- **I husets nett:** `felt` (veggfelt 4 cm ut) og `rampe` (`b.ramper`).
- **Flagg i husmaterialet:** murstein og forvitret tak ligger som flagg i aSkygge (+2), ikke som egne materialer.
- **Fra arket:** `hus.takarker`, `takvinduer` og `piper`.
- Regel 52 kjenner alle formene.

## Kontroll
- **Ark foto | modell** fra Vegars tre ståsteder: `rapport/toihus/ark-vegar{1,2,3}.jpg`. Kameraene står i `standpunkter.json`, regnet fra fotoets sikte og avstand.
- **SV-ark for pb-69** (v2h vestgavlen, v3ch sørveggen, vannrett): `rapport/hus/ark/` (lokalt, ikke committet).
- **fargediff mot /rask (5a93e7e):** 3 hus endret, pb-68, bnr-193870279 og pb-69. Vegg 217/165/125 (pb-69: 184/98/78) → 176/106/88, tak 140/106/92 → 122/110/100. Ingen andre hus er endret.
- **Bildetid ved dra** (3 runder, 4096×1854): før 21,3 / 21,6 / 20,9 ms, etter 21,8 / 21,7 / 20,2 ms. Medianen gir ×1,02. Tegnekall 424 → 419.
- **Regler:**
  - Grønne: 52 (24 + 101 + 47 elementer), 48, 41, 51 og 37.
  - Like røde som før: 04 (9), 17 (3 brudd), 44 (2) og 03.

## Ikke uttrykt
- Gatelykta: kartet har ingen gatelykter som form.
- Snøfangere og mørke takrenner (foto 3). Det felles taket har ingen takfotkant å henge dem på uten ny geometri langs hele omrisset.
- Fire takarker mot gården og arken i vestvalmen på pb-69.
- Bakken ved rampene ligger ca. 0,6 m lavere i kartet enn fotoet viser (DTM og fot).
- Fotoene sier ikke hvor lange rampene er. Etter rettingen er de 9 m (før 6 m), slik at de går forbi fotoets underkant.

## Retting etter Fables mottakskontroll 22.11 15:00
1. **Glassdøra på pb-69 (foto 1)** går nå ned til sokkelen og fyller det hvite feltet nedover. Før: z 0,95 og h 2,7, så den leste som et vindu. Nå: z 0,5 og h 3,1, med toppen 0,45 m under feltets overkant som i fotoet. Døra mot Tøihusgaten på pb-68 («som i foto 1») har fått samme mål.
2. **Arken mot vollen** er et lite takoppbygg med kropp, eget saltak og et liggende vindu i front, med mørkt glass og hvit midtpost. Den hvite trekanten var en feil i cfeb86a: en kommentar slukte linja som legger til arkens kropp. Feilen gjaldt **alle takarker i byen**, og de har nå fått kroppen tilbake. Vinduet i fronten tegnes bare på arkenes egne ark (med farge).
3. **Rampene på pb-68** har et slett dekke med tynne, lave tverrlister (3,5 cm høye, 4,5 cm brede) i dekkets farge og uten kastskygge. De er 9 m lange i stedet for 6, så hellingen er slakere.
4. Snøfangere og takrenner står fortsatt som ikke uttrykt (se over).

Kontroll: fargediff mot /rask (cfeb86a) gir 0 hus med endret farge. Dataene er endret bare for pb-68, pb-69 og bnr-193870279 (bare teksten i ikke_uttrykt). Bildetid ved dra (3 runder, 4096×1854): før 20,8 / 20,7 / 20,2 ms, etter 20,5 / 20,3 / 20,0 ms (×0,98), tegnekall 419 → 419 (`ytelse-retting.json`). Regel 52 er grønn, og det samme er 48, 41 og 37. 04 står på 9 som før.

## Retting etter Fables mottak 2, 22.11 17:10
1. **Glassdøra på pb-69 (ark-vegar1)** tegnes nå som dør, ikke som vindu (egen gren for `dor_rund`, ant 15, i src/07). Den har to hvite fløyer fra sokkelen med to fyllinger nede, glass i 2 x 4 ruter per fløy over fyllingene og en bred midtfals mellom fløyene. Over dem står et losholt, og overlyset i buen er delt i tre felt som i fotoet. Terskelen ligger på sokkelen (z 0,5). Døra mot Tøihusgaten på pb-68 bruker samme form. Lasteluka (ant 18) tegnes som før.
2. **Rampene på pb-68 (ark-vegar3)** har et dekke av langsgående planker (14 cm, med 1,5 cm mørk fuge) i lys, grå-brun forvitret tre. Fargen er 150/140/128, før 120/112/104, og tonen varierer litt fra planke til planke. Tverrlistene er 3,5 cm høye og 4 cm brede og ligger bare på den øvre delen av rampa, som i fotoet. De er litt mørkere enn plankene og har ingen kastskygge.

Live hadde flyttet seg til cb1164f (Provianthuset, PAG-1758). Den er flettet inn uten konflikt (83e0b40).

**Kontroll mot live cb1164f:**
- **fargediff:** 0 av 348 hus har endret farge, og ingen er blitt grå.
- **Lastetest:** lastet, ingen feil.
- **Regler:** 52, 48 og 37 er grønne, og 04 er rød på 9 som før. 41 er rød på bnr-193870317 (Provianthuset, «vindu/dør i sokkelen står 14,38 m fra veggen»). Den er like rød på cb1164f alene, så den hører til PAG-1758 og ikke til denne rettingen.
- **Bildetid:** den er støyete, fordi kartet skifter oppløsningstrinn under målingen (`ytelse-mottak2*.json`). Derfor er tallene sammenlignet på samme trinn:

| Måling | Før (cb1164f) | Etter | Forhold |
|---|---|---|---|
| dra, trinn 2 | 20,1 / 20,8 ms | 19,8 ms | ×0,97 |
| dra, trinn 0 | 32,7 / 26,5 ms | 27,2 / 28,1 / 27,2 ms | ×0,92 mot medianen |
| pass, trinn 4 | 57,3 / 60,2 ms | 56,3 / 57,8 ms | ×0,97 |
| tegnekall | 419 | 419 | |

## Mottak 3 (Fable 23.11 09:26), Studio 23.11 11:35–12:20

1. **Kupelen med spir midt på mønet (ark-vegar1)** er ikke på Tøihuset. Det er tårnet på Gamlebyen kirke (bnr-193867529), 137 m bak Tøihuset i retning 17° fra Vegars ståsted. Kartet tegner kirken 1,6 ganger målt høyde (`kirke.visning.skala`, «landemerke: dramatisk, ikke korrekt», Vegar 30.10), så den stikker opp over mønet. I målt høyde (spiret 36,7 m over bakken etter kirke.ai, DOM 32 m) ligger toppen 14,4° over vannrett, og mønet på Tøihuset 15,7° (mønet 12,3 m over bakken i kartet og i DOM). Tårnet skjules da helt, som i fotoet. Arket viser begge fra samme ståsted. Tøihuset har ingenting å ta bort. Skalaen er Vegars avgjørelse og er ikke endret.
2. **Bakken foran langsiden.** Kartet har gress langs veggen (ga-1, ca. 6 m), Laboratoriegaten i grus (veibånd 16,5 m fra kommunekartet, den nordre delen dekket av gresset, synlig ca. 10,5 m) og gressbakken på vollen. Ortofoto 2024 ved x −67: gress til y −169, grus til −178,3 (9,3 m), gress sør for den. Avviket er ca. 1,5 m i nordkanten, så dataene er ikke endret. Sandflaten kom av kameraet: øye 2,6 m og 1,5° ned. Tilpasset fotoet (feltet rundt glassdøra og veikantene, rms 8 px) står telefonen ca. 2,5 m lenger bak, 1,2 m over bakken, med 70° synsvinkel og blikket 6,4° opp (`standpunkt-vegar1-mottak3.json`). Da blir veien en smal stripe som i fotoet. Hvitt nederst i modellbildet er kartets nærplan.
3. Ingen endring i kartet, så ingen ny publisering. /rask står på 9f88560 (Tøihuset fra 16e04ed er med).

## Mottak 4 (Fable 25.11 15:40), Studio 25.11 15:30–16:25

1. **Kupelen er kirketårnet:** godtatt av Fable. Skala 1,6 står, og ingenting er endret på Tøihuset.
2. **Bakken foran langsiden er nå grå asfalt, ikke sand/grus.** Kilden til sandfargen var dataene, ikke bare kameraet. Laboratoriegaten var grus tre steder: veibåndet i `landskap.veier` (fra en Street View-lesing 30.10), den håndmålte flaten fl-4 (ortofoto 2024) og to automatisk klassifiserte grusflater som lå som striper langs veikantene (fl-631 i nord og fl-627 i sør). Vegars foto viser grå asfalt med gress på begge sider. Ortofotoet viser bare et lyst dekke, og fotoet vinner farge. Hvitbalansert mot sokkelen er veien ca. 145/132/124.
   - Veibåndet er delt ved x −103 (vestenden av Tøihuset). Østdelen er `flate: asfalt` med `flate_lest` (kildene står der, så `bakke.py gater` lar den stå) og tegnes i kartets gategrå 128/124/120. Vestdelen står som grus, fordi fotoet ikke viser den.
   - fl-4 er delt likt. Vestdelen beholder id og grus, og østdelen er den nye flaten **fl-821** i asfalt (150/146/140), som er registrert i `id-register.txt`.
   - fl-627 og fl-631 er trukket ut av veikorridoren mellom x −103 og −10: 765 → 503 m² og 361 → 215 m². Kjøres `bakke.py overflater` på nytt, kommer stripene tilbake.
   - `bakke-maalt.json`: gater[7] er delt på samme måte, og prøvepunktet (−28,38, −179,88) er satt fra grus til asfalt etter fotoet (merknaden står i `_merknad`).
3. **Løvet på treet til høyre** er ikke rettet: kartet har ett løvbilde for hele byen.

Ark: `ark-vegar1.jpg` (foto | modell, samme ståsted som i mottak 3, `ark_mottak4.py`).

**Kontroll**
- Reglene ble kjørt med ortofoto og kommunekart lenket inn fra hus-2011.
  - Grønne: 31, 32, 42, 45, 46, 50, 52, 53, 54, 41 og 48.
  - 14 og 15 er like røde som før (14 har én id mer i registeret).
  - Regel 31 ble rød (88 %) før delingen ved x −103. Prøvepunktet vest for Tøihuset (−157,88, −162,62) er dømt som grus, og der står grusen nå. Etter delingen er 31 på 96 %.
  - Regel 32: 126 av 128 (98,4 %). Vestdelen av båndet måles nå alene til 17,8 m mot 16,5 m.
- Bildetid ved dra (3 runder, 4096×1854): før 19,4 / 20,1 / 20,4 ms, etter 20,1 / 20,1 / 19,1 ms (×1,00). Det er ingen nye materialer, fordi asfalt og gategrå fantes fra før.
- Husfarger er ikke rørt, siden bare bakken er endret.
