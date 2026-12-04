# GEOMETRI 2 (PAG-1974): deler[].bunn, hus.takform-kravet, to kropper

Grunnlag: vinduer-2411 = rask-samlet 2db6272b. Arkene ligger i `rapport/geometri2/ark/`. Street View-bildene committes ikke.

## Kodeendring
- `deler[].bunn` (datalag.husark_deler + src/07): valgfritt, m over husets fot. Delen tegnes fra fot + bunn til takfoten, uten grunnmur, og undersiden får veggfargen. Uten feltet tegnes delen som før. bunn må ligge mellom 0 og takfoten − 0,2, ellers stopper arket.
- `ut` på en åpning i en fasade (datalag.legg_paa_husark, samme i regel 52): åpningen står ut fra veggen. Vinduet i karnappens front følger da delen (husark_deler tar åpninger som står på delens vegg). Uten feltet er alt som før.
- Ingen andre hus berøres: diffhus mot før viser bare bnr-13416559 og den nye delen bnr-13416559~1.

## Husene
| id | hus | godkjent | grunn |
|---|---|---|---|
| bnr-13416559 | Ove Ramms gate 10 | ja | Karnappen er tegnet som deler[] (bunn 1,2, takfot 3,1, pult til 3,5, 2,4 × 0,5 m, vinduet ut 0,515 i fronten). Midten ble flyttet fra u 3,79 til 4,10: vinduet var lest i veggplanet, men står 0,5 m ut og ses 31° skrått. Ark 2-q2g-fit: kameraet er tilpasset fem hjørner (1,9 m fra Googles posisjon, rest ≤ 11 px), og vestgavlen, karnappen og vinduene stemmer. Ark 1-q1g: Googles kamera treffer utsnittet (hjørnene innen 6 px vannrett), og vinduene stemmer. Utenfor arket: gressvollen, stakittet og hekken. Hovedtaket var blågrønt og er satt 82/84/90. N-langsida beholder modellens elementer (behold_ulest) gjennom `utfylling-v39.json` godkjent_ulest, bare linja for dette huset. |
| bnr-193870201 | Voldgaten 1 (saken skrev bnr-193868363, som er Binggården) | nei | Stopper ikke byggingen lenger: `hus.takform` valm er tatt fra arkets egen `felt_kilder.takform` (Street View v4/v4c, DOM). Kopien går gjennom. Omrisset slår fortsatt sammen hovedhuset og det rødbrune huset i to etasjer. omriss_dom ser dem som én kropp på 243 m², så geometri_dom_tegning har ingen del å skrive. Bare skuret er delt. |
| bnr-193868479 | uthus I, Torvgaten 60 A | nei, ingen endring | Kildene er uenige om takformen. DOM 2015 − DTM tvers over begge kroppene (1 m-ruter, s langs uthuset): én skrå flate med toppen ca. 1 m fra NV-veggen og fall mot SØ (planfit pult, rms 0,27/0,31). Ingen topp midt i kroppen. q0i viser bare SØ-sida, der pult og saltak ser like ut, og skråfoto 2024 avgjør ikke ved denne oppløsningen. Saltak på begge ville vært gjetting. Det trengs et bilde av NV-sida eller av gavlene (for eksempel Vegars eget), eller en avgjørelse fra CEO. Trelaget er ikke rørt. |
| bnr-193971210 | Kommisjonsgårdens uthus | ikke med | deler[] trenger ingen kode, men det finnes ingen kilde for delingen: omriss_dom finner én takkropp (form uavgjort, rms 0,62), så en fløydeling måtte vært tegnet for hånd. |

## Regler (samme kjøring, vinduer-2411)
- Før: dom_sjekk OPPFYLT, 44/48/52 OK.
- Etter første forsøk: 44 FEIL (N-langsida blank) og 52 FEIL (vinduet med `ut`).
- Etter én retterunde: dom_sjekk OPPFYLT og 44/48/52 OK.

Bildetid dra (PW_GPU, RUNDER=5): 24,1–24,3 ms før og 24,1–24,2 ms etter.
