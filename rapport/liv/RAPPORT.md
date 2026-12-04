# SOT LIV 1: fryst bybilde + livlag, trinn per enhet (PAG-1703)

Bestilt av Vegar 19.11.2026, regi Fable, utført av Studio 19.11 fra kl. 15.15 (Vegar: «start nå»). Gren `liv-1911` fra
`gate/voldport-1411` @ 6a39e40 (v40), worktree `~/sot-maskin/liv-1911`. **Ikke publisert:** runen hadde ingen GitHub-tilgang,
så `sh rask.sh` er ikke kjørt.

Alle tall er målt på Mac minien med ekte skjermkort (`PW_GPU=1`, ANGLE/Metal), før og etter på samme maskin. **De er ikke et
løfte om telefonen** (LESMEG 19.11: MSAA slo motsatt vei der). «Telefon» betyr Playwrights iPhone-profil (390×844, DPR 3,
berøring, MSAA 2) på minien. Fable måler på Vegars iPhone før noe går videre.

## Formelen og hvordan den er målt
- **F1** `verktoy/mobil_maal.mjs` (iPhone-profil, CPU-struping 4×, ekte fingergester, 4–5 runder, median). Bare fulle bilder telles
  (livbildene skilles ut med `l` i `window.__logg`; nytt felt `full_snitt`/`full_kall`). Tegnekall i et fullt bilde også målt fast
  (samme kamera, `verktoy/liv_maal.mjs`, `?frys=0`).
- **F2** `verktoy/liv_maal.mjs`: (a) 3 s i ro i hjemmevisningen, tellere `window.__pt.pass3d` og `livBilder`. (b) kartet tvinges
  til å tegne hvert rAF i 4 s, med `window.__maal='les'` (én piksel leses etter hvert pass, siden `gl.finish` ikke venter på
  ANGLE/Metal) og nettleseren uten vsync-tak. Livbilde mot fullt bilde fra `?frys=0` (dagens vei), samme side og kamera.
  Maskin = 1280×720 DPR 2 (lerret 2560×1440), telefon = iPhone-profilen.
- **F3** `verktoy/liv_maal.mjs` + `verktoy/liv_bilde.py`: fast vanntid (`?t=5`), skjermbilde av livbildet (frys) mot et fullt bilde
  (`?frys=0`), hjem + nær. Livets egne piksler = forskjellen mellom to fulle bilder med `?t=5` og `?t=6`, utvidet 2 px. Avvik =
  > 8/255 i en kanal. `blank` sjekker at lerretet ikke er tomt (en skyggelegger som ikke kompilerer). Overgangen ro ↔ bevegelse:
  `verktoy/blink-test.mjs` før/etter.
- **F4** `window.__livTrinn()`, linja «liv:» i `?d=1`.

## Én rad per steg

| Steg | Commit | F1 bevegelse (fulle bilder, median) | F2 ro | F3 samme bilde | F4/F5 |
|---|---|---|---|---|---|
| 0 Frys + vann og kaiskum (+ fergene i livlaget) | 222bd57 | dra 18,6 → 18,8 ms (×1,01), klyp 14,5 → 14,1 ms. Tegnekall i fullt bilde 410 → 410 (fast kamera) | 3D-pass i ro: **0** på 3 s (før: 11–14). Livbilde/fullt: maskin 31,7/136,4 ms = **23 %**, telefon 11,2/75,5 ms = **15 %** | utenfor liv **0,0018 %** (maskin) / 0,0017 % (telefon); blinktest lik før/etter (130,3 … 130,2) | `?frys=0` av |
| 1 Trinnmåling | 14501bf | dra 18,9 ms (×1,02), klyp 13,4 ms | uendret (kode bare i oppvarmingen; 5 livbilder ≈ 40–100 ms ekstra før introen) | uendret | maskin 2560×1440: 20 ms × 30/s = 62 % → **trinn 1**; telefonprofil 7 ms × 10/s = 7 % → **trinn 2**. `?liv=0/1/2` overstyrer |
| 2 Vind fra MET | 1d56464 | dra 19,0 → 19,7 ms (×1,04), klyp 14,0 → 13,3 ms | maskin 32,9/137,6 = **24 %**, telefon 12,4/77,4 = **16 %** (`?vind=8,225`) | **0,002 %** | MET gir nå 1,3 m/s fra 317°. `?vind=0` av |
| 3 Skyskygger | 9a42466 | (målt samlet med 4, se under) | maskin 34,5/138,4 = **24,9 %**, telefon 12,3/76,0 = **16 %** | **0,002 %** | trinn ≥ 1, bare «delvis skyet». `?skyer=0/1` |
| 4 Røyk under 5 °C | 118bfc0 | steg 2–4 med skyer, røyk, vind på: dra 19,0 → 19,0 ms (×1,00), klyp 14,0 → 13,4 ms | telefon (røyk på) 11,9/76,3 = **16 %**; maskin (trinn 1, røyk av, skyer på) 34,5–35,4/138,1 = **25,0–25,6 %** | **0,002 %** | trinn 2. `?roeyk=0/1` |
| 5 Kjølvann | 771f228 | inngår i steg 6-målingen | ikke målt separat (koster bare når en ferge er i fart; vannets stoff, 0 tegnekall) | ikke målt separat (inngår i vannet) | trinn ≥ 1. `?kjolvann=0` |
| 6 Fugler | c073309 | alle effekter på (`?liv=2`): dra 18,8 → 19,0 ms (×1,01), klyp 13,6 → 13,1 ms; tegnekall 314 → 314, 208 → 209. Fast kamera: 410 → **411** (+1, punktlaget) | alle effekter: telefon 12,0–14,2/76,7 = **16–19 %**; maskin 35,3/139,6 = **25,3 %** | **0,002 %** | trinn 2. `?fugler=0` |
| 7 Båter som vugger | — | ikke gjort | | | **Hoppet over:** ingen båter i dataene (brygger.json har bare brygger, bygg.json ett båthus). Ikke funnet opp. |
| 8 Tårnuret | — | ikke gjort | | | **Hoppet over:** kirketårnet i src/06 har ingen urskive (ordet står bare i en kommentar). |

## Det som ikke holder rent
- **F2 på minien 2560×1440 med skyer på ligger på grensen:** 24,9–25,6 % mellom kjøringene (krav ≤ 25 %). Uten skyer 23–24 %.
  Skyene koster ~2 ms i sluttpasset på 3,7 MP (tredje oktav fjernet, ga ~1 ms). Telefonprofilen ligger på 15–19 % med alt på.
  Minien får trinn 1 (skyer og kjølvann, ikke røyk og fugler) med dagens budsjett.
- **Frysebildet koster mer enn et fullt bilde** (maskin 165–169 ms mot 136–140): ett 3D-pass + livmasken + livbildet. Det skjer én
  gang per stopp, ikke per bilde.
- **Trinnmålingen er følsom for annen last på skjermkortet:** under en parallell måling fikk minien trinn 0. Tester som skal se en
  effekt, setter `?liv=2`.
- **Steg 5 (kjølvann)** er sett i bilde (`bilder/kjolvann.png`, ferga i fart med `?fergetid=12:00:20`), men F2/F3 er ikke målt med
  ferga i fart.
- **Ikke målt:** Vegars iPhone, ekte Safari, batteri/varme. Det er Fables mottakskontroll.

## Valg Regien ikke sa noe om
- **Ferga ble liv i steg 0.** Byferga går ~40 % av dagen; uten ferga i livlaget ville bildet sjelden blitt fryst (målt: 3D-passet
  kjørte 9 av 12 bilder i ro mens den gikk). Fergene skjules i frysepasset og tegnes oppå hvert livbilde.
- **Streken bare nær livet.** Første versjon kjørte streken over hele bildet i hvert livbilde: 47 % av et fullt bilde. Livmasken
  (vannet + 8 px) og fergenes rektangler tok det ned til 19–23 %.
- **Røyk og fugler som punktlag etter FXAA**, ikke trekanter i 3D-passet: ett tegnekall for begge, likt i fart og i ro, dybden
  sjekkes i skyggeleggeren. Fuglene er en tegnet V i punktet, ikke instanserte trekanter.
- **Skyskyggene i sluttpasset (FXAA)**, ikke i streken: FXAA kjøres over hele bildet i hvert bilde uansett, så skyene koster ingen
  tegnekall og ingen ny strek. Den gamle `STIL.sky` er ikke slått på.
- **Budsjettet for trinnet følger pekeren** (berøring/mus), ikke modellen. Begrunnelse: batteri og varme i hånda.

## Bilder
`bilder/foer-*.png` / `bilder/etter-*.png` (bilde.mjs hjem + elva, bilde-mobil.mjs), etter med `?vind=6,225&skyer=1&roeyk=1&liv=2`,
fast vanntid og fergetid. Utsnitt per effekt: `skyer-hjem.png` + `skyer-diff.png`, `roeyk-utsnitt.png`, `kjolvann.png`,
`fugler-utsnitt.png`. F3-diff steg 0: `f3-steg0-maskin-hjem-diff.png` (rødt = avvik utenfor liv). Rådata: `maaling/`.

## Lenke
Ikke publisert (ingen GitHub-tilgang i runen). Når `sh rask.sh` er kjørt fra worktreet: https://pageblack-official.github.io/fredrikstad-fortress-town/rask/?d=1
