# OMRISS 3 (PAG-1894, del B): kodehinder 1 og 2 fra OMRISS 2

Koden ligger bare i husarkveien i datalag.py (deler[] og takene). Ingen ark er godkjent. Med det som er godkjent i dag er kartet byte-likt (`ut/server/data/by.json` før/etter = 0 bygg endret).
Ark (Street View, skråfoto) ligger lokalt i `rapport/flett10/ark/` og committes ikke.

## Kode
1. **`deler[].type: "inn"` med `fra: <id>`** legger omrisset til et annet bygg TIL hovedkroppen:
   - Hovedkroppen blir unionen, med arkets takfot, møne og takform over alt (`datalag.husark_legg_inn`).
   - Bygget `fra` skjules (`skjul`, `innlagt_i`) og tegnes ikke fra sitt eget ark (`bygg_fra_arkene`, `datalag.husark_inn`).
   - Fasaden fra stripa flyttes inn i arket (nøkkelen `fra_ark` på fasaden).
   - Som før gjelder det bare godkjente ark.
2. **`takform.form: "pyramide"`** (på en del eller en hovedkropp) gir én trekant fra hver omrisskant til toppen (`topp: [x, y]`, ellers midtpunktet).
   - Mønet er toppen, og det er ingen gavler.
   - `tegnet_takform` leser n trekanter som pyramide (før: bare 4).

## Med arkene godkjent i kopi (flett10-bygg)
- Regel 52: grønn, 84 godkjente. Registeret har 349 hus, fordi pb-61 og pb-62 er skjult.
- Regel 48: grønn. dom_sjekk: OPPFYLT. Lastetest: OK.
- Regel 44: 7 FEIL-linjer (4 i dag). De tre nye:
  - Cicignongata 9: vegg 6°, 3,2 m.
  - Færgeportgt. 81: vegg 36°, 4,8 m, blank uten lesning.
  - Færgeportgt. 81: 2 vinduer over takfoten. Gavlvinduene fra pb-62 står opp til 5,3 m, og takfoten er 5,0.
  - Vinduene over takfoten må rettes før godkjenning. På de blanke veggene legger utfylling_v39.py elementer når arket godkjennes.

## Per hus
| hus | gatefasade | ark | forslag | grunn |
|---|---|---|---|---|
| bnr-6242812 + pb-61 (hvitt hjørnehus, Raadhusgt./Færgeportgt.) | Raadhusgaten, Færgeportgata, hjørnet | 1-k1a, 2-k1b, 3-v2h, 4-skraa | false | Ett hus og ett tak uten trinn. Takfot 6,4 og møne 10,4 etter DOM tvers inn fra Raadhusgaten. Skråfoto mot S viser tre etasjer og valm mot NØ, mens gatebildene viser to etasjer langs Raadhusgaten. Én takfot og én takform kan ikke gi begge (SEFRAK: mansard) |
| bnr-193868096 + pb-62 (Færgeportgt. 81) | Færgeportgata, Smedjegata | 2-g1c, 3-v1bh, 1-k1a, 4-skraa | false | Valmen går i ett over SØ-enden. Mot Smedjegata ses 2 av 4 gavlvinduer, fordi den grå naboen dekker høyre halvdel. Det er også 2 vinduer over takfoten |
| bnr-13416060 Cicignongata 9 | Cicignongata, Bings gate | 1-k6a, 2-k7a, 4-skraa | false | Tårnet med pyramide står på hjørnet. Bredden er [GJETTET], og toppen er satt til 11,2 (DOM). Spiret er lavere enn i skråfotoet, og ingen gatebilder viser toppen |
| pb-61, pb-62 | – | – | false | Lagt inn i arkene over. Skal ikke godkjennes for seg |

Hindrene 3–7 fra OMRISS 2 er ikke rørt.
