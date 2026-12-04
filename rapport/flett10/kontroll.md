# FLETT 10 (PAG-1894, del A): godkjenninger, utfylling_v39, regel 44, Bingsgata 17

Bestilt av Fable 25.11 23:40. Base a154a4c på vinduer-2411. Ark (Street View) ligger lokalt i rapport/flett10/ark/ og committes ikke.

## 1. Smedjegt. 89 (bnr-193868126): biten på 1,6 m i SV-enden
- Matrikkel/FKB-omrisset: biten (11,45 m²) ligger i sin helhet i omrisset til bnr-193868126, og 0 m² ligger i bnr-193868134. Rå `data/bygg.json` gir det samme.
- Matrikkelpunktet for 193868126 står 0,9 m fra biten. Punktet for 193868134 står 9,8 m unna. Ingen andre bygningspunkter er nær.
- SEFRAK -243 (Smedjegt. 89) sier 10,4 × 6,0 m, og omrisset er 10,9 m langs gata.
- Naboen 193868134 er SEFRAK -245 «Hovedbygning, Kirkegt. 32A» (1 etg., 16,8 × 9,6), med et L-formet omriss 34,8 m langs Smedjegata.
- DOM − DTM 5 m inn fra gata: 8,2–8,7 i 193868134 fram til FKB-linja, og 6,8–7,2 over biten, som i resten av 89. Taket bryter ved FKB-linja, ikke 1,6 m inn (`flett10-verktoy/prof_strip.py`).
- **Konklusjon: biten hører til 89. Godkjent.** Naboutseendet (grått panel) i deler[1] er det fotoet viser; høydene ligger nær 89s egne (5,3/8,4 mot 5,1/8,3).

## 2. Godkjent (av Fable, 2026-11-25)
bnr-6276466 Heibergs gt. 29, pb-67 rådhusets nordfløy og bnr-193868126 Smedjegt. 89. Grunnen = OMRISS 2-grunnen + «Fable mottak 25.11 23:40: ark 1 lest».
- pb-67: hjørnet mot Kasernegaten står som [GJETTET] i grunnen og i `deler[0].felt_kilder.hjorne_kasernegaten`.
- pb-67: `deler[0].felt_kilder.vegger` har nå retningene. Utsiden mot gatene (307°, 22°) er sett. Innsiden (127°, 202°) er ikke sett.

Godkjent totalt: 78 → 81.

## 3. Bingsgata 17 (bnr-13416370): fargene rettet, ikke godkjent
| | foto | ark før → nå | tegnes før → nå |
|---|---|---|---|
| tak | v5h teglets solside 236/191/170; skråfoto mot N i sol 193/147/119 | 158/136/128 → 164/128/116 | 172/119/90 brun → 189/104/56 oransjerød |
| vegg | v5h 146/148/159 (gatefasaden står i skygge i alle bilder; ingen solbelyst vegg) | 240/240/242 → 248/240/232 | blåhvit → 221/218/209 hvit |
| pipe | v5h 68–83/66/77–79 mørk tegl | (ingen) → hus.piper farge 80/66/64 | 204/98/82 knallrød → 71/50/49 |

Nytt ark 1: `bnr-13416370-1-v5h.jpg`. Forslag true (grunnen står i arket). Pipa står ca. 0,5 m lenger til høyre enn i fotoet. Fable avgjør i neste mottak.

## 4. utfylling_v39.py
Uendret skript, kjørt med de tre godkjenningene, la v39 på vegger som arket sier ikke er sett:
- Torvgt. 67 (bnr-193867855): +6 på 19° og 295°;
- Rosinggården (bnr-193868282): +8 på 203°.

Rettet: `vegglesning.vegger_godkjent` leser `felt_kilder.vegger_ikke_sett` (og `deler[].felt_kilder.vegger`). Står det grader, gjelder det de veggene (± 20°); står det ingen grader, gjelder det alle veggene uten lesning. `utfylling_v39.py` hopper over dem. Kjørt på nytt: Torvgt. 67 og Rosinggården 0.

Diff i kartet (by.json a154a4c → etter), vinduer/dører per hus:
| hus | før → etter | hva |
|---|---|---|
| bnr-193868126 Smedjegt. 89 | 9 → 13 | godkjent: arkets 13 (+13/−9 modellens) |
| bnr-6276466 Heibergs gt. 29 | 28 → 26 (+1 i karnappen ~1) | godkjent: arkets elementer; ingen v39 (alle frie vegger lest eller kort) |
| pb-67 rådhusets nordfløy | 7 → 4 | godkjent: v39 4 på den uleste NV-veggen (302°/308°) |
| bnr-193868673 | 8 → 13 | v39 +5 på uleste vegger (40°, 312°) |
| bnr-23730278 | 1 → 7 | v39 +6 på uleste vegger (69°, 163°, 250°) |
| bnr-13418292 garasjen | 9 → 1 | v39 over den leste takfoten (tillegg.hoyde) tatt ut av laget |
| bnr-193867855 / bnr-193868282 | uendret | «ikke sett»: ingen v39 |

## 5. Regel 44
Kodeendringen: delenes og hovedkroppenes «ikke sett»-vegger telles som ukjent, ikke FEIL. FEIL-linjer:
- a154a4c: 14. Lysthuset, 13414904~1, 193867928~1, 193868282~2, 193867855 ×2, 193868282, 193868673 ×2, 23730278 ×3, 13418292 (9 over takfoten) og 193867855~1 (porten).
- Etter: 4.
  - Lysthuset (fra før).
  - pb-67~1: plankeveggens to gatesider er sett og blanke, og en mur har ingen vinduer. Regelen skiller ikke mur fra hus.
  - bnr-13418292: 1 vindu over takfoten.
  - bnr-193867855~1: porten i mur-delen.
- 9 vegger står nå som «ikke sett etter arket».

## 6. dom_sjekk
OPPFYLT. Ark: `rapport/flett10/ark/bnr-193867855-1-v4h.jpg` (gavlen foto v4h | modell etter flettingen). Fable avgjør om endringen i dom_sjekk.py (959b977) blir stående.

## 7. Vaktene
- Regel 52: grønn, 81 godkjente.
- Regel 48: grønn (0 overlapp i 4 999 vinduer).
- dom_sjekk: OPPFYLT.
- Lastetest: OK.
- Bildetid dra (PW_GPU, 3 runder, samme kjøring): før 23,8 ms, etter 23,9 ms.
