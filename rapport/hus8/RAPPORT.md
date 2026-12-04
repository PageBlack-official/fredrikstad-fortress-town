# HUS 8 (PAG-1744): 15 husark, bare data

Studio, 22.11.2026, gren `hus8` fra `hus-2011` (cc39f8b). Alle ark har `godkjent.ja: false`. Ingen kode er endret, og ingenting er pushet.

## Fremgangsmåte
1. `verktoy/husark_bilde.py` på de 15 husene. For 5 fasader valgte verktøyet bilder fra 2010, og for 14 fant det ingen panorama.
2. Kalkylens beste panorama per fasade (`rapport/hus2/kalkyle.json`, «idag» og «noen», fra `kilder/gate/sv_tid.json`: alle år og nabogater) ble lagt til som ekstra skudd `k<vegg>` og `k<vegg>n` i `kilder/husark/skudd/<id>.json`. Det ga 37 skudd i tillegg. Skriptet er `~/sot-maskin/hus8-verktoy/ekstra.py`.
3. 60 lesebilder hentet med `sv_hent.mjs` (`rapport/hus/sv/`, gitignorert). Ingen var svarte eller tomme (standardavvik ≥ 48).
4. Rutenett med omrisset tegnet inn i alle bildene (`rut.py`) før måling. Mål tatt med `boks.py` (husark_maal) og farger med `farge.py`.
5. SEFRAK-postene for hvert hus ligger i `kilder/arkiv/<id>/sefrak.json` (14 av 15; pb-5 har ingen post).
6. Gamle foto og Vegars bilder ble søkt etter av en egen agent, uten treff (se nedenfor).

## Kilder som ble prøvd for alle 15
- **Street View:** husark_bilde-valget og kalkylens beste panorama per fasade, alle år, også nov. 2018 og nov. 2020 (løv av).
- **SEFRAK:** api.ra.no, 22.11.
- **Kvartaltegningene og modellens kildefelt.**
- **Askeladden og lokalhistoriewiki:** `kilder/dok`.
- **Dropbox og lokal disk:** EXIF-GPS i 58 812 + 41 192 bildefiler. Bare 6 lå innen 60 m fra et av husene, og ingen viser huset. Kundebildene fra Gamlebyen og Visit Fredrikstad har nesten aldri GPS. Spotlight-indeksen dekker ikke Dropbox.
- **digitaltmuseum:** Demo-nøkkelen til API-et virker ikke lenger, så søket gikk via nettsøk på adressene. Ingen treff viser husene.

**Ikke prøvd:** skråfoto og DTM. Takformen er lest fra SEFRAK og fra gavlene i bildene. Høydene er målt mot bakken ved veggen i bildet.

## Funn som gjelder flere hus
- **Terrenget er flatt i modellen.** Ove Ramms gate 10 står på en terrasse ca. 1,95 m over gata. Ved Smedjegata 91 (−0,6), pb-5 (+0,9), Voldportgata 70 (+0,26) og Torvgata 57 (+0,36) ligger bakken ved veggen også et annet sted enn i modellen. Høydene er målt fra bakken ved veggen.
- **Vidvinkel nær veggen** (Kirkegata 28 A, Voldportgata 71, Skolebygningen): breddene i planet vokser med vinkelen. Plassering og høyde er brukt. Breddene er tatt fra vinduet nærmest kameraet eller fra forholdet bredde/høyde, og det står i `usikker`.
- **SEFRAK og bildet er uenige** om takform eller materiale i tre hus:
  - Bings gate 15: SEFRAK sier pulttak, bildet viser saltak.
  - Voldportgata 70: SEFRAK sier metallplater, bildet viser trepanel.
  - Torvgata 57: SEFRAK sier pusset slaggstein, bildet viser blank tegl.

  Arket setter ikke `takform` på noen av dem.
- **Hindre som mangler i modellen:** teglmuren med port mot Kirkegata foran pb-5. Omrisset til Kirkegata 32A overlapper Feiergårdens uthus i bildet.
- **Elementtypen `butikk` finnes ikke i `VINDU_TYPE`.** Kirkegata 28 A ble rettet til `sprosser`.

## HUS 8b (PAG-1747): skråfoto og DTM, 22.11

Én runde til, bare data, på feltene som sto som ukjent eller som modellens verdi. 13 av 15 ark er endret (én commit per hus). Kullboden (bnr-193867405) og Kirkegata 28 A (bnr-193868339) er ikke endret.

### Kildene
- **DOM og DTM:** Kartverket NHM, 1 m (`rapport/hoyder/kilder/dom1_25832.tif` og `dtm1_25832.tif`, CC BY 4.0). Forskyvningen fra `rapport/hoyder/tall.json` er brukt. Tverrprofil inn fra hver vegg: median DOM per 0,5 m, bakken som median DTM 0,5–2,5 m utenfor veggen, og cellen oppgitt som UTM32 E/N for pikselsenteret. Skriptene ligger i `~/sot-maskin/hus8b-verktoy/` (`dom_tak.py`, `tvers.py`, `prof.py`, `bilde.py`), ikke i repoet.
- **Skråfoto:** Fredrikstad kommunes kommunekart har knappen «Skråbilder» (Blom/Terratec Urbex, årgangene 2006–2024). Den er åpen uten innlogging, med nøkkelen som står i kartets konfigurasjon (`portal/sharing/rest/content/items/879a211c9004498d9ae5d2eb42d5b3bb/data`, widget_67). Alle 15 husene er hentet fra fire retninger, 2024-årgangen (bilder fra 02.05.2024, noen W-bilder 10.05.2024). Viseren gir dato, men ikke bilde-ID. Bildene ligger lokalt i `~/sot-maskin/hus8b-verktoy/skraa/2024` og er ikke committet, fordi lisensen ikke er avklart.
- **Kontroll:** Der Street View hadde målt takfoten, gir DOM samme verdi innenfor 0,1 m: Cicignongata 7 (3,11 mot 3,1), Bings gate 15 (3,80 mot 3,85), Ove Ramms gate 10 (6,35 mot 6,3), Ove Ramms gate 9 (6,2 mot 6,3) og Torvgata 67 (4,8 mot 4,7).

### Funn som gjelder koden (PAG-1738)
- **Pulttak tegnes feil vei** for pb-5 og Voldportgata 70. `tak_enkel` velger selv hvilken side som er høy, og arket kan ikke styre det. Den målte høye veggen står i `hus.takform.hoy_side`. Torvgata 67 blir riktig.
- **Mansard:** Arkene for Smedjegata 91 og Voldportgata 71 har `takform: knekk` og `hus.knekk` med målt knekk. `legg_paa_husark` tegner likevel vanlig saltak: `knekk` finnes ikke i `tak_enkel.FORMER`, og `knekktak()` kjøres i `hoyden_styrer` før arket legges på.
- **Valm uten endefasade:** Ove Ramms gate 10 har helvalm i skråfoto og DOM, ikke halvvalm som SEFRAK sier. Skolebygningen har helvalm på hovedtaket. Ingen av dem har en målt endefasade, så `takform` er ikke satt (`_husark_tak` krever `ende`).
- **L-hus:** Arket har én takkropp. På Bings gate 15 gjelder takform og møne den lave delen langs gata, og østfløyens eget saltak står i `ikke_uttrykt`.

### Fortsatt ukjent
- **Gavler og gårdsvegger** som skråfotoet viser, er beskrevet i `dokumentasjon`, men ikke målt. Skråbildene er ikke kalibrert for u og z, og Urbex-målereglene ble ikke tatt i bruk.
- **Kirkegata 32A:** takformen kan ikke leses. Taket er lavt, og huset er bare 2–3 piksler bredt.
