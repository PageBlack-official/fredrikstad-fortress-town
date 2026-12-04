# PAG-1795 GODKJENN 4: kontroll før sluttkommentar

Gren godkj4 fra 667f98d (hus-2011), worktree ~/sot-maskin/godkj4. Prøvebyggingen er gjort på samme maskin i samme kjøring 23.11 (ca. 04:38–04:43) og er ikke committet. De fem arkene med forslag true ble satt til ja i en kopi (`godkj4-verktoy/ja.py on`), og så ble `bygg.py enkel` og `server` kjørt. Etterpå ble arkene gjenopprettet (`ja.py off`), `ut/` satt tilbake med checkout og regelrapportene (41, 48, 52) satt tilbake.

Forslag true (5): bnr-193867863 bnr-16290424 bnr-193868002 bnr-193870236 bnr-193867820
Forslag false (10): bnr-193868282 bnr-13414904 bnr-193868207 bnr-193972314 bnr-193868096 bnr-193867944 bnr-193972136 bnr-193971970 bnr-193867928 bnr-193972411

## Regel 52 (husark tegnet), prøvebygging

`OK 52_husark_tegnet (husregisteret: 351 hus, 57 med godkjent husark, 0 tegner utfylling)`: 52 godkjente på 667f98d og 5 nye.

    OK bnr-16290424 Voldportgaten 72, sidebygning («Bakgårn»): alle 5 elementer, farger, sokkel, bånd og takform tegnet
    OK bnr-193867820 Raadhusgaten 13: alle 10 elementer, farger, sokkel, bånd og takform tegnet
    OK bnr-193867863 Torvgata 64: alle 21 elementer, farger, sokkel, bånd og takform tegnet
    OK bnr-193868002 Færgeportgata 83, hjørnet mot Rådhusgata: alle 12 elementer, farger, sokkel, bånd og takform tegnet
    OK bnr-193870236 Voldgata 3, hovedbygning: alle 14 elementer, farger, sokkel, bånd og takform tegnet

## Andre vakter i samme prøvebygging
- 48 (vinduer ikke oppå hverandre): OK, 0 overlapp over 5 % i 2720 vinduer.
- dom_sjekk: DOM OPPFYLT, Del A urørt.
- last-test (ut/enkel): lastet true, ingen feil.
- 41 (sokkel skjuler ikke): FEIL bare på bnr-193870317 (Provianthuset, «vindu/dør i sokkelen står 14,38 m fra veggen»). Den er arvet fra PAG-1758 (samme i GODKJENN 3), og huset er ikke rørt.
- `test_legg.py` på alle 15 ark: 15 av 15 går gjennom `legg_paa_husark` med ja i minnet (usette ark med dummyfasade). bnr-16290424 og bnr-193971970 stoppet før saken: de manglet pult med `hoy_side`.

## Bildetid i bevegelse (dra)
`PW_GPU=1 PROVER=dra RUNDER=1 node verktoy/ytelse_maal.mjs`, 4096×1854, før (667f98d, detached worktree godkj4-foer) og etter (5 ark ja) kjørt vekselvis. Trinn 1 i alle runder.

| runde | før (667f98d) | etter (5 ark ja) |
|---|---|---|
| 1 | 20,7 ms | 20,5 ms |
| 2 | 20,3 ms | 20,5 ms |
| 3 | 20,5 ms | 20,4 ms |
| median | 20,5 ms | 20,5 ms |

Etter / før = 1,00, under kravet på ≤ 1,05. Rådata: ~/sot-maskin/godkj4-verktoy/ytelse/foer1–3.json og etter1–3.json.

## Arkene
- `rapport/godkj4/ark/<id>-<n>-<vender>-<del>.jpg` (54 ark, 1600 px). n = 1 er det beste vinkelrette arket der huset fyller bildet. Hvert ark viser foto | modell fra samme ståsted, retning, pitch og synsvinkel (øye 2,5), og under det modellen med kameraet 7 m bak langs blikket, fordi nærplanet klipper vegger nærmere enn ca. 2–6 m. Modellen er tegnet med husarket godkjent i en kopi, også for forslag false. bnr-193972136 og bnr-193972411 har ingen lest fasade; arkene deres viser kartet slik det tegnes nå, og at huset er skjult.
- Kontrollbildene: alle panoramaer 2019+ i sv_tid og sv_lager (uten sv_borte), 6–40 m fra veggen, høyst 50° fra normalen, med fri sikt mot modellens omriss. Kalkylens «idag» er tatt med i tillegg (`godkj4-verktoy/kk4.py`): 106 vannrette bilder, og ett svart (CIHM0ogKEICAgIDu-OuqxgE ved Sindinggården, std 9).
- Fire av de fem med forslag true har ingen panorama 2019+ lenger enn 5,4–7,1 m fra veggen på minst én gatefasade (Torvgata 64, Voldgata 3, Raadhusgaten 13 og Færgeportgata 83 mot NØ). Der er øvre modellpanel klippet av nærplanet, og bak-panelet viser huset. Det står i grunnen på hvert ark.
- `rapport/godkj4/kontaktark.jpg`: alle 54 ark smått, med id og forslag under hvert.
- Street View-bilder committes ikke (husregelen). Jpg-filene ligger bare lokalt og står i `.git/info/exclude`. Bare denne fila committes fra rapport/godkj4.
