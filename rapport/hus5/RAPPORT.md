# SOT HUS 5: 15 husark, bare data (PAG-1741), andre kjøring 22.11

Gren `hus5`, spolt fram til hus-2011 (7fb78d8), worktree `~/sot-maskin/hus5`. Studio, 22.11.2026. Ingen kode er endret, og ingenting er pushet; PAG-1738 fletter. Alle ark har `godkjent.ja: false`.

## Hvorfor nye hus
Kjøringen i natt leverte 6 ark (Laboratoriet, Infanterikasernen, kirka, Bakeriet, Vollmesterboligen, Kjørbogårdens sidebygning), og de er flettet inn i hus-2011. De 9 andre på den opprinnelige lista ble lest i HUS 7 (PAG-1743) og er også flettet. Lista er derfor laget på nytt med samme regel: de 15 første i `rapport/hus2/kalkyle.csv` med «noen gatefasader brukbare» (0 < sett i dag < alle), der arket fortsatt er et registerark (`godkjent.gjelder` begynner med «Registerark»), minus `reservert.txt` (tom) og 69 A (PAG-1749).

Utrackede filer fra i natt (arkiv og skudd for husene HUS 7 tok) ligger i `~/sot-maskin/hus5-tmp/gammel-utrackt/`.

## Dørene
1. **Street View, alle år:** `skudd_alle.py` og `kalk_skudd.py` fra HUS 10, 86 lesebilder i `rapport/hus/sv/`, som er gitignorert. Det finnes nå panoramaer fra **sep. 2026** i Heibergs gate.
2. **Ortofoto 2024**, **DOM/DTM** (`hoyder.json`, `tak_dom.json` via `verktoy/tak_til_ark.py`) og **SEFRAK** (`kilder/arkiv/<bnr>/sefrak.json` der det finnes en post).
3. **Gamle foto:** ikke søkt i denne kjøringen. Seks av husene er moderne boliger uten SEFRAK. For gatene i sentrum gir NB-søk gatebilder, ikke enkelthus (HUS 8/10).
4. **Vegars dom:** Majorens Kro & Stue følger Vegars lesning 14.11 (`kilder/bygg-merknader.json`).

## Husene
Tiden er maskinklokka ved commit. Klokka i kjøremiljøet går nesten ikke (det gjelder også kjøringen i natt), så minutter per hus kan ikke oppgis ærlig.

| # | bnr | hus | commit | kilder som ga fasadedata | ukjent / usett |
|---|---|---|---|---|---|
| 7 | bnr-13384444 | Heibergs gate (Google 41) | 12:03 | SV v2 sep. 2026 | gavlene og hagesida, mønet, sokkelen |
| 8 | bnr-13384460 | Heibergs gate 39 | 12:04 | SV v3b apr. 2024 | døra, endeveggene, takflaten |
| 9 | bnr-6276008 | General Ohmes vei 30 | 12:05 | SV v0 apr. 2024 | foten (hekk), inngangspartiet, SØ og SV |
| 10 | bnr-6276520 | Heibergs gate / Huitfeldts gate 30 | 12:06 | SV v6b apr. 2024 (mansard, ark), v5b apr. 2010 (gavl) | 1. etasje mot gata (hekk), høydene på gavlen, knekken |
| 11 | bnr-6276474 | Heibergs gate 30 | 12:07 | SV v0k nov. 2020; farge v0 sep. 2026 | døra, endeveggen, sokkelen |
| 12 | bnr-6276458 | Heibergs gate 26 | 12:08 | SV v0b okt. 2022 | 1. etasje (hekk), døra, terrassen, de andre veggene |
| 13 | bnr-24218023 | ved Toldbodgaten 39 | 12:08 | ingen (**USETT**: bak vollens mur) | alle felt |
| 14 | bnr-193971946 | sidebygning Kirkegt. 28 A / Voldportgaten 70 | 12:09 | SV v0 mai 2024 | u 13–14,9, gavl og gård, mønet |
| 15 | bnr-193971318 | sidebygning Rådhusgt. 18 | 12:10 | farge fra SV v4, v4b, v4k (**sett, ikke målt**) | alle mål |
| 16 | bnr-193867952 | Voldgt. 11 | 12:11 | SV v6b juli 2017 | endene av veggen, arkenes dybde, gården |
| 17 | bnr-193868398 | Toldbodgt. 38 | 12:12 | SV v4c nov. 2020 | breddene på to vinduer, ender og gård, takformen |
| 18 | bnr-193868290 | Kirkegt. 29 B mot Torvet | 12:13 | SV v1 mai 2024 | langsida mot Kirkegaten, tårnet, døra |
| 19 | bnr-193868622 | Majorens Kro & Stue, Voldportgaten 73 | 12:14 | SV v2b okt. 2019, v2 mai 2024, Vegar 14.11 | portens mål, takformen |
| 20 | bnr-193868215 | Færgeportgaten 79 | 12:15 | SV v2b aug. 2010 | u 18,3–23,4, gårdsfløyen; **omrisset tar med det gule nabohuset** |
| 21 | bnr-193868452 | Toldbodgt. 39 B | 12:15 | farge og telling fra SV v7k/v7k2 (**sett, ikke målt**) | alle mål, antall arker, knekken |


## Kontroll
- Alle 15 ark går gjennom `datalag.legg_paa_husark` når de godkjennes i minnet (prøvd 22.11, 65091f5).
- Bare General Ohmes vei 30 stoppet først, fordi den manglet takform. Den har nå fått `hus.takform` valm etter bildet og ortofotoet.
- `tak_til_ark.py` ga helvalm på 6 hus og saltak på Kirkegt. 28 A. På 8 hus ga den bare mønet.

## Funn
- **Panoramaer fra sep. 2026** finnes i Heibergs gate. Tre hus er lest eller farget fra dem.
- **Heibergs gate 30 er malt om:** kremhvit til apr. 2024, grågrønn i sep. 2026.
- **To omriss slår sammen hus:** Færgeportgaten 79 (gult nabohus u 0–6,25). Omrisset må deles før godkjenning.
- **Tette skudd med pitch opp (102–107):** breddene vokser mot bildekantene. Det gjelder Voldgt. 11, Majoren og Toldbodgt. 38.
  - Der bakken (z 0) og takfoten stemmer med DOM, er plassering og høyde brukt. Breddene er tatt fra vinduene nær midten.
  - På Rådhusgt. 18 hang ikke målene sammen (døra ble 2,8 m høy), så fasaden er ikke målt.
