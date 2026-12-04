# SOT LIV 2: solgløtt gjennom skyene, soloppgang og solnedgang (PAG-1707)

Bestilt av Vegar 20.11.2026 om morgenen, regi Fable, utført av Studio 20.11. Gren `liv-1911`, videre fra f59f19e (LIV 1), VERSJON 41.
**Ikke publisert:** `ssh -T git@github-sot` svarer, men runtime setter `GIT_SSH_COMMAND` med `IdentityFile=none`, så git selv kan
ikke pushe. Det er ikke omgått. Fable pusher og kjører `sh rask.sh`.

Alle tall er fra Mac minien med ekte skjermkort (`PW_GPU=1`, ANGLE/Metal), før og etter på samme maskin. **De er ikke et løfte
om telefonen.** «Telefon» = Playwrights iPhone-profil (390×844, DPR 3) på minien, «maskin» = 1280×720 DPR 2 (lerret 2560×1440).
Minien hadde annen last under målingene (en annen agentøkt på ~80 % CPU, mediaanalysisd), så 3D-passet svingte 60–83 ms på
samme kode. Blekkpasset (der fargene ligger) var stabilt, og det er det tallet som skiller før fra etter.

## Testlenker (Vegar, klokka 12 en grå dag)
- Soloppgang: https://pageblack-official.github.io/fredrikstad-fortress-town/rask/?sol=opp&skyer=1&liv=2&hoyde=20
- Solnedgang: https://pageblack-official.github.io/fredrikstad-fortress-town/rask/?sol=ned&skyer=1&liv=2&hoyde=20
- Solgløtt midt på dagen: https://pageblack-official.github.io/fredrikstad-fortress-town/rask/?solh=40&skyer=1&liv=2

`&solh=<grader>` velger høyden (standard 2°; prøv 6, 0, −2, −4 for overgangen til natt). `&hoyde=20` tilter kartet så himmelen
synes. Brytere: `?gyllen=0` (ingen farge ved lav sol), `?himmel=0`, `?straaler=0`, `?skyer=0|1`, `?glott=0..2` (gløttets styrke),
`?liv=0|1|2`. Navnet `?sol=opp|ned` gikk fordi `?sol` alt tok `plakat` og `HH:MM`; de to nye verdiene kolliderer ikke med noen av dem.
NB: i slutten av november står sola bare ~9° høyt midt på dagen, så den ekte kvelden og formiddagen får gull-tonen uten brytere.

## Formelen og hvordan den er målt
- **F1** (bevegelse). Gestmålingen (`verktoy/mobil_maal.mjs`, iPhone-profil, CPU 4×) ble for støyete på minien i dag: før-rundene
  i panorering spriket fra 30 til 57 ms (`maaling/f1-dag.log`), og lav-sol-kjøringen falt på et tidsavbrudd ved sidelasting. Derfor
  er F1 avgjort med fast kamera og tvungen omtegning (`verktoy/liv_maal.mjs` F2b, «fullt bilde», 4 s per runde, 2–3 runder, median)
  og med tiden per pass. Tegnekall i fullt bilde: 412 → **412** (maskin), 337 → **337** (telefon). Gest: 314 → 315 og 207 → 208.
- **F2** `liv_maal.mjs` F2a (3 s i ro, `pass3d`) og F2b (livbilde / fullt bilde).
- **F3** skjermbilder i telefonformat (`verktoy/liv2_bilder.mjs`), samme spørring før og etter, avvik = > 8/255 i en kanal. Skyene
  slått av i sammenligningen (de driver med klokka).
- **F4/F5** egen bryter per effekt; kostnaden per effekt målt med bryteren av (`maaling/f2-ned-v7-*0.json`).

## Én rad per steg

| Steg | Commit | F1 bevegelse | F2 ro | F3 samme bilde | F4/F5 |
|---|---|---|---|---|---|
| 1 Solgløtt | 099d12b | gest (iPhone, 4 runder): pan 28,0 → 29,2 ms, klyp 22,4 → 25,1 ms, men med 23–43 ms mellom rundene innen samme variant. Kall 314 → 314, 207 → 208. Gløttet ligger i sluttpasset (FXAA), 0 nye tegnekall | i sluttpasset: livbildet bærer det, 0 3D-pass i ro | utenom skyene likt (dag 0,0006 %) | trinn ≥ 1, `?skyer`, `?glott`. **Tallet:** lys/skygge i lyshet (95./5. persentil mot `?skyer=0`): LIV 1 = **1,14** (bare mørklegging, ble ikke lest som sol), styrke 0,5 = 1,16 (leses ikke), 1,0 = **1,34** (leses), valgt **1,2 ≈ 1,4** (`bilder/glott-styrke-ark.png`) |
| 2 Lav sol | bccd24f | se F1-rettelsen nederst: blekkpasset bærer fargen | fargene ligger i blekkpasset og vannets stoff; sola flyttes i 3D-passet bare når høyden har gått 0,25° (sjekk hvert 30. s) → ett fullt bilde ca. hvert 1,5.–2. minutt ved solnedgang i november. I ro ellers 0 | dag 0,0006 % | `?gyllen=0`. Skyggekartet trapper seg under ~5° sol: 3D-sola stopper på **6°** (skygger ~9,5 × høyden, `?skyggemin=`), fargene følger den ekte høyden. Grenser: +12° hvitt → +7 gull → +3 oransje → +0,5 rosa → −2 fiolett/blått → −4,5 → natt |
| 3 Himmel | 3a85a69 | (samlet med 2) | i blekkpasset, 0 3D-pass i ro | dag 0,0006 % | `?himmel=0`. Papiret rundt byen blir himmel i trinnvise flater; synes når kartet er tiltet |
| 4 Vannet | 6a58b2e | 0 nye tegnekall (vannets stoff) | livlaget | dag 0,0006 % | gullstripe mot sola + himmelfargen speilet. Følger `?gyllen`/`?himmel` |
| 5 Solstråler | eed2e5b | 0 nye tegnekall (sluttpasset) | livlaget | dag 0,0006 % | `?straaler=0`. Holdt seg: vifte av bånd i himmelen + gløtt strukket langs sola. Kostnad med/uten: blekk 53,6 / 49,5 ms (maskin), 20,8 / 18,7 (telefon) |
| 6 Overgangene | bcefbab | — | — | blink-test ren (se under) | lav-sol-tonen og speilingen toner ut mens natta tar over; vinduslys kommer inn fra +1° mens himmelen ennå er rosa (`bilder/ark-natt.png`) |
| F1-rettelse A | 2c2ab29 | **dag:** blekkpasset 40,0 → 52,1 ms i steg 6 (maskin, også med fargene på null) → **38,4 ms**. Fullt bilde 154,8/145,6 (før) mot **147,9** (etter). Telefon: blekk 16,3/16,1 → **15,1**, fullt 92,2/95,6 → **85,0** | dag: pass3d i ro **0**, livbilde/fullt maskin **24,5 %**, telefon **17,8 %** (før 24,5/23,8 % og 15,8/17,8 %) | dag mot f59f19e: **0,0000 %** | koden kompileres bare inn når sola står under +14° (`#ifdef SOLGANG`) |
| F1-rettelse B | cdee265 | **lav sol:** blekk maskin 40,0/41,6 (før) → 53,6 (A) → **48,7–50,5**; telefon 16,4/15,8 → 20,8 → **19,4–19,6**. Fullt bilde telefon 82,7/90,3 (før) mot **82,8–88,8** | lav sol: pass3d i ro **0**, livbilde/fullt maskin **24,6–25,1 %**, telefon **19,0–19,5 %** | lav sol mot steg 6: 0,65 % (vann og liv) | gyllen() som faktor før løkkene, himmel() ett sted |
| 7 Vær-menyen | (denne) | ingen ny skyggekode: menyen setter bare tall (23_vaer `SOLVALG`, solgang `legg`). Tegnekall og pass som ved lav sol / dag over | pass3d i ro **0** i 3 s etter hvert valg (Soloppgang, Solnedgang, Skyer, Dag, Været nå). Glidningen tegner byen 67–74 ganger over 4 s, deretter 0 | lav sol mot 8d909e6 (`?sol=ned`): **0,0018 %**; dag: 0,12 % (bare bølgestreker på vannet, lyset er av i begge). Menyvalget = lenka: `?vaer=opp` mot `?sol=opp&vaer=delvis` 0,01 % | menyvalg koster ingenting i ro utover effekten; `?vaer=opp\|ned\|skyer\|dag` åpner med valget |

## Steg 7: vær-menyen (Vegar 20.11 kl. 08.20: «Legg solnedgang, soloppgang, skyer og dag inn i vær-menyen»)
- **Valgene:** Soloppgang (lav sol om morgenen + gløtt, = `?sol=opp&skyer=1`), Solnedgang (= `?sol=ned&skyer=1`), Skyer (gløtt midt
  på dagen, sola på 42°), Dag (sola på 42° og klart vær uansett klokke). Ett valg om gangen, som før; «Været nå» nullstiller lyset til
  sola nå og været fra MET.
- **Mens kartet går:** lav sol er ikke lenger en konstant fra adressen. `SOLVALG` i 23_vaer settes av lenka ved lasting og av menyen
  (`settSolValg` → hendelsen `solvalg`). solgang.js glir da over 4 s fra det som står i bildet: høyden i båndet der noe skjer
  (+14,5° til −9°), retningen den korte veien, morgen- og kveldsfargene blandes, været blandes. Et nytt valg midt i en glidning starter
  en ny glidning derfra. Over +12° settes 3D-sola nøyaktig tilbake til dagsola (250°/42°). Natta og været glir som før (~2 s).
- **Hvordan menyen ser ut (mitt valg):** «Været nå» øverst, så to kolonner: **Lys** (Soloppgang, Dag, Solnedgang, Kveld) og **Vær** (Sol,
  Skyer, Skyet, Regn, Snø, Tåke). På iPhone 15 (393×695) er menyen 300×341 px, og bunnen står på y = 403 (før: 7 rader i én kolonne).
  Kveld flyttet til Lys. Med 11 rader i én kolonne ville den blitt ca. 480 px høy.
- **Merket:** aria-checked på valget som før. Merket sier valget med navn og ikon (solgangsikon for Soloppgang/Solnedgang), og
  aria-label og title sier «valgt visning». (Før sto det «Delvis skyet», og det ville vært feil for Soloppgang.)
- **Glidningen målt** (`verktoy/liv2_meny.mjs`, én side, ingen ny lasting, middellyshet i små skjermbilder hvert ~0,4 s,
  `maaling/meny.json`): Sol → Soloppgang 170 → 121 jevnt over ca. 2,3 s, Solnedgang → Skyer 126 → 178 over ca. 2,5 s,
  Soloppgang → Solnedgang og Skyer → Dag uten store skift (største steg 2,7 og 1,2). Ingen hvite bilder, ingen feil.
- **Blink-test (regel 22)** på bygget med menyen: dag hjem 130,2, `?vaer=ned` hjem 90,4. Ingen feil.
- **Bilder:** `bilder/meny-aapen.png`, `meny-soloppgang.png`, `meny-solnedgang.png`, `meny-skyer.png`, `meny-dag.png` og alle fem i
  `ark-meny.png` (393×695, DPR 3, tiltet `&hoyde=20`). Valgene er trykket i rekkefølgen Soloppgang, Solnedgang, Skyer, Dag på samme side.

## Det som ikke holder rent
- **Lav sol koster reelt arbeid i blekkpasset:** +3,4–3,8 ms på telefonprofilen (fullt bilde ≈ ×1,04, innenfor ×1,05) og
  **+8–10 ms på maskinen i 2560×1440 (≈ ×1,06, over ×1,05)**. Det gjelder bare når sola står under +14° (og hele dagen i
  desember–januar, da sola ikke kommer høyere). Om dagen er kostnaden null. Hver effekt for seg (`?himmel=0`, `?gyllen=0`) fjerner
  bare 1–3 ms, så det er summen av normalen fra dybden (vegg-gløden) og himmelen. Fable avgjør om stoppregelen skal leses på
  telefonprofilen (slik LIV 1 målte F1) eller også på desktop.
- **F2 på maskinen ved lav sol:** 24,6–25,1 % (grensen er 25 %), som for skyene i LIV 1. Telefon 19 %.
- **Gestmålingen (F1 slik LIV 1 målte den) er ikke gjort rent** på grunn av lasten på minien. Tallene står i `maaling/f1-*.log`.
- **Prøvd og forkastet:** normalen fra `dFdx/dFdy` i blekkpasset ga null-normaler på ANGLE/Metal (vegg-gløden forsvant).
- **Ikke målt:** Vegars iPhone, ekte Safari, batteri/varme. Det er Fables mottakskontroll.

## Blink-test (regel 22), endelig bygg
- Dag: i ro 130,3, dra 128,8 → 127,0, hjem 127,0 → 130,2 (før: 130,3 … 130,3). Ingen hvite bilder.
- Lav sol (`?sol=ned&skyer=1`): i ro 90,0, dra 88,5 → 84,8, hjem 84,9 → 90,1. Ingen hvite bilder, ingen feil.

## Bilder (telefonformat, `bilder/`)
- `ark-soloppgang.png`: før | etter (tiltet) | etter (ovenfra). `ark-solnedgang.png`: samme for solnedgang.
- `ark-solglott.png`: midt på dagen ovenfra før | etter, tiltet før | etter.
- `ark-natt.png`: overgangen +6° → +2° → 0° → −2° → −4° → −7° (etter; før hadde ingen lav sol å vise).
- `steg1-6-solnedgang.png`: solnedgang etter steg 1, 2, 3, 4, 5, 6. `solhoyde-serie.png`: +14° til −8°.
- Enkeltbilder i `bilder/foer/` og `bilder/etter/`.

## Rettelse etter jury (CEO 20.11): blå kile i vannet ved soloppgang
- **Årsak (isolert med brytere):** forsvinner med `skyer=0`/`liv=0`, står med `gyllen=0` og `himmel=0`. Det er skyskyggen i solgløttet
  (01 `skygge()`), strukket langs sola av strålene (steg 5) til et langt rett bånd. Skyggefargen ved lav sol var (0,74, 0,74, 0,98), og med
  styrke 1,2 ble den ≈ 0,69 rødt / 0,98 blått: på blått vann elektrisk blått. Første gjetning (himmelen i papiret, 380–600 m) var feil og er ikke tatt med.
- **Rettet:** skyggefargen ved lav sol (0,76, 0,72, 0,88), fiolett og mørkere i stedet for blåere, og kanten mykere når gløttene er strukket
  (smoothstep ±0,05·strS). Dagbildet urørt (koden går bare ved lav sol / stråler). Ingen nye oppslag eller pass: F1/F2 som før.
- **Bilder:** `bilder/kile-foer-etter.png` (soloppgang tiltet før | etter, flat før | `straaler=0` | etter, solnedgang før | etter), `bilder/soloppgang-etter-kilefiks.png`.
- Skyskyggen ved lav sol endres overalt (opp/ned 13–21 % piksler > 8/255, også fordi skyene driver mellom bildene); solnedgangen ser lik ut.
