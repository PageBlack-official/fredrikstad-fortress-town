# FLETT 11 + OMRISS 4 (PAG-1896)

Ark (Street View, skråfoto) ligger lokalt i `rapport/flett11/ark/` og committes ikke.

## Del A: Bingsgata 17 (bnr-13416370), 6899bde
- **Døra:** den blå døra med lampe står i et lavt tilbygg øst for husets hjørne, utenfor FKB-omrisset. Der er en glippe på 2,2 m mot pb-3, uten omriss og uten matrikkelpunkt. Døra tegnes ikke og er ført i `ikke_uttrykt`.
- **Pipa:** u 4,55 → 3,85.
- **Vinduene:** typen er sprosser (2 × 3 ruter), og listverket 198/198/190 tegnes lys grå 146/155/158. Glasset er fortsatt blått, fordi glassfargen er felles i src/07.
- Forslag true.

## Del B: OMRISS 4
Koden ligger bare i `datalag.husark_deler`: `deler[].takarker` / `takvinduer` med `kant: [[x,y],[x,y]]` (u fra første punkt) og `u, inn, b, h, farge`.

| hus | gatefasader og ark | forslag | grunn |
|---|---|---|---|
| bnr-6242812 + pb-61 | Raadhusgaten, Færgeportgata: 1-k1a, 2-k1b, 3-v2h, 4-skraa | false | Mansard (knekk d 3,0 / z 8,7 fra DOM; skråfotoet mot S viser ingen knekk). Tre rader mot NØ og to etasjer langs Raadhusgaten stemmer nå, men NØ-enden blir gavl der skråfotoet viser valm. Valmet mansard finnes ikke i husarkveien |
| bnr-193868096 + pb-62 | Færgeportgata, Smedjegata: 1-k1a, 2-g1c, 3-v1bh | true | Vinduene mot Smedjegata er skalert 5,0/5,5 (målt mot pb-62s takfot). De øvre har overkant 4,81 under takfoten 5,0, som i g1c |
| bnr-13416060 Cicignongata 9 | Cicignongata, Bings gate: 1-k6a, 2-k7a, 3-skraa | true | Tårnet er et kvadrat på FKB-hjørnet (3,09 m). Spissen er målt i skråfoto mot W (14,7) og N (14,5) og satt til 14,6 (før 11,2). Tårnveggene står ca. 0,8 m over takfoten i fotoet og er ikke uttrykt |
| bnr-193868207 Gamlebyen Hotell | Voldportgaten, Rådhusgaten: 1-k4a, 2-k6b | false | Takarken (u 5,24) og takvinduet (u 3,54) er tegnet på fløya. Hinder 7 står: taket følger ikke mone_langs_xy på det skjeve omrisset |

Med de fem arkene godkjent i kopi:
- Regel 52 er grønn (86, 349 hus) og regel 48 grønn. dom_sjekk er OPPFYLT.
- Regel 44 har 5 blanke frie vegger uten lesning (0 uten kopi). Vinduene over takfoten på Færgeportgt. 81 er borte.
- På grenen er kartet byte-likt med del A.
