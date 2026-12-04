# SOT HUS 14: 15 husark, bare data (PAG-1754)

Gren `hus14` fra hus-2011 (7fb78d8), worktree `~/sot-maskin/hus14`. Studio, 22.11.2026. Ingen kode er endret, og ingenting er pushet. PAG-1738 fletter. Alle ark har `godkjent.ja: false`. Én commit per hus, pluss rettinger og takformfeltet.

## Dørene som er prøvd for hvert hus
1. **Street View, alle år.** Skuddene er valgt over tidsmaskinen (`kilder/gate/sv_tid.json`) og lageret, 6 067 panoramaer fra 2010 til sep. 2026. For hver fasade er det valgt nyeste, mest vinkelrette og løv av. Der modellens hindre stoppet alt, er det valgt på nytt uten hindrene. Kalkylens valg (`idag`, `noen`) er lagt til. Til sammen er 71 bilder hentet, og ingen er tomme.
2. **Skråfoto** (kommunens Urbex/Blom, mai 2024): fire retninger per hus, 60 bilder. De er bare lokale og ikke committet.
3. **Ortofoto 2024** med omriss, nabo-id og kameraene (`kart.py`).
4. **DOM/DTM:** `hoyder.json` og `tak_dom.json`, takprofil fra veggen (`tvers.py`) og bakken under kamera og vegg (`dtm.py`).
5. **SEFRAK, matrikkel, Askeladden, lokalhistoriewiki og kvartaltegninger.** Adresse er funnet med Kartverkets punktsøk.
6. **Gamle foto og Vegars Dropbox:** samme status som i HUS 8–10. Ingenting er brukt.

Dørene står per hus i `kilder/arkiv/<id>/dorer.json`, og panoramaene i `street-view.json`.

## Husene
Maskinklokka gikk 13:31–13:54 for alt (se GAMLEBYEN: klokka går nesten ikke), så minuttene per hus er ikke reelle. Tidene står i `~/sot-maskin/hus14-verktoy/tider.txt`.

| # | bnr | hus | lest fra | ukjent / usett |
|---|---|---|---|---|
| 1 | bnr-193870228 | Voldgaten 2, hovedhuset | SV v3 mai 2024, v1k nov. 2020 | takform, gavlene; **omrisset tar med sidebygningen (SEFRAK -006)** |
| 2 | bnr-193870244 | uthus/bryggerhus ved Voldgaten 3 | SV v1b apr. 2010, v1 mai 2024 | nedre 2,5 m bak busker, gavl og gårdsside |
| 3 | bnr-193874401 | dobbelgarasje, Huitfeldts gate 30 | SV v1 mai 2024, v1c apr. 2010, skråfoto | tre vegger bak hekk; fronten 6,8 m av omrissets 8,4 |
| 4 | bnr-193874428 | bod/garasje inntil General Ohmes vei 30 | SV v1b apr. 2010 | takform, langside og SV-ende |
| 5 | bnr-193972306 | sidebygning Kirkegata 32A (gavl mot Smedjegata) | SV v4k okt. 2019 | langsida bak plankegjerde, dør |
| 6 | bnr-193972381 | anneks Tøihusgata 45 | **USETT** (skråfoto) | alle fasader |
| 7 | bnr-193972403 | uthus I, Tøihusgata 45 | SV v3b aug. 2010, v3c nov. 2020, v2b/v2c | gavlens vinduer, gårdssida |
| 8 | bnr-194006187 | Kirkegata 31B mot Voldportgata | SV v1b nov. 2020, v1 mai 2024 | gårdssida, takform i endene; huset er 7,5 m av omrissets 8,3 |
| 9 | bnr-300216650 | garasje ved Lammers gate 2–4 | SV v1b okt. 2019, v1 sep. 2026 | langsidene |
| 10 | bnr-300399132 | uthus i hagen bak Smedjegata 89–91 | **USETT** (skråfoto) | alle fasader |
| 11 | bnr-6276415 | Heibergs gate 24 | SV v0b apr. 2010, v0 sep. 2026 | dør, tre vegger, møne (7,1 mot 8,2) |
| 12 | pb-46 | murport i teglmuren, Rådhusgata 13 | SV v2b apr. 2010, v2 mai 2024 | sida mot gården |
| 13 | pb-49 | drivhus bak gjerdet, Kasernegata 46 | **USETT** (skråfoto) | alle fasader |
| 14 | pb-51 | murport til kasernegården, Kasernegata 47 | SV v3b aug. 2010 | sida mot gården |
| 15 | pb-55 | hagebod, Heibergs gate 30 | **USETT** (skråfoto) | alle fasader |

## Takform
- **Lest og satt i `hus.takform` og `felt.takform`:**
  - Pult med `hoy_side`: bnr-193870244, bnr-193972306, bnr-193972403 og bnr-300216650.
  - Valm: bnr-193874401, etter skråfotoet.
- **`tak_dom.json` leser pulttak feil.** Tre SEFRAK-pulttak står der som «gavl+halvvalm» eller «valm». Profilet tvers over stiger jevnt fra én vegg til den andre, og Street View viser fallet på gavlen. `tak_til_ark.py -n` melder derfor «MOTSAGT: pult mot …» på alle tre.
  - Verktøyet er ikke kjørt på arkene, fordi det også ville gitt bnr-193874401 en saltakende (skråfotoet viser helvalm) og satt halvvalm over det sammensatte omrisset i Voldgaten 2.
  - Utskriften fra `-n` er sjekket.

## Funn
1. **Omriss.**
   - Voldgaten 2 (bnr-193870228) dekker både hovedhuset (13,6 × 7,6) og sidebygningen bak (11,6 × 5,6) og må deles.
   - To omriss er lengre enn fasaden de to årene leser: bnr-193874401 (6,8 av 8,4) og bnr-194006187 (7,5 av 8,3).
2. **Fire pb-objekter er ikke hus:** to murporter (pb-46, pb-51), et drivhus (pb-49) og en hagebod (pb-55).
3. **Modellfarger som var feil:**
   - bnr-193870244: gul, men er oksydrød.
   - bnr-193874428: grå, men er rød som huset.
   - bnr-193972306: grå (plankegjerdet), men er rødbrun.
   - bnr-300216650: mørkerød (nabohuset), men er lys puss.
   - bnr-6276415: oransje tak, men er svart tegl.
4. **Bakken under kameraet er ikke bakken ved veggen.** På Voldgaten 2 ligger bakken ved baksida 0,62 m over kameraet. Med den korreksjonen er takfoten 7,5, lik DOM. Uten den leste bildet 8,1.

## Verktøy (lokalt, `~/sot-maskin/hus14-verktoy/`)
`skudd_alle.py`, `kalk_skudd.py`, `rut.py`, `boks.py`, `zoom.py`, `ark.py` og `skriv.py` (det fra HUS 5, som beholder registerarket) kommer fra tidligere saker. Nye i denne saken:
- `kart.py`: ortofoto med omriss, nabo-id og kameraer med retning.
- `dtm.py`: DTM under kameraet og ved veggfoten.
- `skraa_ark.py`: de fire skråfotoene i ett ark.
- `test_ark.py`: `legg_paa_husark` med arket godkjent i minnet.
