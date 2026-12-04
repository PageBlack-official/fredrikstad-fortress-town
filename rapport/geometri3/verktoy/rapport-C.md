# Løp C (GEOMETRI 3, PAG-1976): Voldgt. 11, Færgeportgt. 85, Raadhusgt. 18

Start 21:46, slutt 22:20 (`date`). 0 av 3 godkjent. Kopier av arkene før løpet: `C/<id>.foer.json`. Ark: `rapport/geometri3/ark/<id>-*.jpg`, `<id>-foer-etter.jpg`, `<id>-dom.jpg`.

## bnr-193867952 Voldgt. 11 (21:46–21:53)
- **Verktøyet endret** (`geometri_kutt`, `omriss_dom --skriv`):
  - Vinkelhuset er delt langs diagonalen ytterhjørne–innerhjørne: fra midten av den avskårne hjørneveggen 161° (183,0/57,42) til innerhjørnet (177,71/70,12). Linja er tatt fra omrisset, etter regelen fra Færgeportgt. 83.
  - SV-fløya er del 1 (130,6 m²). DOM målte den selv: takfot 6,72, møne 10,86, sal (to plan rms 0,67 mot ett plan 1,19). Takfoten er den samme som v2b-målingen i pb-59 (6,7).
  - Hovedfløya har `hus.takform` sal, `mone_langs: langside`. Delen har sal langs «langvegg mot Voldportgaten».
  - Kilde: skråfoto 2024. Mot N viser det det valmede ytterhjørnet, mot E gavlen med hvite vindskier på NV-enden mot gården, og NØ-enden står inntil naboen bnr-6247822.
  - `felt.takform`: klasse foto.
- **pb-59-fasaden** (14 vinduer, HUS 16) er kopiert inn som fasade «langvegg mot Voldportgaten». venstre/hoyre er kanten (166,93/63,17)–(181,38/56,85), og `kilde_ark: pb-59`. pb-59-arket er ikke rørt. Der må bare stå at fasaden er flyttet, eller arket kan stå som utgått, som nå.
- **Prøvd godkjent i kopi:** legg_paa_husark er OK (hovedkropp h 7,0, del ~1 h 6,7, begge sal). Ark u0 (mai 2024) viser fløyene og hjørnet, og SV-veggens vindusrader stemmer i rekkefølge.
- **Ikke godkjent:**
  - Seks kobberarker mot Voldgaten og ca. fem mot Voldportgaten (u0, skråfoto mot N og W) står ikke i arket. `hus.takarker` + `deler[].takarker` må måles.
  - Inngangsdøra står midt i den avskårne hjørneveggen, og den veggen deles nå av diagonalen.
- **Tegningen er IKKE skrevet:** `husregister_ark.py --tegning` stopper med IndexError (se VERKTØY MANGLER). Kartet for huset er derfor uendret. FØR = ETTER i `bnr-193867952-foer-etter.jpg`.
- **Usett:** NV-gavlen 299° på delen og gårdsveggene står som før (`vegger_ikke_sett`).

## bnr-193868029 Færgeportgata 85 (21:53–21:56)
- **Målt** med `C/rute.py` (DOM−DTM 1 m i husets ramme: u langs gavlen fra Ø-hjørnet, v langs Voldgata):
  - Hovedkroppen er u 0–10,7 og v 0–8,5. Mønet ligger ved u ≈ 5 og er 7,1–7,4 langs hele v 1–8, altså gavl mot Færgeportgata.
  - Den lave kroppen er u 10,8–13,2 og v 5,5–8,8, med DOM 2,6–3,0.
  - Smuget bak porten er u 10,8–13,6 og v 0,5–5,7, med DOM 0–0,5: åpent.
  - Uthuset 665 begynner ved u 13,2. Det er der omrisset alt går (k2/k3).
  - **Grensa mot 665 stemmer altså med DOM. Ingenting i omrisset er naboens, så ingen bort-del.** DØRER 6 tolket k4 som uthusgavlen. k4 er NØ-veggen til den lave kroppen, 5 m inn mot smuget. Fra gata ses porten og uthusgavlen i gatelinja foran den.
- **Verktøyet endret:**
  - `geometri_kutt` langs hovedkroppens V-vegg k6: den lave kroppen er del 1, 6,8 m².
  - DOM i kuttet ga takfot 2,97. Takfot 3,0, møne 3,4 og sal (mønet langs (195,15/105,91)–(194,98/99,91)) kommer fra omriss_doms egen kroppsanalyse. Planfit i kuttet hadde for få ruter, og kilden er ført.
  - `hus.takform` sal, `mone_langs: langside`, `felt.takform` foto. Den gamle motsigelsen («ende uten gavl») var den lave kroppen.
  - Taket er 170/108/92 → 116/110/112. Skråfoto 2024 viste 114/112/103 mot S i sol og 93/102/99 mot E i skygge, og v0c 59/57/53. Fargen synes først ved godkjenning.
  - Tegningen er skrevet og idempotent (andre kall: «uendret»). Den nye tegningen har delen, takakse 1,49 og th 0,51 → 0,607.
  - Døra som tegningen hadde på k4 (z 1,1, h 2,2), er tatt av, fordi den står over delens takfot. Ingen fargeendring i tegningen (vegg 246/163/106 som før).
- **Ark:** `-1-v0h`, `-2-v6h`, `-3-q0d`, `-foer-etter`. ETTER mot S viser gavlen mot gata og den lave kroppen, slik skråfotoet gjør. FØR hadde valm mot gata.
- **Ikke godkjent:** porten «85» står i gatelinja mellom gavlhjørnet (u 10,7) og uthusets gavlhjørne (u 13,6), utenfor begge omrissene. deler[] kan ikke legge til en mur utenfor omrisset. I tillegg er SØ-langsida 9,46 i omrisset mot 8,2 i fotoet: naboens tak begynner ved v 8,5–9. Det er ikke kuttet, fordi det ville gitt hull. Begge står i `ikke_uttrykt`.

## bnr-193867987 Raadhusgaten 18 (21:56–22:06)
- **Takarken:** målt i skråfoto 2024 mot N, ca. 38 px/m langs fasaden, skalert mot krysspostvinduene u 10,42 og 12,85. Den står ved u 10,6–13,2 (midt 11,9, b 2,6) med tre vinduer.
  - Ført som frontispis (`form: ark`, vegg_h 1,3, reis 0,35, dyp 2,5), fordi `takarker` tegner en spiss på 1,4 m.
  - Tre `sprosser`-vinduer ved u 11,05 / 11,9 / 12,75, z 4,45, 0,62 × 0,85. Usikkerhet u ± 0,3 og z ± 0,2.
  - Prøvebygget (godkjent i kopi) tegner den (`-1-v6h`, nederste panel). Regel 52 er OK, og takarkvinduene går gjennom i_front i regel 44.
- **Ikke godkjent:**
  - Det åpne hjørnet under 2. etg. krever en hjørnebit med bunn ca. 2,6 (gatefasaden u 0–1,4, vestgavlen u 7,75–10,1), og innerveggene med døra er ikke lest.
  - Regel 44 er FEIL godkjent i kopi: vestgavlens `sprosser` u 1,64 z 5,5 står 0,4 m over halvvalmflaten. Vinduet stod i arket fra før.
- **Veggfargen er IKKE rettet:** 232/184/92 er Vegars (Street View 2026, «ikke endret uten Vegars ord»), og den er nyere enn fotoet fra mai 2024. Saken nevner ikke farge for dette huset. Vegar må avgjøre den.
- **NØ-veggen 29°** (DOM +1,30 utenfor) står i `ikke_uttrykt`: én vegg kan ikke flyttes ut.
- Tak_til_ark.py er ikke kjørt (gavl_til). Kartet er uendret (ugodkjent, ingen deler).

## VERKTØY MANGLER
1. **Feil i `verktoy/husregister_ark.py` ca. linje 118–119:** `elementer = [_kilde(v) …]` får ny verdi før `deler_el = {… _kilde(v) …}`. `_kilde` slår opp i den nye, kortere lista og gir IndexError når en del har vinduer (Voldgt. 11). Rettingen er å bytte rekkefølgen på de to linjene, så `deler_el` regnes først.
   - Prøvd i en midlertidig kopi med `--tørt`: «lest inn i 1 ark». Kopien er slettet; koden er urørt.
   - Etter rettingen: `husregister_ark.py --tegning bnr-193867952` (to ganger).
2. **geometri_kutt med polygon eller to linjer** (hjørnebit). Det trengs for det åpne hjørnet på Raadhusgt. 18 (del med `bunn`).
3. **En mur/port utenfor omrisset** (Færgeportgt. 85, porten «85» mellom 029 og 665).
4. **Takarker på deler målt fra skråfoto** (Voldgt. 11): formatet finnes (`deler[].takarker` med kant), men arkene er ikke målt.

Ingen commit. Endret: `kilder/husark/bnr-193867952.json`, `bnr-193868029.json`, `bnr-193867987.json`, og `kilder/husregister/omriss_dom.json` (av verktøyet). Hjelpeskript: `geometri3-verktoy/C/prof.py` og `rute.py`.
