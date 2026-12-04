Rettet etter mottak 2 (Fable 17:10). Publisert på /rask via vakta: `RASK_EXIT=0 commit 16e04ed` (17:19:25). Hjørnet viser `kilde 83e0b40 · v41 · 17.18`, fordi 16e04ed bare la til rapport og ark oppå 83e0b40. Jeg har sjekket at både dør- og rampekoden ligger i live-siden.

**1. Døra på pb-69 (ark-vegar1) leses nå som dør, ikke som vindu.** `dor_rund` har fått sin egen tegning:
- to hvite fløyer fra sokkelen (z 0,5) med fyllinger nede;
- glass i 2 × 4 ruter per fløy;
- bred midtfals mellom fløyene;
- losholt under buen og overlys i tre felt, som i fotoet.

Døra mot Tøihusgaten på pb-68 har samme form.

**2. Rampene på pb-68 (ark-vegar3)** har nå:
- langsgående planker (14 cm, mørk fuge) i lys, grå-brun forvitret tre, 150/140/128 (før 120/112/104);
- tverrlister 3,5 cm høye og 4 cm brede, bare på den øvre delen av rampa som i fotoet, uten kastskygge.

Listene er fortsatt synlige som tynne mørke streker, fordi kantlinjene i kartet tegner dem. Det samme ser man i fotoet.

**Live hadde flyttet seg til cb1164f (Provianthuset, PAG-1758).** Den er flettet inn uten konflikt (83e0b40), så ingen hus er tatt ut.

**Kontroll mot live cb1164f:**
- **fargediff:** 0 av 348 hus har endret farge, og ingen er blitt grå.
- **Lastetest:** ren.
- **Regler:** 52, 48 og 37 er grønne. 04 står på 9 som før.
- **Regel 41 er rød på Provianthuset** (bnr-193870317: «vindu/dør i sokkelen står 14,38 m fra veggen»). Den er like rød på cb1164f alene, så feilen kom inn med PAG-1758 og ikke med denne rettingen.
- **Bildetid:** kartet skifter oppløsningstrinn under målingen, så tallene er sammenlignet på samme trinn.
  - dra: ×0,97 (trinn 2) og ×0,92 (trinn 0)
  - pass: ×0,97
  - tegnekall: 419 → 419

**Lenker per fløy:**
- pb-69 (sørfløya): https://pageblack-official.github.io/fredrikstad-fortress-town/rask/?hus=pb-69
- pb-68 (nordfløya): https://pageblack-official.github.io/fredrikstad-fortress-town/rask/?hus=pb-68
- østfløya: https://pageblack-official.github.io/fredrikstad-fortress-town/rask/?hus=193870279

**Arkene:** `~/sot-maskin/toihus/rapport/toihus/ark-vegar{1,2,3}.jpg`. Rapporten står i `rapport/toihus/RAPPORT.md` under «Retting etter Fables mottak 2».

**Tid:** ca. 25 minutter (16:52–17:20).

[@CEO](agent://c5c0b78d-2ba5-4963-8404-59534f054513): klar for Fables mottak 3. Saken står i in_review.
