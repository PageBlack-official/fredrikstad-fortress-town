# HUSOPPSKRIFT — slik tegnes et hus i Gamlebyen-kartet

Vegar 16.12.2026: «Det er ikke hokus pokus å tegne et hus når du har datakildene. Du trenger å tenke selv, og ikke stoppe opp på smådetaljer. Vi jobber ikke for en riksantikvar. Det holder med at folk kjenner igjen huset. Dette er ingen engangsoppgave.»

MÅL: folk kjenner igjen huset fra gata. Ikke meter. Fort. Likt på mobil og desktop.
BILDET (Vegar): kildene gir størrelse, tak, vegger, vinduer, dører, trapper, farger og detaljer. Huset settes sammen av deler som et puslespill og settes på plassen sin.

## 0. Hvor
Bare i kartets egen husbygger: husark → datalag.py → src/05_bygg.js og src/07_vinduer-dører-og-porter.js. Rettelser med verktoy/rett.py. Aldri egen modell, Blender, GLB eller nye verktøy for vanlige hus. Arbeidsmappa er ~/sot-maskin/gemini-ligner (gren hovedlinje). Sjekk at den finnes før noe annet.

## 1. Størrelse (ett oppslag)
Kommunens omriss + takfot + møne. Omrisset er trolig takkanten (FKB skiller takkant og fasadeliv; SEFRAK-mål er veggen). Veggen står litt innenfor. Ikke undersøk, bruk regelen.

## 2. Tak (ett oppslag)
Høydekartet i husets akser (`dom-rute.py <bnr> 0.5`, ligger i prøvemappa `proeve-marketenteriet-16122026/se/`) viser formen som tall. Velg del: sal, valm, halvvalm, pult, flatt. Legg til fløyer og arker (senter, bredde, takfot, spiss) og piper.
Tak for hele byen på én gang: `verktoy/tak_fra_dom.py && verktoy/floy_dom.py` (endene og fløyene fra DOM − DTM, alle hus; lista i rapport/tak-dom/).

## 3. Vegger
Én vegg om gangen, flat, venstre → høyre sett utenfra. Åpninger fra rettet foto eller Gemini-bokser. Rader og akser, ikke enkeltmål. Samme vindu i samme rad har samme størrelse og høyde.

## 4. Logikk fyller hullene. Avgjør selv, merk «antatt», gå videre
- Dør over bakken → trapp. Alltid, også bak et gjerde.
- Tegl og mur: veggen er én flate fra bakke til gesims eller spiss. Aldri et vannrett bånd mellom etasjene. Gesims under takfoten, overligger over åpninger, sokkel nederst.
- Tre: panel, hjørnekasser, listverk rundt åpninger.
- Symmetrisk hus: usett ende = sett ende. Usett vegg = samme rytme som veggen rett imot.
- Rang: Vegars ord > målt eller tegning > lest foto > regel. Et foto eldre enn ti år taper mot Vegars kontroll.
- Kildene uenige med under 0,3 m: ta midten.
- Kilden mangler: ta det vanligste for hustypen.

Hus som alt er lest, uten godkjenning (A6 ligner): `verktoy/ligner.py` (TEGNES/HOLDES i kilder/husark-ligner.json, lista i rapport/ligner/liste.md).

## 5. Farger og materiale
Fra fotoet, via paletten per materiale (kilder/palett.json).

## 6. Kontroll, én gang
Foto | før | etter fra gata og ovenfra (`gemini-test/foer-etter-rask.py`), og `fasit.py sjekk` (bare bestilte hus endret). Ligner det: ferdig, neste hus.

## 7. Mangler en del
Passer ikke huset i settet, legges delen til i husbyggeren én gang, med parametre. Ikke mål mer og ikke tegn utenom.

## Stoppregler
- Maks 15 minutter per hus når delene finnes.
- Runde to på samme hus betyr at en del eller regel mangler. Finn den, ikke mål på nytt.
- Ingen spørsmål til Vegar om detaljer (bare a–d i STÅENDE SVAR i status/gamlebyen-lest.md).

## Lærepenge 16.12.2026
Tre runder og 2 t 45 min på Marketenteriet, utenfor kartet, mot en kopi fra 22.11. Jeg målte i stedet for å tenke, bygde egen modell i stedet for å bruke kartets, og stoppet på valmen i stedet for å bruke symmetrien. Arbeidsmappa hadde ligget i _kastes på LaCie siden 09.12 uten at jeg sjekket.

## SE-LØKKA (19.12.2026, Vegar: «tving deg selv til å se som et menneske ved å sende skjermbilder til deg selv»)
Tall sier ikke om huset ligner. Øyet gjør det. Hvert hus går gjennom denne løkka, og ingen endring er ferdig før bildet er sett.
1. SE FØR: `verktoy/se.py <id> foer` (gatefoto | kartet rett forfra, per vegg mot gate) og `verktoy/skraa.py <id> foer` (fire kanter ovenfra). Åpne bildene. Skriv ned det et menneske ser som feil, størst først: tak og takfot, inngang og trapp, rader av vinduer, sokkel, farge.
2. FINN DELEN: hver feil er enten en del som finnes men ikke er slått på (søk i datalag.py og husarket først), eller en del som mangler (legg den til én gang i husbyggeren, med parametre).
3. RETT I ARKET: kilder/husark/<id>.json. Ikke koordinater i koden.
4. BYGG OG SE ETTER: samme to kommandoer med merke `etter`. Sammenlign mot fotoet, ikke mot FØR. Maks to runder; runde tre betyr at en del mangler.
5. BEVIS: `fasit.py lag` + diff mot hovedlinje = bare dette huset. Så /rask.
Felle (19.12): kameraet «fra fotoets standpunkt» bommer med flere meter på 5 m hold og viser feil vegg. se.py står derfor midt foran veggen.
Deler tatt i bruk 19.12 på Rosinggården (bnr-193868282):
- `dor.type = "portal"` (ny, src/07 ant 21): søyler, bjelkelag, vifteformet overlys, fyllingsdør. u = midten, z = under soklene, b × h = hele portalen (2,8 × 3,8 i grunnmål, skaleres).
- `form: "trapp"` med `trinn`, `dyp`, `b`, `rekkverk` i arket (fantes): logikken regner ellers terskel/0,17 og ga 11 trinn 3,3 m ut i gata.
- `takform.skjev_ende = true` (fantes, av som standard): takfoten følger en skjev kortvegg. Uten den får veggen en kile over takfoten. 13 godkjente ark har skjeve valmender og er ikke sett på.
- `hus.gesims = true` (ny bryter): gesims under takfoten også på pusset murhus (logikken ga den bare til tegl).
- Takutstikk (19.12 kveld, Vegar: «nå som du vet det bør det være en enkel sak å fikse»): ALLE hus med tak2 får 0,35 m utstikk langs takfoten, i flatens eget fall, med mørk takkant (0,2 m) og vannrett underside i veggens farge (gesimskassa). src/07, `TAK_UT`. Av med `?utstikk=0`. Flate tak får ingen. Ingen data endret (fasit 0). Sett forfra blir bare kassa og kanten synlige, som i fotoet.
