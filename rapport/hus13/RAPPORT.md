# SOT HUS 13: 15 husark, bare data (PAG-1753)

Gren `hus13` fra hus-2011 (7fb78d8), worktree `~/sot-maskin/hus13`. Studio, 22.11.2026. Ingen kode er endret og ingenting er pushet; PAG-1738 fletter. Alle ark har `godkjent.ja: false`.

## Dørene som er prøvd for hvert hus
1. **Street View, alle år:** 6 067 panoramaer fra tidsmaskinen og lageret, 2010–sep. 2026. For hver fasade er tre valgt: det nyeste, det mest vinkelrette og det beste med løv av. I tillegg kommer kalkylens valg (`idag` og `noen`). Til sammen 88 lesebilder, ingen tomme.
2. **Skråfoto 2024** (kommunens Urbex, 02.05.24 og 10.05.24): fire retninger per hus, 60 bilder. Det er brukt til takform, farge og identitet. Bildene ligger i `hus13-verktoy/skraa` og er ikke committet (lisensen er ikke avklart).
3. **Ortofoto 2024** og **DOM/DTM** (`tak_dom.json`, `hoyder.json`).
4. **Dokumenter:**
   - SEFRAK, for de seks husene som har en post;
   - kvartaltegningen, slik modellen har den;
   - Vegars dom 06.11 (Voldgaten 8).
5. **Ikke prøvd på nytt:**
   - Gamle foto (NB, DigitaltMuseum) og Vegars Dropbox. I HUS 8–10 ga de ingen treff på enkelthus, og Dropbox-filene er «online only».
   - Seks av husene ligger i Heibergs gate / General Ohmes vei utenfor vollen. Der finnes ingen kvartaltegning og ingen SEFRAK.

## Husene
Tidene er maskinklokka (`date`) ved start og slutt for hvert hus. Felles oppsett tok 13:32–13:39 (worktree, fakta, skudd, henting av 88 bilder, ortofoto, start av skråfoto). Klokka i kjøremiljøet går mye saktere enn arbeidet (se GAMLEBYEN.md), så minuttene er maskinminutter.

| # | bnr | hus | tid | lest fra | ukjent / usett |
|---|---|---|---|---|---|
| 1 | bnr-6276490 | Heibergs gate 32 | 13:39–13:42 | SV v0 sep. 2026, v0b okt. 2019 (målt); skråfoto (pyramidetak) | veggene mot NØ og SØ (bak løv) |
| 2 | bnr-6276512 | Heibergs gate 37 | 13:42–13:43 | SV v1b apr. 2024 (målt, takfot = DOM) | under 1,9 m (hekk), gavlene, veggen mot hagen, takform i endene |
| 3 | bnr-6276539 | Heibergs gate 43 | 13:43–13:44 | SV v2k apr. 2024 (målt), v2 sep. 2026 (farge: malt gammelrosa) | gavlene (bare skrått), veggen mot NV; mansardknekket |
| 4 | bnr-6246729 | garasje bak Heibergs gate 43 | 13:44–13:45 | **USETT** fra gata; skråfoto 2024 | alle fasader |
| 5 | pb-24 | bod bak Heibergs gate 32 | 13:45–13:46 | **USETT** (plankegjerde); skråfoto 2024 | alle fasader, retning på pulttaket |
| 6 | pb-36 | drivhus bak General Ohmes vei 24/26 | 13:46 | **USETT**; skråfoto 2024 (glass) | alle fasader, høyder |
| 7 | pb-44 | bod i hagen til Heibergs gate 41 | 13:46–13:47 | **USETT** (hekk); skråfoto 2024 | alle fasader |
| 8 | bnr-6276822 | Lammers gate 2 | 13:47–13:48 | SV v0c apr. 2010 (homografi), v0 sep. 2026; skråfoto (saltak) | gavlen mot NV, veggen mot SV |
| 9 | bnr-13394024 | Torvgaten 58, Øvregården | 13:48–13:49 | SV v1 mai 2024, v1c apr. 2010 (farge); skråfoto; SEFRAK | vinduene (for nær), veggen mot gården |
| 10 | bnr-16308102 | Kasernegaten 53/54 | 13:49–13:50 | SV v0k mai 2024 (3,3 m), skråfoto | vinduene, alle andre vegger, takform |
| 11 | bnr-193820824 | uthus til Bings gate 15 | 13:50 | **USETT**; skråfoto 2024, SEFRAK | alle fasader, retning på pulttaket |
| 12 | bnr-193867820 | Raadhusgaten 13 | 13:50–13:51 | SV v4 mai 2024 (gavl målt), v3k okt. 2019 | langsida mot gata (for nær), veggen mot SØ |
| 13 | bnr-193867898 | Voldgaten 8 | 13:51–13:52 | SV v2b okt. 2022 (målt, 11 vinduer + dør) | gavlene og langsida mot gården |
| 14 | bnr-193868479 | uthus I, Torvgaten 60 A | 13:52–13:53 | SV v0k2 apr. 2010 (sett), skråfoto, SEFRAK | alle mål, takform i endene |
| 15 | bnr-193868673 | sidebygning Raadhusgaten 22/23 | 13:53 | SV v7 mai 2024, v7b 2010, v7c 2020 (sett, ikke målt) | alle mål (rutenettet heller), veggen mot NV |

## `legg_paa_husark` (kopi med `godkjent.ja = true`, i minnet)
**6 av 15 går gjennom:**
- Heibergs gate 32, 37 og 43;
- Lammers gate 2;
- Raadhusgaten 13;
- Voldgaten 8.

Heibergs gate 43 stoppet først, fordi kilden sa valm uten `hus.takform`. Arket har nå `hus.takform: {form: valm}` og går gjennom.

De 9 andre har ingen lest fasade og hoppes over. Som godkjente ville de blitt stoppet av `husark_ark`, som de skal.

`tak_til_ark.py` er kjørt etter at arkene ble skrevet:
- **Motsagt: Lammers gate 2 og Raadhusgaten 13.** Fotoet sier saltak, DOM halvvalm. På Raadhusgaten 13 er DOMs «halvvalm» nabotaket i SV-enden. På Lammers gate 2 viser skråfotoet gavl i begge ender.
- **Kasernegaten 53/54:** arket har fått halvvalm fra DOM. Skråfotoet viser et glasstak over gården, og formen er ikke avgjort.

## Funn
1. **Modellen viste nabohuset:**
   - **Torvgaten 58:** huset er det grå huset med låvepanel (SEFRAK -054, skråfoto), ikke det gule huset i modellen.
   - **Raadhusgaten 22/23 (sidebygningen):** omrisset er 14,1 m mot SEFRAKs 11,0. De venstre 3,5 m med to dører har et lavere tak og kan være en egen del. Det må avgjøres før godkjenning.
2. **Malt om siden modellen (nyeste foto vinner):**
   - Heibergs gate 43: blågrå → gammelrosa (sep. 2026), og taket er lagt om fra rød tegl til mørkt.
   - Heibergs gate 32: mørk gråblå → middels grå.
   - Heibergs gate 37 er blågrå; modellens grå var for lys.
3. **Rutenettet heller på nære skudd med pitch rundt 104** (Lammers gate 2, Raadhusgaten 22/23). Lammers gate 2 er derfor målt med en homografi fra veggens fire hjørner (`hus13-verktoy/homo.py`), med lengden fra omrisset og takfoten fra DOM.
4. **Omriss som ikke treffer:**
   - Heibergs gate 32: omrisset følger takskjegget, så veggen er 9,5 m mot 11,3 m.
   - pb-44: omrisset ligger ca. 1 m forskjøvet.
   - Uthus I, Torvgaten 60 A: to takhøyder i samme omriss.
5. **pb-36 er et drivhus av glass.** DOM 2015 ser det ikke (p50 0,14 m).
