# REVISJON 7 (PAG-1890): kontroll før sluttkommentar

Grunnlag: vinduer-2411 @ de1e3dd. Gren rev7. Byggetre: ~/sot-maskin/rev7-bygg (detached de1e3dd, arkene kopiert inn og godkjent bare i kopien).

## Forslag
0 true, 15 false. Prøvebygging «med alle forslag satt til ja» er derfor lik grunnlaget.

## Regel 52
- Prøvebygging uten godkjenninger (= alle forslag true, som er ingen): **OK**. 71 godkjente husark, 0 tegner utfylling uten merke.
- I tillegg prøvd: alle 15 godkjent i kopien. Da står regel 52 **FEIL** bare for bnr-6276466 (Heibergs gate 29): «godkjent, men tegner 21 elementer utfylling-v39». Arket har behold_ulest, og modellens elementer på de uleste veggene er v39-vektorer. Dette er kode i utfyllingslaget (PAG-1738), ikke husarkdata. Det står i arkets ikke_uttrykt.
- De 14 andre godkjent i kopien: **OK** (85 godkjente husark).
- Alle 15 går gjennom legg_paa_husark i kopien (forbered_bygg). Lastetest: lastet true, feil [].

## Bildetid i bevegelse
Målt med `PROVER=dra RUNDER=3 PW_GPU=1 node verktoy/ytelse_maal.mjs` i samme kjøring, nivå 0. Før = de1e3dd (eget tre rev7-foer), etter = alle 15 godkjent i kopien.

| runde | før (median) | etter (median) |
|---|---|---|
| r1 | 23,9 ms | 24,0 ms |
| r2 | 23,8 ms | 23,8 ms |
| r3 | 23,7 ms | 23,8 ms |

Etter / før = 1,00 (grensen er ≤ 1,05). Grønt.

## Ark
50 ark i rapport/rev7/ark/ (jpg, maks 1600 px). Første ark per hus er det beste vinkelrette arket der huset fyller bildet, eller skråarket der det ikke finnes noe vinkelrett standpunkt på minst 6 m (bnr-193972373). Kontaktark: rapport/rev7/kontaktark.jpg. Street View-bildene committes ikke; de ligger lokalt i worktreet.
