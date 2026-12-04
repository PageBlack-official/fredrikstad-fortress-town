# DØRER 1 (PAG-1917), 26.11.2026 – Studio

Oppdrag (døgnvakta 26.11): leste fasader som stoppet på for dårlig kilde. Prøv alle dører før «usett», og godkjenn etter TEGN USETT 1-regelen (lest eller usett-blank) når presisjonen holder.

## Godkjent

| hus | lest (kilde per fasade) | usett |
|---|---|---|
| Hovedvakten bnr-193870325 | **Ø** hele veggen: Street View d2b mai 2024 (23 m, 31°, homografi fra fire hjørner), kontroll d2a mai 2024 innen 0,25 m, høyder k2i nov. 2020. Før var bare midtpartiet lest (u 8–28). Nye elementer: buen og rista ved S-hjørnet, vinduene ved u 6,2 og 30,2. Den gamle lesningen satte porten og nabovinduet kant i kant, men 2024 viser en glippe på 0,7 m. **V** hele veggen: fire panoramaer aug. 2010 på 2,8–4,4 m, vinkelrett (L0_00–03), kjedet på felles dører og vinduer og strukket ×1,054 til omrisset (u ± 0,5); skråfoto mai 2024 mot E viser veggen i skygge. **N**-gavlen: d1b aug. 2010 frontalt, kontroll d1a okt. 2019 og skråfoto mai 2024 mot S. **S**-gavlen: d3a apr. 2010, kontroll skråfoto mai 2024 mot N | ingen |

Ikke uttrykt: bordkledd S-gavl og teglgavl i N (arket har én veggfarge), teglomramming, og pipene (kartet har modellens fire piper; fotoene viser to på V-siden og ingen i S-enden).

## Holdt tilbake
Se usett.csv (dørene som er prøvd, og hva hver ga): Sanitærhuset og fem Isegran-hus (Kullboden, Kabelmagasinet, Widdingstua, Annekset, bnr-193867472). Bakgårdshusene som er lest ovenfra, er ikke prøvd i denne runden.

## Regler
- Før (19ba656, dorer1-bygg): 44 OK, 48 OK, 52 OK, dom_sjekk OPPFYLT, 92 godkjente.
- Etter (Hovedvakten godkjent): 44 OK, 48 OK (4931 vinduer), 52 OK («alle 29 elementer … tegnet»), dom_sjekk OPPFYLT, 93 godkjente.

## Bildetid
Dra med PW_GPU=1, før = live /rask 08a9c55, etter = dorer1-bygg. Maskinen var belastet (Finder 112 % CPU, load 5).
- Runde 1 (3 runder): før 28,9 / 33,8 / 24,8 ms, etter 33,8 / 38,3 / 25,2 ms.
- Runde 2 (5 runder): før 24,8 / 36 / 30,3 / 31,4 / 30,3 ms, etter 41 / 27,6 / 32,2 / 30,1 / 29 ms.
- Median over alle åtte: før 30,3 ms, etter 31,2 ms (×1,03).

## Ark (ark/)
Foto | modell per lest fasade: `-1-d2b` (Ø), `-2-L0_02` og `-3-L0_03` (V), `-4-d1b` (N), `-5-d3a` (S). Rettet etter lesing: rista var lys og ble mørk; den buede døra på V-siden ble tegnet hvit med glassruter og er nå ført som port_rund i mørk oliven.
