# Løp A (PAG-1976 GEOMETRI 3): Undervisningsbrakka, Marketenteriet, Ravelinvakten

Hjelpeskript: `geometri3-verktoy/A/tverr.py` (DOM − DTM langs en linje, median over et bånd) og `A/domkart.py` (DOM − DTM i 1 m-ruter over omrisset). Kilde for begge: dom2015−dtm2015 gjennom `omriss_dom.Hoyde`.

## bnr-193868053 Undervisningsbrakka: GODKJENT (ja true, forslag true)
`date` 21:46–22:14.
- **Verktøyet endret:**
  - `geometri_kutt` på tvers av langside_so ved u 15,0. Kilde: q0d aug. 2010, hovedkroppen u 0–15,0 = SEFRAK-lengden.
  - Det gir delen «lavere tilbygg i NØ», 29,6 m².
  - Formen er saltak med mønet langs hovedkroppen, etter skråfoto 2024 mot S og W. DOM-planfit sa pult (rms 0,65 over 20 ruter).
  - Takfot 2,3 og møne 4,5 fra DOM-tverrprofilen. Den er symmetrisk med toppen 4,46, og takflatene forlenget til veggene gir 2,1 og 2,5.
  - `--tegning` er idempotent: andre kall gir «uendret».
- **Annet i arket:**
  - Delens vegger står som `ikke sett: 32°, 125°`. NØ-gavlen ligger i slagskygge. SØ-veggen ses delvis bak en presenning og i skygge, og i 2010 sto en carport foran.
  - `behold_ulest: false` tok ut modellens gjettede vindu på tilbyggets SØ-vegg. Det sto over takfoten 2,3, og regel 44 ble FEIL.
  - Veggen er satt til 212/167/161: modellbildet gir 219/161/150 mot fotoets 220/160/149 (v2h, SV-gavlen i sol).
  - Pipa er satt med farge (lys rød tegl, 210/156/135 i fotoet) på tegningens plass: langside_nv u 15,48, inn 3,47.
- **Kontroll** (godkjent i kopi):
  - Ark: `bnr-193868053-1-q0d`, `-2-v2h`, `-3-v3h` og `-foer-etter`.
  - Det som er sett stemmer: SV-gavlen (vindu, dør, farge, pipa bak mønet), NV-langsida uten åpninger (tak 138/122/106 mot 134/125/118), SØ u 0–15 (fem vinduer, to dører) og tilbyggets lavere tak.
  - Avvik: NV-langsida står i skygge i fotoet (147/99/92), og renderen lyser den.
  - 44, 48 og 52 er OK med huset godkjent i kopi.

## bnr-193868037 Marketenteriet: ikke godkjent
`date` 22:15–22:23.
- **Tverrgavlene** er målt i DOM med profil langs langsidene, 1,5 m inn (`tverr.py`). Tallene står i `tverrgavler_dom`.
  - NV: senter s 7,1 fra NØ-hjørnet, topp 7,17, bredde ved halv høyde 3,7. Det stemmer med arkets element `ark` (u 7,67, b 4,75) innen 0,6 m.
  - SØ: senter u 7,5 fra SV-hjørnet, topp 7,29, b ca. 4,4.
  - Begge når hovedmønets høyde (7,25–7,6).
- **Takform:** `hus.takform` halvvalm i begge ender, gavl_til 5,64.
  - v0h mai 2024 viser NØ-enden avstumpet, og RA og SEFRAK sier halvvalm.
  - DOM leste NØ-enden som gavl (endefall 0,06), men den står under en stor krone, og DOM 2015 er tatt med løv. Fotoet avgjør formen.
- **Farge:**
  - Veggen er satt i `tillegg.vegg` (236/190/166, klasse foto), så kartet tegner den uten godkjenning. Modellbildet gir 229/180/149 mot fotoets rå 228/180/150 (v0h, teglveggen i sol).
  - Taket tegnes fortsatt oransje (registerets 244/120/104 mot fotoets 180–205/146–164/120–132). `tillegg` tar ikke tak.
- **Ikke godkjent:**
  - SØ-langsida og SV-gavlen er sett, men ikke lest i arket.
  - SØ-tverrgavlen kan ikke føres i `hus.takarker` uten en lest fasade.
  - NØ-gavlen er usett.
- **Ark:** `bnr-193868037-1-v0h` (kartet nå, med ny veggfarge) og `-foer-etter`.

## bnr-193869580 Ravelinvakten: ikke godkjent
`date` 22:23–22:35.
- **DOM:** hovedkroppen har valmtoppen ca. 4,1 m inn fra SV-veggen og symmetrisk fall. Omrissets SØ-hjørne står 7,53 m inn. Bak ligger et lavere pultplan (2,2–3,8, rms 0,2).
- **Verktøyet endret:**
  - `geometri_kutt` parallelt med langside_sv, 7,5 m inn, gir delen «lave tilbygg mot NØ og Ø», 35,4 m².
  - Delen er pult (DOM). Takfot 1,8 er fra DOM. Mønet er satt til 2,6 = hovedkroppens takfot fra v11, fordi skråfotoet viser de røde tilbyggstakene under hovedtakets takskjegg. DOMs 3,8 er hovedtakets utstikk og uskarphet.
  - Delens vegger står som `ikke sett: 38°, 125°, 310°, 225°`.
  - De to bort-bitene omriss_dom foreslo (7,7 og 2,3 m²), lå i samme område og ble erstattet av delen.
  - Hovedkroppen har fått `hus.takform` valm og `hus.mone` 6,5 (DOM-toppen; enkeltruta 7,0–7,2 er pipa).
  - Arket går nå gjennom `legg_paa_husark` godkjent i minnet; før stoppet det byggingen.
- **Kartet nå** (`-1-v11h`, `-foer-etter`): hovedkroppen er valmet med pipe på toppen, som i fotoet, og det lave tilbygget står bak.
- **Ikke uttrykt:**
  - Tilbyggene er to røde takkropper med valmede ender i skråfotoet, og inngangspartiet mot Ø er ca. 2 × 1,7 m. Begge er tegnet som én pultdel.
  - Taket tegnes rødt over hele huset (registerets tegning).
- **Ikke godkjent:** bare SV-langsida er lest. NV- og SØ-veggene er ikke lest, og NØ-veggen er usett.

## Regler
`GODKJ=ingen sh r44.sh` (med Undervisningsbrakka ja i arbeidstreet, altså godkjent): 44, 48 og 52 er OK. Delveggene står som «ikke sett» (ukjent, ikke feil). `kilder/husregister/omriss_dom.json` er skrevet av løpet, så hovedløpet bør kjøre verktøyet på nytt for alle.

## VERKTØY MANGLER
1. `hus.takarker` med `kant` (som `deler[].takarker`) for hovedkroppen. Takarker og tverrgavler kan i dag bare føres mot en lest fasade (Marketenteriet SØ).
2. `tillegg.tak` (takfarge på ugodkjente hus). TILLEGG_FELT tar vegg, men ikke tak: Marketenteriet (oransje mot brunrød) og Ravelinvakten (rød mot grå-brun).
3. Valmede ender på en pultdel, og deler under 1 m-rutenes oppløsning (Ravelinvaktens inngangsparti).
