# SOT HUS 12: 15 husark, bare data (PAG-1752)

Gren `hus12` fra hus-2011 (7fb78d8), worktree `~/sot-maskin/hus12`. Studio, 22.11.2026. Ingen kode er endret og ingenting er pushet; PAG-1738 fletter. Alle ark har `godkjent.ja: false`.

## Dørene
1. **Street View, alle år** (`kilder/gate/sv_tid.json` + sv_lager, 6 067 panoramaer 2010–sep. 2026): nyeste, mest vinkelrett og løv av per fasade, uten modellens hindre der de stoppet alt, pluss kalkylens `idag`/`noen`. 121 lesebilder hentet 13:33–13:39, ingen tomme, ingen borte.
2. **Ortofoto 2024** (50 × 50 m med omrisset) for omriss, naboskap og takfarge.
3. **DOM/DTM:** `hoyder.json` i dokumentasjonen og `tak_til_ark.py` (møne og takform per ende).
4. **SEFRAK, Askeladden, lokalhistoriewiki, kvartaltegningen** (`fakta.py`; Toihuset.json for pb-69).
5. **Gamle foto og Dropbox:** ikke prøvd på nytt (HUS 8–10 fant ingenting; se `dorer.json`).
6. **Skråfoto:** ikke hentet; taket er lest fra bildene og DOM.

## Husene
Tidene er maskinklokka ved commit (klokka går sakte i kjøremiljøet, se GAMLEBYEN.md). Oppsettet tok 13:32–13:40.

| # | bnr | hus | lest fra | ukjent / usett | tid |
|---|---|---|---|---|---|
| 1 | bnr-6276393 | Heibergs gate 22 | v1 sep. 2026, v0b apr. 2024 | SØ-veggen; 1. etasje mot SV bak hekk | 13:40–13:42 |
| 2 | bnr-6276431 | Heibergs gate, grå teglvilla | v1b jul. 2017, v1 sep. 2026 | bakveggen og endene; frontispis ikke uttrykt | 13:42–13:44 |
| 3 | bnr-6276504 | Heibergs gate 35 | v5b apr. 2024, v4 sep. 2026 (halvvalm) | veggene mot NV og SV | 13:44–13:45 |
| 4 | pb-69 | Tøihuset, sørfløya | v1b aug. 2010, v2 mai 2024, v3c apr. 2010 | sørveggen u 0–17,5 og 44,5–67; østenden | 13:45–13:48 |
| 5 | bnr-16300365 | garasje, Cicignongata 5 | v3 mai 2024 | sidene bak gjerder | 13:48–13:49 |
| 6 | bnr-16324507 | Cicignongata 9 B | v5b jul. 2017, v5 mai 2024 | N-siden; takform; **omrisset usikkert** | 13:49–13:50 |
| 7 | bnr-193820565 | uthus i bakgården ved Bings gate 11 | **USETT** (v0k sep. 2022 delvis) | alle fasader | 13:50 |
| 8 | bnr-193867332 | uthus, Toldbodgata 40 | v2 nov. 2020 | NØ- og gatesiden; pulttakets retning | 13:50–13:51 |
| 9 | bnr-193867588 | Dunkejongården | v1 mai 2024 | langveggene (sett, for skrått) | 13:51–13:52 |
| 10 | bnr-193867596 | Vennehaabet | v2k2 apr. 2010, v2k mai 2024 | langsida; skrå flate i omrisset | 13:52–13:53 |
| 11 | bnr-193867707 | Kasernegata 56 | v2 og v1 mai 2024 | langsida; takform motsagt (saltak mot gavl+valm) | 13:53–13:54 |
| 12 | bnr-193867790 | Torvgata 63 | v5 mai 2024 | Torvgata-siden (bare 4 m nær) | 13:54–13:55 |
| 13 | bnr-193867839 | Kasernegata 49 | v6 og v7 mai 2024 | langsida u 0–3,8 og 17,5–21; takform | 13:55–13:56 |
| 14 | bnr-193870139 | garasje, Lammers gate 2 | v0c apr. 2010, v0 sep. 2026 | tre vegger bak hekk | 13:56 |
| 15 | bnr-193874363 | garasje bak Heibergs gate 33 | v1k nov. 2020 | tre vegger bak trær; takfarge | 13:56–13:57 |

`legg_paa_husark` i minnet (kopi med `godkjent.ja = true`): 15 av 15 går gjennom. bnr-193820565 er usett og hoppes over, og den stopper byggingen hvis den godkjennes.

## Funn
- **Fargen i modellen er gammel på fire hus.** Heibergs gate 22 (hvit → blågrå), Heibergs gate 35 (okergul → hvit), Kasernegata 56 (sandgul → lys grå med grønne foringer) og Torvgata 63 (2019-trykket). Fargen i arket er fra det nyeste bildet.
- **Skuddene med pitch 105–108 kan ikke måles med rutenettet:** Tøihuset sør, Dunkejongården langvegg, Kasernegata 49 og Cicignongata 9 B. Der er høydene tatt som andel av veggen og u langs fotlinja, eller fasaden er ført som sett. Alt dette står i `maalt_mot`.
- **Omriss:** Cicignongata 9 B (bnr-16324507) har to takfarger i ortofotoet. Vennehaabet har en skrå flate på 3,6 m som bildet ikke viser. Omrisset til uthuset ved Toldbodgata 40 dekker trolig begge SEFRAK-postene.
- **`ikke_uttrykt` skal være `{hva, hvorfor}`.** Ren tekst får `tak_til_ark.py` til å krasje (AttributeError).
- **Kameraets adresse er ikke husets.** «16 Raadhusgaten» i Street View er det gule murhuset, ikke Torvgata 63.
