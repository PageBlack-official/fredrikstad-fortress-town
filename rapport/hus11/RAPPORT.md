# SOT HUS 11: 15 husark, bare data (PAG-1751)

Gren `hus11` fra hus-2011 (7fb78d8), worktree `~/sot-maskin/hus11`. Studio, 22.11.2026. Ingen kode er endret og ingenting er pushet; PAG-1738 fletter. Alle ark har `godkjent.ja: false`.

Lesingen ble delt på fem parallelle Studio-forker med tre hus hver. Felles oppsett, skråfoto, takformene og commit ble gjort i hovedkjøringen. Tidene er `date` ved start og slutt for hvert hus. De stemmer med forkenes egen kjøretid (216–515 s per tre hus), så klokka gikk riktig denne gangen.

## Dørene som er prøvd
1. **Street View, alle år:** 6 067 panoramaer, 2010–sep. 2026, fra `sv_tid.json` og `sv_lager`. Per fasade er det valgt nyeste, mest vinkelrett og løv av, og i tillegg kalkylens valg.
   - Det ga 176 lesebilder, og ingen er tomme.
   - Bildene ligger i `rapport/hus/sv/` (gitignorert).
2. **Ortofoto 2024** med omrisset.
3. **DOM/DTM:** `hoyder.json` og `tak_dom.json`, via `tak_til_ark.py`.
4. **Skråfoto, Urbex 02.05.2024:** fire retninger for alle 15 hus. Brukt til takform på 9 hus. Bildene committes ikke.
5. **Kulturminnesøk:** SEFRAK (5 hus har poster), Askeladden (Kommisjonsgårdens uthus 116956-18), lokalhistoriewiki og kvartaltegningene (sistekvartal, Kvartal10).
6. **Godkjente målinger fra 07.11:** `kilder/gate/rett-runde4.json` og `farger-rett.json` er arvet. Det gjelder General Ohmes vei 24 og 30 og Heibergs gate 31, og fargen på Voldgaten 1 og sprøytehuset.
7. **Gamle foto (api.nb.no):** de nye gatenavnene ga 0 treff. «Sindinggården» ga 2 foto fra RA av hovedbygningen; de er ikke brukt for uthuset. DigitaltMuseum svarer 302 uten nøkkel.
8. **Vegars Dropbox:** filnavnsøk i begge Dropbox-rotene på alle adressene og husnavnene ga ingen treff.
9. **Adresser:** Kartverkets punktsøk (ws.geonorge.no). Ti av husene ligger utenfor `kilder/adresser.json`, i Heibergs gate, General Ohmes vei, Carsten Ankers gate og Lammers gate.

Dørene og hva de ga står per hus i `kilder/arkiv/<bnr>/dorer.json`, og panoramaene i `street-view.json`.

## Husene
| # | bnr | hus | tid | lest fra | ukjent / usett |
|---|---|---|---|---|---|
| 1 | bnr-6275990 | General Ohmes vei 24 | 13:44:40–13:46:19 | v7 apr. 2024, v4k nov. 2020 (hvit fløy), v8 okt. 2019 + rett-runde4 | SØ-gavlene (66 m), NØ v10 (sett, ikke målt), NV v5 (bak furu), SV med balkong (bak hekk) |
| 2 | bnr-6276466 | Heibergs gate 29 | 13:44:29–13:46:08 | v9b jul. 2017, v7b okt. 2022, v5c nov. 2020; farge v9 sep. 2026 | NV og NØ (usett), inngangsdør, kjellervinduer, takform (gavler i skråfoto, DOM pyramide; knekk eller ikke kan ikke avgjøres) |
| 3 | bnr-193870201 | Voldgaten 1, hovedhuset | 13:47:51–13:49:55 | v4 mai 2024, v3c apr. 2010 (+ v3b aug. 2010) | NV og N (røde hus foran), SØ u 13–17,4; **omrisset tar med uthus I og garasjen** |
| 4 | bnr-193971210 | Kommisjonsgårdens uthus, Færgeportgt. 76 | 13:49:55–13:53:00 | v5 mai 2024, v6c apr. 2010, skråfoto | møne, NV mot gården, dørbredde, om v1/v4 er vegg eller gjerde |
| 5 | bnr-6276482 | Heibergs gate 31 | 13:46:08–13:48:01 | v6b apr. 2010, v5b okt. 2019 + rett-runde4; farge v3k apr. 2024 | SØ (hekk), SV (52–60°), v3, inngangsdør, knekkens innrykk |
| 6 | bnr-6276830 | Lammers gate 4 | 13:48:01–13:49:13 | v2b apr. 2024, v4b sep. 2023 | SØ (skrått bak busker), SV-veggene mot hagen |
| 7 | bnr-13384401 | General Ohmes vei 26 | 13:46:19–13:47:09 | v0k apr. 2024 | SØ (64–70 m), SV (64°), NØ |
| 8 | bnr-193820573 | dobbelgarasje ved Cicignongata 5 | 13:44:56–13:46:03 | v0b nov. 2020 (+ v0 mai 2024) | N, Ø og S usett (gjerde, mur, busker) |
| 9 | bnr-193868576 | sprøytehuset ved Østre Fredrikstad kirke | 13:46:03–13:47:16 | v0c apr. 2010, v3 mai 2024 | V-gavlen og N-langsida usett |
| 10 | bnr-193870163 | garasje bak Lammers gate 4 / Heibergs gate 31 | 13:44:34–13:46:27 | v1k okt. 2022; farge v1 sep. 2026 | SØ, NV, SV usett; bygd 2010–2022 (ikke i v1b apr. 2010) |
| 11 | bnr-193874371 | garasje bak Heibergs gate 35 | 13:46:27–13:47:36 | v3b apr. 2024 | NV, SV, NØ usett |
| 12 | bnr-193874398 | garasje bak Heibergs gate 39 | 13:47:36–13:48:33 | v2c nov. 2020; farge v2 sep. 2026 | NV, NØ, SV usett |
| 13 | bnr-193972411 | Sindinggården, uthus i gården, Toldbodgt. 36 A | 13:47:16–13:48:14 | ingen (**USETT**) | alle fasader og takfot; omrisset (281 m², to takkropper) dekker trolig flere av gårdens fire SEFRAK-uthus |
| 14 | bnr-6275338 | Carsten Ankers gate 1 | 13:47:09–13:47:54 | v1c nov. 2020 (+ v1, v1b, v1k) | NØ (62–64 m), SØ (trær), NV (sett, ikke målt) |
| 15 | bnr-6276016 | General Ohmes vei 30 | 13:44:51–13:47:51 | v4c nov. 2020, v5 mai 2024 + rett-runde4 | SV (hekk/nabohus), SØ (ingen panorama i noe år) |

Oppsettet tok 13:31–13:44: worktree, skudd, henting av 176 bilder (9 min), ortofoto og kontaktark. Skråfoto, takform, retting og commit tok 13:53–14:05.

## Takform (skråfoto 02.05.2024 mot DOM)
- **Skråfotoet avgjør, og `tak_til_ark` setter formen:**
  - General Ohmes vei 26: helvalm (DOM sa halvvalm).
  - Carsten Ankers gate 1: helvalm.
  - General Ohmes vei 24: valm. Den andre enden er den flate fløyen, som DOM leser som gavl.
  - Sprøytehuset: halvvalm (SEFRAK og DOM).
  - Sindinggården: saltak.
  - Garasjen ved Cicignongata: flatt tak, satt med `hus.takform: flatt`.
- **Skråfotoet motsier DOM, og huset står rødt til PAG-1738 avgjør:**
  - General Ohmes vei 30: saltak med gavler i begge ender (DOM: helvalm).
  - Lammers gate 4: saltak med gavler (DOM: gavl+valm).
  - Skråfotoet er klasse foto i `felt.takform`, som for Artillerigården.
- **Ikke satt:**
  - Heibergs gate 31: mansard med gavler og tverrgavler (DOM: pyramide). `hus.knekk` er ikke målt.
  - Heibergs gate 29: gavler og tverrgavl; om takflatene har knekk kan ikke avgjøres.
  - Voldgaten 1: helvalm i bildene, SEFRAK sier saltak; fløyene kan ikke måles i DOM.
  - Kommisjonsgårdens uthus: vinkelbygg med valm mot Færgeportgata og saltak på fløyen (SEFRAK: pult); omrisset er sammensatt.
  - De tre små garasjene: for få piksler i DOM. Bildene viser saltak.

## Funn
1. **Omriss som slår sammen hus:**
   - Voldgaten 1 (bnr-193870201) tar med uthus I (SEFRAK -002, rødbrunt) og garasjen (-029).
   - Modellen og kalkylen kobler omrisset til -002, men bildene viser hovedhuset -001.
   - Sindinggården (bnr-193972411) dekker trolig mer enn ett av fire uthus.
   - Begge må deles før godkjenning.
2. **General Ohmes vei 24:** den hvite fløyen og det røde hovedhuset ligger i samme omriss. Arket har bare én veggfarge.
3. **Mål som ikke stemmer med modellen:** flere vegger er 1–2,6 m kortere i bildet enn i modellen. Gjelder General Ohmes vei 24, 26 og 30 og Carsten Ankers gate 1. Takfoten målt i bildet ligger 1–1,8 m over DOM-takfoten i registerarkene på General Ohmes vei 24 og 26 og Carsten Ankers gate 1.
4. **Heibergs gate 31:** v6b apr. 2010 gir andre vinduer på NØ-gavlen enn den godkjente `rett-runde4`. Arket bruker v6b, og mottakskontrollen avgjør.
5. **Garasjene bak Heibergs gate 35 og 39:** omrisset ligger trolig forskjøvet mot NØ i forhold til taket i ortofotoet. Det er ikke målt.
6. **Takfarger som er endret:**
   - Heibergs gate 29: rødt tegltak i 2010, svart fra 2017.
   - Heibergs gate 31: modellen hadde rødt tak, men det er mørkt grått i alle år.
   - Carsten Ankers gate 1: modellen hadde ingen takfarge; den er satt fra ortofotoet.
7. **legg_paa_husark i minnet** (`godkjent.ja=true` i en kopi): **14 av 15 går gjennom**. Sindinggården er usett og hoppes over, som den skal.

## Verktøy (utenfor repoet, `~/sot-maskin/hus11-verktoy/`)
- HUS 10-verktøyene (`skudd_alle.py`, `kalk_skudd.py`, `rut.py`, `boks.py`, `orto.py`).
- HUS 5-verktøyene: `skriv.py` (beholder registerarket), `ark.py`, `zoom.py`, `fakta.py` og `forbered.sh`.
- `test_legg.py` og `adr.json` (punktsøket).
- `urbex-jobber.json` og `skraa/` (skråfoto, lokalt).
