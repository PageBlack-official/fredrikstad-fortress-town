# GEOMETRI 10 (PAG-1987): felles regler for løpene F1–F6

Du er et løp i Studios kjøring. Hovedløpet eier commit, /rask, regler i rask-samlet og Paperclip. Du gjør bare data for dine hus.

## Les først
0. `~/sot-maskin/vinduer-2411/rapport/geometri8/kontroll.md` («Hvorfor 0») og F1–F6.md der.
1. `~/.paperclip/instances/default/companies/3a8fde13-e669-442b-97af-b072fbacf822/agents/0022ee1d-ec76-481f-bcec-2ea2ff5ccf7a/instructions/GAMLEBYEN.md`: les toppen (linje 1–80) og avsnittene fra «Lært 27.11 i PAG-1970» til slutten (ca. linje 1081–1207). Det er verktøyene, feltene og feilene som ikke skal gjentas.
2. `~/sot-maskin/vinduer-2411/rapport/geometri7/kontroll.md` og løpsrapporten for dine hus fra forrige runde: `rapport/geometri7/F1.md`–`F5.md`.
3. Husarket ditt: `~/sot-maskin/vinduer-2411/kilder/husark/<id>.json`, særlig `merknad`, `ikke_uttrykt`, `felt_kilder.vegger_ikke_sett`.

## NYTT I GEOMETRI 9 (koden i aca531b0, se commit-meldingen)
- `fasader[].vegg` + `vegg_kilde` (valgfritt `vegg_u` [u0,u1], `vegg_z0`, `vegg_monster: "tegl"`): veggfarge per fasade (flate fra sokkelen til taket, under fasadens egne felt). `deler[].vegg` fantes fra før.
- `fasader[].baand` + `baand_kilde` (dict / liste / [] = intet bånd på fasaden; valgfritt `baand_u`), `deler[].baand` (dict / liste / "hus") + `deler[].felt_kilder.baand`.
- Ett kamera: lag `rapport/geometri9/kam/<id>-<del>-punkter.json` ({id, del, start {lat,lon,heading,pitch,fov fra hent-json}, punkter [{X,Y,Z (over husets fot), px, py, hva}]}, minst 5–6 punkter spredt i bildet, gjerne også utenfor huset) og kjør `python3 verktoy/kamfit.py <punkter.json> --ut rapport/geometri9/kam/<id>-<del>.json` (prøv `--fov-fri` hvis fov er tvilsom). kontroll.py/arkC.sh bruker fila automatisk og tegner punktene (grønt målt, rødt modell) og rms i modellbildet. Bruk et vannrett lesebilde (pitch ≤ 88,5).
- `ark`-elementer: `takfarge` og `farge` (arkens tak og front).
- kontroll.py melder «MANGLER <id> <del>» når lesebildet mangler.

## NY DØR: 12 nye digitaltmuseum-foto
`~/sot-maskin/vinduer-2411/rapport/geometri8/digitaltmuseum/` + `LESMEG.md` (12 bilder fra Fable 28.11). De 17 eldre ligger i `rapport/geometri7/digitaltmuseum/`.

## (gammel tekst) digitaltmuseum-foto lokalt
`~/sot-maskin/vinduer-2411/rapport/geometri7/digitaltmuseum/` (17 jpg, 1200 px) + `LESMEG.md` (tittel per bilde, hvilket hus det kan gjelde; Fable har GJETTET ut fra tittel). **Åpne hvert bilde for dine hus med Read** og se selv hva det viser. Gamle foto = mål, konstruksjon, åpninger, pipe, takark. Farge: foto i dag vinner, aldri det gamle fotoet. Kilde i husarket: `digitaltmuseum:<objekt-id>` (objekt-id = tallet først i filnavnet). Datering er ikke lest; skriv «udatert» hvis du ikke vet. Mål fra et gammelt foto bare når skriptet kan måle (homografi/hom.py, u_fra_px.py mot kjente vinduer); ellers bruk det til å avgjøre ja/nei-spørsmål (finnes pipa her, er det ett eller to vinduer, én eller to takarker) og skriv det.
Trenger du flere søk: skriv søkeordene i `rapport/geometri9/digitaltmuseum-sok-F<n>.md`. Ikke åpne nettleser.

## Steder
- Data: bare `~/sot-maskin/vinduer-2411/kilder/husark/<id>.json` for dine hus (og `husregister`-filene kjeden skriver for dem). Ikke rør datalag.py, src/, regler/, verktoy/, data/. Finner du en kodefeil eller et kodehull, skriv det i rapporten, ikke rett det.
- Lag kopi av hvert husark før du endrer: `~/sot-maskin/geometri10-verktoy/F<n>/<id>-foer.json`.
- Byggetre: `~/sot-maskin/geometri9-bygg` (delt, låst av `arkC.sh`, står på 17610b64). Ark foto | modell: `GODKJ="<dine id>" sh ~/sot-maskin/geometri9-verktoy/arkC.sh <id>:<nr>:<del> …` (godkjenner bare dine hus i kopien). Les bare egne bilder.
- Verktøy: `~/sot-maskin/geometri9-verktoy/` (kopi av geometri7-verktoy: kontroll.py med KAM, skjul.py, u_fra_px.py, hom.py, dorer8.py, skraa_ark.py, usett_ark.py; kamfit i `~/sot-maskin/geometri2-verktoy/`). Lag din egen undermappe `F<n>/`. Forrige rundes arbeidsfiler ligger i `~/sot-maskin/geometri7-verktoy/F1…F5, R1, R2`.
- Fargeverktøyet: se GAMLEBYEN («farge3.sh», «Farge mot godkjent nabo i samme skråfoto», fargevakta). Finn det i `~/sot-maskin/*-verktoy/` (grep farge3).
- `UT=<egen fil> python3 dorer8.py …` (ellers skriver den over dorer8.json). PATH: `export PATH=$HOME/sot-maskin/py/bin:$PATH`.
- Lesebilder: `rapport/geometri7-sv/sv/`. Nye: `sh ~/sot-maskin/geometri9-verktoy/hent.sh f<n><x> <skuddfil>`.
- Skråfoto 2024: `~/sot-maskin/geometri6-verktoy/skraa/`, `~/sot-maskin/geometri7-verktoy/F4/skraa`, `F5/skraa` (`<id>-2024-<N|E|S|W>.png`). Mangler de: `~/sot-maskin/dorer3-verktoy/urbex.mjs`.
- Geometri på et ugodkjent hus: `python3 verktoy/omriss_dom.py <id> --skriv` (BARE hus med `geometri_kutt`), så `python3 verktoy/husregister_ark.py --tegning <id>` to ganger; andre gang skal være «uendret».
- Ark: `~/sot-maskin/vinduer-2411/rapport/geometri10/ark/` — per hus minst ett ark **før | etter** (`<id>-foer-etter*.jpg`, fe.sh/fe_ark.py) og ett **foto | modell** (kontroll.py/arkC.sh). Rapport: `rapport/geometri10/F<n>.md`.
- Disken: kjør `df -m /System/Volumes/Data` før hver bygging; under 4000 MB ledig = stopp og skriv det. Ikke lag nye worktrees, ikke kopier kilder/. Slett egne store mellomfiler.

## Regler for husene
- DOM Vegar 26.11: geometri er deterministisk. Skript måler, du gjetter ikke. Kilde per felt. Det som ikke kan avgjøres: skriv hvorfor.
- Usett fasade: prøv ALLE dører: dorer8 (alle panoramaår og standpunkter, fri_n med voll og gjerder), gårdsrom, skråfoto 2024 alle fire retninger (åpne dem på nytt), ortofoto, DOM−DTM, kvartaltegning, SEFRAK, Askeladden/kulturminnesøk, digitaltmuseum (lokale bilder + søkeord-fil). Skriv per fasade hvilke dører som er prøvd og hva de ga, i `felt_kilder.vegger_ikke_sett` (prefiks «GEOMETRI 10 (PAG-1987):») og i F<n>.md.
- Usett etter alle dører: tegnet nøkternt etter nabohus/tegning, `godkjent.ja: false`, grunn i arket.
- `godkjent.ja: true` (av «Studio (PAG-1986)», dato 2026-11-28) bare når geometrien er rettet etter verktøyet OG alt som er sett stemmer i arket foto | modell. Et godkjent ark med usett fasade er lov (Rådhusgt. 16), men da må fasaden stå som «ikke sett» med dørene i felt_kilder. Ved tvil: ikke godkjent, og skriv hvorfor. Målet for saken er minst 5 godkjente hus totalt; godkjenn det som faktisk stemmer, ikke mer.
- Prøv et godkjent hus i kopi: legg_paa_husark og bygging må gå gjennom (arkC.sh melder «IKKE godkjent i kopien» ellers).
- De 112 godkjente husene skal være uendret (unntatt bnr-13416060 hvis F5 viser ekte feil med ark).
- Les arkets egne merknader og `ikke_uttrykt` før du lager noe. Fjern punkter fra `ikke_uttrykt` som nå er uttrykt.
- Ingen commit, ingen /rask, ingen Paperclip-kall, ingen nettleser. Ikke rør rask-samlet. Stopp egne prosesser når du er ferdig.
- Tid: høyst ca. 50 min. Er du ikke ferdig, skriv hvor du stoppet.

## Svar til hovedløpet (kort)
Per hus: hva som er endret (felt + kilde), hvilke digitaltmuseum-bilder du åpnet og hva de viste, godkjent ja/nei + grunn, dører prøvd per usett fasade og hva de ga, arkfilene, og kodefeil du fant.

## NYTT I GEOMETRI 10 (koden i cad052c6, del A)
- Kodefeilen i `tak_enkel._halvplan` er rettet: valm med `ender` langt fra origo gir ikke lenger flat bakre takflate (Bings gate 22).
- `hus.takform.skjev_ende: true`: valm-/halvvalmplanet legges langs en endevegg som står > 1,5° skjevt på mønet (Prestegården). Uten feltet som før.
- `hus.takform.dybde` (enden i `takform.ende`) eller `hus.takform.ender[].dybde`: meter langs mønet fra endeveggen til valmtoppen, MÅLT i DOM − DTM (skript, ikke øyemål). Krever `felt_kilder.valm_dybde`. Med skjev_ende regnes dybden fra veggen langs mønet. Test i minnet: `python3 ~/sot-maskin/geometri10-verktoy/taktest.py <id> [--ark kopi.json] [--png bilde.png]` (skriver flatene med høyder over bakken og gavlene).
- `fasader[].lest_u: []` = sett, ikke målt: fasaden kan ha `vegg` + `vegg_kilde` (og listverk/bånd) med `elementer: []`; modellens elementer på veggen står (behold_ulest må være satt i arket).
- Byggetreet `~/sot-maskin/geometri9-bygg` står på cad052c6. Bruk `~/sot-maskin/geometri9-verktoy/arkC.sh` som før (GODKJ="<dine id>"), men skriv arkene til `rapport/geometri10/ark/` (kopier dem dit fra der kontroll.py legger dem, eller sett utmappa hvis skriptet tar det). Kamerafiler fra GEOMETRI 9 ligger i `rapport/geometri9/kam/` og brukes av kontroll.py.
- Kopier før endring: `~/sot-maskin/geometri10-verktoy/F<n>/<id>-foer.json`.
- Prefiks i felt_kilder/vegger_ikke_sett: «GEOMETRI 10 (PAG-1987):». Godkjent av «Studio (PAG-1987)», dato 2026-11-28.
- Ikke nye bildesøk for uthus/bakgårder. Ikke be Vegar om bilder.
