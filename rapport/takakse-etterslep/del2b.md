# PAG-1952 DEL 2 (CEO-valg a, 27.11): Torvgata 62 (bnr-193868274) delt med deler[]

**Endret:** `kilder/husark/bnr-193868274.json` og linja for huset i `kilder/husregister/utfylling-v39.json`. Vinduene i arket og takakse-koden er ikke endret.

## Arket
- **Hovedkroppen** er omrisset minus delen (`datalag.husark_hovedkropp`). Det gir SEFRAK-kroppen 9,6 m fra SØ-langsida mot Torvgata, 24,4 m langs gata og 25,7 m langs NV-sida. Hovedkroppen har saltak med `mone_langs_xy` = langsida (83,13; 23,27 → 96,87; 43,42). Takfot 4,0 og møne 7,0 er som før.
  - Lengden er omrissets, ikke SEFRAKs 26,0 m. Gavlen og NØ-enden står der FKB har dem.
- **Del 1** (`bnr-193868274~1`): tilbygget mot gården (hakket u 8,2–11,4) og resten av FKB-omrisset utenfor SEFRAK-kroppen (29,6 m²).
  - Typen er hus med flatt tak og takfot 2,2. Flatt tak står i arkets `ikke_uttrykt` (skråfoto mot Ø). Takfoten er DOM−DTM 1,8–2,8 i hakket, med lav sikkerhet.
  - Vegg og tak er ukjent og tegnes i husets farger. Veggene står som ikke sett (gjerdet).
- **Utfylling-v39:** de ni gjettede vinduene på den usette NV-veggen sto på den gamle FKB-linja, som nå er tilbyggets yttervegg. De stakk over tilbyggets tak, og regel 52 ga FEIL («står på en vegg arket leser»).
  - `verktoy/utfylling_v39.py`, kjørt med den nye geometrien, gir 0 elementer for huset. Bare den linja er tatt inn (`godkjent_ulest`, `antall_ulest` 205 → 196).
  - Verktøyet ville også endret `hus` for 13 andre hus. Det er etterslep og er ikke tatt med.

## Tall (bygd i vinduer-2411 = rask-samlet d27e6288 + denne commiten)
- th for hovedkroppen: **0,626** (før 0,498). (7,0 − 4,0) / 4,8.
- Gavlvinduene (z 5,42, h 1,25, topp 6,045). Takflaten er målt 0,4 m innenfor veggen:
  - u 4,95: takflate 6,57, margin **0,53 m** (0,43 med regelens 0,1)
  - u 6,70: takflate 6,37, margin **0,33 m** (0,23 med regelens 0,1). Før: −0,26.
- Regler:

| | før (d27e6288) | etter |
|---|---|---|
| 44 | 1 FEIL | 0 FEIL |
| 48 | 0 FEIL | 0 FEIL |
| 52 | 0 FEIL | 0 FEIL |
| dom_sjekk | OPPFYLT | OPPFYLT |

- `ut/enkel/index.html` mot /rask d27e628 (`diffhus.py`): 511 → 512 bygg.
  - Bare `bnr-193868274` er endret: p, tak2, gavl2, th, vind (−9 v39), piper (z 6,72/6,80 → 6,63/6,50, pipene står på det nye taket) og husark.
  - Nytt bygg: `bnr-193868274~1`.
  - Ellers skiller bare meta kilde, rask-merket og hus=-skriptet fra rask.sh (som i del 1).
- Bildetid dra (PW_GPU, RUNDER=5): 23,9–24,0 ms før og 23,9 ms etter. Last-testen er ren.

## Funn som ikke er rettet: DOM sier at taket er bredere
DOM−DTM tvers over (`prof.py`, u 2–22) har toppen ved v ≈ 5,25 m fra SØ-langsida og faller symmetrisk ut til ca. 10,5 m. Det samsvarer med FKB-bredden, ikke med SEFRAKs 9,6.
- Fotoet (k2) støtter 9,6: gavlvinduene står symmetrisk under spissen, gavlen er lest til 9,7 m langs veggen, og midten ligger 4,7 m inn.
- Med DOM-bredden blir th 0,57. Vinduet ved u 6,7 får da ca. −0,03, og regel 44 blir rød igjen.
- Valget av SEFRAK-bredden er CEOs (27.11). DOM-avviket må avgjøres av Fable eller Vegar hvis det skal følges opp.

## Foto | modell (lokalt, ikke i git)
- `ark/bnr-193868274-gavl-k2-foer-etter.jpg` er hovedarket: k2 nov. 2020 (SlfKLAqe…) slik det var og vannrett (pitch 88,5, fov 93, heading 17,7). Modellen er tegnet før og etter fra samme sikteakse, 0, 4 og 8 m bak kameraet, det vil si 5, 9 og 13 m fra gavlen.
  - På 5 m klipper nærplanet. På 9 og 13 m står gavlspissen midt over gavlen som i fotoet, og begge gavlvinduene står under takflatene.
  - Før lå spissen forskjøvet mot NV, rett over det ene gavlvinduet.
- `ark/bnr-193868274-gavl-foer-etter.jpg`: v2 mai 2024 (4,5 m) ser langs langsida. Modellkameraet havner foran gavlen (Googles posisjon), så dette arket brukes ikke til gavlen.
- Standpunktene står i `stand-k2.json`. Gatekamera: `verktoy/gatekamera.mjs`.
