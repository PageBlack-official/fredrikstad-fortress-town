# Kilderang: hvem vinner i dag (pakke 3A, 03.12.2026)

Kartet er en kjede der **siste lag som skriver et felt, vinner**. Rekkefølgen står i `datalag.alle()` (datalag.py) og deretter
i `verktoy/bygg_maalt.py`:

1. `legg_paa_rettelser` — data/rettelser.json (Vegars og Claudes rettelser) oppå data/bygg.json
2. `hoyden_styrer` — piper/arker følger høyden, vinduer over gesimsen tas ut
3. `legg_paa_husark` — **godkjent husark** erstatter omriss, høyde, tak, farger, vinduer, trapper, deler, tillegg
4. `tak_etter_kilde`, `gress_under_krone` — takform etter dokument (RA/SEFRAK) når DOM ikke viser fri gavl
5. `legg_paa_register` — fjerner regelvinduer på registerhus uten godkjent ark
6. `bygg_fra_arkene` — registerhus uten godkjent ark erstattes helt av **arkets tegning** (`tegning.bygg`), så
   `legg_paa_tillegg` (tillegg.vind/vegg/tak/hoyde/sokkel) og `legg_paa_utfylling` (**regelfyll** utfylling-v39)
7. `legg_paa_utfylling_ulest` — regelfyll på vegger et godkjent ark ikke leser
8. `legg_paa_dom` — **Vegars dom** (verktoy/rett/del_a_frys.json) erstatter hele huset
9. `takakse.rett_alle` (verktoy/takakse.py) — mønet etter hovedfasaden, hopper over godkjente og dom
10. kilder/vegg-materiale.json — setter vegg_panel/vegg_puss/vegg_tegl_lest (siste linjer i `alle()`)
11. `legg_paa_vegar` — **Vegars rettinger** (kilder/vegar.json, verktoy/rett.py): farge, takform, trapp
12. `bygg_maalt._anvend_maalinger` — **målt fra Gemini** (../gemini-test/maalt-inn, valgt av ../gemini-test/velg.py), og til slutt `legg_paa_vegar` igjen

`verktoy/hvem.py <id>` viser resultatet per hus og vegg. `verktoy/fasit.py sjekk` viser om noe er endret.

## Felt mot kilde

| Felt | Kilder (lav → høy slik koden virker) | Vinner i dag | Regelen står i |
|---|---|---|---|
| omriss `p` | OSM/trykkfil (data/bygg.json) → kommunekart FKB (rettelse) → arkets tegning → godkjent husark → dom | dom > godkjent ark > tegning | `legg_paa_rettelser`, `husark_legg_inn`/`husark_hovedkropp`, `bygg_fra_arkene`, `legg_paa_dom` (datalag.py) |
| høyde `h`, `th` | grunndata → DOM−DTM (rettelse) → tegning → `tillegg.hoyde` → godkjent ark (takfot/mone) → dom | dom > godkjent > tillegg > tegning | `hoyden_styrer`, `legg_paa_tillegg`, `_husark_tak` (datalag.py) |
| takform, `tak2`/`gavl2` | tak_enkel (tegning+DOM) → `tak_etter_kilde` (dokument) → tegning → godkjent ark → dom → takakse | dom/godkjent; ellers tegning + takakse | `tak_etter_kilde`, `_husark_tak` (datalag.py), `rett_alle` (verktoy/takakse.py) |
| veggfarge `vegg` | trykkfil 2015 → kvartaltegning/2019-trykk → Street View (rettelser) → tegning → `tillegg.vegg` → godkjent `hus.vegg` → dom | dom > godkjent > tillegg > tegning | `legg_paa_rettelser`, `legg_paa_tillegg`, `husark_veggfarge`, `legg_paa_dom` |
| veggmateriale `vegg_panel/puss/tegl_lest` | kilder/vegg-materiale.json | vegg-materiale.json, **også over dom** | siste blokk i `alle()` (datalag.py) |
| takfarge `tak` | trykkfil → ortofoto 2024 (rettelse) → tegning → `tillegg.tak` → godkjent `hus.tak` → dom | dom > godkjent > tillegg > tegning | som veggfarge |
| vinduer/dører `vind` | grunndata → kvartaltegning, Street View, gatevandring, `vinduer_regler` (rettelser) → `legg_paa_register` tar ut regel → tegning → `tillegg.vind` (erstatter alt) → utfylling-v39 → godkjent ark (+ `behold_ulest`, + utfylling ulest) → dom → **målt** | målt der velg.py slipper den inn; ellers dom > godkjent > tillegg > tegning > regelfyll | `legg_paa_register`, `bygg_fra_arkene`, `legg_paa_tillegg`, `legg_paa_utfylling`, `legg_paa_husark`, `legg_paa_utfylling_ulest`, `legg_paa_dom` (datalag.py); `_anvend_maalinger`, `_er_laast_hus`, `_er_trygt_hus` (verktoy/bygg_maalt.py); velg.py (gemini-test) |
| trapper | godkjent ark (`form: trapp`) / tegning → målt-laget legger trapp under dører | målt-laget legger til; fjerner aldri | `legg_paa_husark`; `_legg_til_trapper_for_vegg`, `_sikre_trapper_under_alle_doerer_paa_behandlet_vegg` (bygg_maalt.py); velg.py (Torvgaten-regel) |
| deler, fløyer, arkader | grunndata/landemerker.py → tegning.deler → godkjent ark `deler` | godkjent > tegning | `husark_deler`, `bygg_fra_arkene`, `utfylling_deler` (datalag.py) |
| tillegg (markiser, møbler, geiter, ramper) | godkjent ark / `tillegg` i ikke-godkjent ark | den som finnes | `legg_paa_husark`, `legg_paa_tillegg` (datalag.py) |

## Motsigelser

1. **Målt slår godkjent husark på Torvgaten.** `MAALT_TVING` (tving-ider.txt) gjør at `_er_trygt_hus` sier ja selv om huset er
   godkjent. 9 av 13 tvungne hus er godkjente. Dunkejongården (bnr-193867588) vegg 1: 3 vinduer fra arket + målte vinduer;
   Raadhusgaten 16 (bnr-193867790) vegg 5: 6 målte vinduer. Uten tvang ville arket ha vunnet.
2. **To regelsett avgjør det samme om målt skal inn**: velg.py (låst, vegar-vegger, «fyller tom», «erstatter antatt», «står»)
   og bygg_maalt (`_er_laast_hus`, «VEGG BEHOLDT» når målt har færre vinduer, «DØR BEHOLDT»). velg.py leser dataene da den ble
   kjørt: Mormors (bnr-193867987) ligger i maalt-inn, men er godkjent siden, så bygg_maalt stopper den. Hvem som vinner, avhenger
   av når velg.py sist ble kjørt.
3. **vegg-materiale.json kjøres etter dommen.** Alle 4 dom-hus (bnr-193867723, -901, bnr-194006187, bnr-6276016) får
   `vegg_panel = 1`, som dommen ikke har. «Byte for byte» (`legg_paa_dom`) holder ikke.
4. **`tillegg.vind` erstatter hele lista, så legges regelfyll oppå** (`legg_paa_tillegg` før `legg_paa_utfylling` i
   `bygg_fra_arkene`): pb-30 og bnr-13418292. En vegg Vegar har rettet kan få gjettede vinduer tilbake.
5. **En linje i rettelser.json virker på to måter.** På hus utenfor registeret slår den ut ved neste bygging; på registerhus først
   etter `husregister_ark.py --tegning` (`bygg_fra_arkene` erstatter huset med arkets tegning). Samme rettelse, ulik tid.
6. **`tak_etter_kilde` kjøres før `bygg_fra_arkene`**, som erstatter registerhus med tegningen. Takformen fra dokumentet overlever
   bare hvis den alt er skrevet inn i tegningen (ikke kontrollert hus for hus i denne pakka).

## Forslag: én fast rekkefølge (ikke gjennomført; første del, Vegar øverst for farge/takform/trapp, er laget 03.12 med rett.py)

Rang: **1 Vegar** (dom, rettelser med hvem=Vegar, vegar-vegger) > **2 målt og tegning** (godkjent husark, Gemini-måling, kvartaltegning)
> **3 lest** (Street View, gatevandring, ortofoto) > **4 regel** (utfylling-v39, vinduer_regler, takakse).

1. Ett modul, `kilderang.py`, med én funksjon `velg(felt, kandidater)` som tar [(rang, kilde, verdi)] og gir vinneren. Alle lag
   leverer kandidater i stedet for å skrive over hverandre.
2. Vinduer per vegg, ikke per hus: kandidatene er hele vegger (ingen blanding av arket og målt på samme vegg).
3. Flytt valget i velg.py og i `_er_laast_hus/_er_trygt_hus` inn i `kilderang.velg`; velg.py beholder bare filtrene (for lite hus,
   vegg uten vindu). `MAALT_TVING` blir en Vegar-rettelse per vegg, ikke per gate.
4. Flytt vegg-materiale inn som kandidat med rang 3, så dom og godkjente ark ikke overskrives.
5. `legg_paa_tillegg` gir kandidater med rang 1 (Vegar) og stopper regelfyll på samme vegg.
6. `takakse` og `tak_etter_kilde` blir rang 4 og 2-kandidater for takform, med samme velger.
7. hvem.py leser rang og kilde direkte fra `kilderang` i stedet for å spore bakover.
8. Bevis: `fasit.py sjekk` før og etter hvert steg; bare endringene som følger av motsigelsene over skal vises.

## Åpen regel (16.12, deler-16122026): FKB-omrisset er trolig takkanten
Marketenteriet: SEFRAK 13,7 × 7,6 m (veggen) mot FKB-omrisset 14,0 × 8,5 m. FKB skiller takkant og fasadeliv, og omrisset i kartet er
trolig takkanten; veggen står da litt innenfor. HUSOPPSKRIFT 1 sier «ikke undersøk, bruk regelen», men regelen er IKKE brukt ennå:
kartet tegner fortsatt veggen i omrisset for alle hus. Avgjøres i egen pakke (den flytter alle vegger og alle åpninger).
