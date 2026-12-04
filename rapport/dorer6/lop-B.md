# DØRER 6, løp B (PAG-1975): bnr-193868029, bnr-193867987, bnr-193867952

`date`: start 19:36:54, slutt 19:48. Tre hus lest om hverandre (ca. 4 / 3 / 3 min). Ingen commit.

## Utfall: 0 av 3 godkjent

| hus | godkjent | grunn |
|---|---|---|
| bnr-193868029 Færgeportgata 85 | nei | **Geometri.** NØ-veggen k4 (24°, 3,6 m) er nå sett: rett på fra Færgeportgata i apr. 2010, okt. 2018, okt. 2019, okt. 2022 og mai 2024, på 9–10 m og 6–22° (q0c, q0d og q0h). Den viser nabouthuset bnr-193868665 (SEFRAK -223, laftet): en værslitt panelgavl med et lite vindu, og den lave mellombygningen med porten «85». Omrisset legger k4 med spissen k4/k5 1,4–2 m inn i uthusgavlen. Porten «85» står i arket på gavlen, u 10,3, utenfor hjørnet. Taket tegnes oransjerødt, mens foto og skråfoto viser gråbrunt. |
| bnr-193867987 Raadhusgaten 18 | nei | N-veggen k3 (12°, 3,4 m) er usett. Ingen av de 108 panoramaene er fri. Skråfoto mot S viser bare toppen av nordsida over et lavere nabotak. Kontroll: takarken med tre vinduer mangler, og det åpne hjørnet er en geometrisak. Veggen tegnes mettet gul (225/176/88) mot fotoets 230/209/175. Fargen er Vegars fra Street View 2026 og er ikke endret. |
| bnr-193867952 Voldgt. 11 | nei | Geometri som i MÅL USETT 3: SV-fasaden står i pb-59, huset er et vinkelhus med valmet ytterhjørne, og takformen mangler. Gårdsveggen k6 (29°, 5,9 m) er fortsatt usett. Skråfoto 2024 viser den i slagskygge. |

## Dører som ga noe nytt
- Færgeportgata 85: Street View fra 2010 til 2024 rett på k4. Kalkylen hadde «– (hus)». Funnet er at veggen tilhører nabouthuset.
- Ingen andre dører ga noe nytt. Vegars bilder og Dropbox ga 0 treff for Færgeport, Voldgat og Raadhus/Rådhus. Askeladden ga 0 treff. Kvartaltegning 6 har bare gatefasadene.

## Feil i dorer6.py (gjelder alle løp)
- `fri_n` sjekker bare andre omriss, ikke husets eget. For Voldgt. 11 var alle 23 «frie» panoramaer på gatesida, og de så gjennom huset (11–18 m). For Færgeportgata 85 sto 4 av 9 skudd bak eget hjørne (3–6 m).
- Sjekk med eget omriss (buffer −0,05) før et «fritt» skudd regnes som en dør.

## Svart panorama
- CIABIhCRKg9_GonMFFqvhYpb6sPK (juli 2025) er fortsatt svart (q0a). Det står ikke i sv_borte.json.

## GEOMETRI
- bnr-193868029: grensa mot bnr-193868665 (k4/k5-spissen), og hvor porten «85» står.
- bnr-193867987: det åpne hjørnet under 2. etasje og takarken (hus.takarker).
- bnr-193867952: pb-59-fasaden, valmet ytterhjørne (deler[]) og takformen.

## Ark (lokalt i rapport/dorer6/ark/)
- bnr-193868029: 1-v0h, 2-v6h (nærplanet klipper; panelet 7 m bak), 3-q0d og 4-skraa.
- bnr-193867987: 1-v6h, 2-v7h og 4-skraa.
- bnr-193867952: 1-v6h og 2-q0i.

## Endrede ark
`kilder/husark/` for de tre id-ene: godkjent (ja/forslag false, dato, av, grunn), `ikke_uttrykt` og `felt_kilder`. For bnr-193867987 er `vegger_ikke_sett` satt til 12°. Ingen geometri eller farge er endret.
