# PAG-1952 DEL 2: regel 44 på bnr-193868274 (Torvgata 62) – STOPPET, krever avgjørelse

Ingen endring i arket. Bestillingen («hus.takform med mone_langs slik at _husark_tak gir th 0,59») kan ikke oppfylles uten å endre
koden eller arkets mål:

1. **`mone_langs` endrer ikke rammen.** I `datalag._husark_tak` setter `mone_langs`/`mone_langs_xy` bare `k['langs']`. Rammen
   (th-retningen og kroppens bredde) kommer fra `tak_enkel.kropper(P, None)` = `hovedretning(P)`, som arket ikke styrer.
   - ny kode: `{form: sal}` og `{form: sal, mone_langs: langside}` gir begge th 0,498 (rammen 55,3°, kroppen 27,04 × 12,06 m).
   - `mone_langs: gavl` gir th 0,222 (mønet på tvers, feil hus).
2. **0,59 har aldri kommet fra `_husark_tak`.** 0,59 står i registerets `tegning.bygg` (takfot 3,4, tmax 6,365, før arket).
   Den gamle `tak_enkel` (b79d03e^1) med arkets takfot 4,0 og møne 7,0 ga th 0,471 (rammen 58,4°, 26,45 × 12,73 m).
3. **Hva som gjorde regelen rød:** ny ramme flytter mønet. Margin i_gavl (takflate − 0,1 − vindustopp 6,04), vinduet u 4,95 / u 6,7:
   - gammel kode: +0,71 / +0,19 (grønn)
   - ny kode:     +0,58 / −0,26 (FEIL)
   - rammen 55,7° (langsida eksakt): +0,60 / −0,25; 62°: +0,39 / +0,59; 69,9° (vinkelrett på gavlen): −0,14 / +0,46
4. **Omrisset er ikke huset alene.** SEFRAK 0106-1105-136: 26,0 × 9,6 m, vanlig saltak. Omrisset (9 punkter) tar med tilbygget mot
   gården (står i `ikke_uttrykt`), så kroppen blir 12 m bred, og mønet havner ca. 1 m mot NV. Med 9,6 m bredde blir th ca. 3,0/4,8 = 0,625.

## Veier (ikke valgt, krever avgjørelse)
- a) `deler[]` i arket: hovedkroppen 26 × 9,6 m med `mone_langs_xy` + tilbygget som del. Endrer bare arket, men er en ny omrissdeling
  av et godkjent ark (ny godkjenning).
- b) Kodeendring i `datalag._husark_tak` (ikke takakse.py): `takform.retning`/`mone_langs` setter også rammen. Alene gir det
  ikke grønt (55,7° gir −0,25); må kombineres med a) eller en midtlinje på gavlen.
- c) Godta FEIL-linjen i 44 til a) er gjort.

## Foto | modell
`ark/bnr-193868274-v2-foer.png` (lokalt, ikke i git: Googles vilkår). Fotoet (mai 2024, fra hjørnet Torvgata/Rådhusgata) viser de to
gavlvinduene godt under takkanten. Modellbildet er klippet av kartets nærplan (panoramaet står 4,5 m fra veggen) og viser ikke gavlen.
Etter-bilde finnes ikke, fordi ingenting er endret.

Verktøy: `~/sot-maskin/takakse-etterslep-verktoy/gavl44.py` (margin per takform, gammel/ny tak_enkel), `prov_tak.py`, `diffhus.py`.
