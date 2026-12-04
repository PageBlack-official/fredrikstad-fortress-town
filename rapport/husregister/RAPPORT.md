# Husregisteret (PAG-1738), overgangen 22.11

Grenen `husregister` er laget fra hus-2011, og hus-2011 er flettet inn til og med 2b47869.

## Før og etter
| | før (hus-2011 2b47869) | etter | krav |
|---|---|---|---|
| godkjente husark like felt for felt | – | 5 av 5 (Ekserserhuset, Ved Torvet, Provianthuset, Bullgården, Arnesgården) | alle |
| vinduer, dører og porter i kartet | 5 071 | 2 227 | – |
| bildetid i bevegelse, dra (median av 3) | 20,5 ms | 20,4 ms | ≤ 21,5 ms |
| 3D-passet (median av 3) | 50,5 ms | 50,8 ms | – |
| tegnekall | 424 | 421 | – |
| regel 39, kjeden er stabil | rød | grønn | – |
| regel 52 | grønn (5 hus) | grønn (alle 349: ingen utfylling tegnet) | – |

Målt på minien med `PW_GPU=1 RUNDER=3 VARIG=8 PROVER=dra,pass node verktoy/ytelse_maal.mjs`, før og etter vekselvis i samme kjøring (ytelse.json).

## Registeret
Se status.md. Tilstand per hus: ferdig 0, ukontrollert 149, ukjent 200, rødt 0. Kontrollen kunne bare måle én fasade
(Ekserserhusets langside, grønn, median avvik 0,25 m). De andre bildene husarkene har, er tatt med vidvinkel eller er for skrå.

## Det som gjenstår
- Hvordan en vegg uten kilde skal tegnes (blank eller med regelvinduene merket «ukjent»). Vegar svarer i saken.
- Registeret som filer: kilder/husark/<id>.json for alle 349. Det gjøres når husark-kjøringene i PAG-1737 er ferdige, så de ikke kolliderer.
- Kontrollbilder (vannrett, fov ≤ 75) per fasade i kilder/arkiv/<id>/.
