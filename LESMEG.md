# Gamle Fredrikstad – tegnet 3D-kart (Smart Old Town)

Kilden til kartet. Alt som publiseres bygges herfra; ingenting rettes i ferdig HTML.

    python3 bygg.py enkel     én fil (ut/enkel/index.html) – til artefakt, e-post, test
    python3 bygg.py server    ut/server/ – legges på hvilken som helst webserver; installerbar som app (PWA), virker uten nett etter første besøk
    python3 regler/kjor.py    kjører alle regelsjekkene, skriver rapport/rapport.md og bevisbilder

## Mapper
- data/      én JSON per emne (bygg, veier, vann, trær, legende, porter, broer …). Hva hvert felt kommer fra: KILDER.md
- src/       koden som ES-moduler (se «Koden» under): main.js er inngangen og bestemmer rekkefølgen; tilstand.js og kvalitet.js eier det som deles. stil.css, kropp.html, mal.html, manifest, sw.js
- assets/    teksturer (vann, pensel), app-ikoner, logo
- regler/    Vegars regler som kjørbare sjekker; hver skriver rapport/<regel>.md og evt. bevisbilde
- kilder/    referanser som sjekkene måler mot (flyfoto med transform)
- verktoy/   hjelpere (hodeløs lasting, rendring)
- ut/        bygd resultat (ikke kilde)

## Status 23.10.2026 (v30)
Motor: MapLibre GL JS 6.14.0 (kamera, gester, koordinater). Byen: three.js 0.160 som custom layer. Koden er ekte ES-moduler fra 05.11 (se «Koden»).
Geometrien er slått sammen (v29): vanlige hus ligger i ett nett per materiale med byggindeks per punkt; løft og vekst per bygg går gjennom hus-teksturen tHus (05_bygg: settHus). Et hus som skal endres, endres i data (rettelser.json) og bygges på nytt, ikke i scenen. Grupper som flyttes som objekter (kirka, portbygg, bygg med deler, broer) slås sammen med flatGruppe.
Neste: kvalitetssikring kvartal for kvartal (bevisark tegning mot modell), deretter regel 02–04 grønne. v30: husfarger dømt visuelt mot 2019-trykket (rapport/farger-dom, rettelser i data/rettelser.json), trær fra flyfoto på flatene og dagens rekker på vollene. Åpne datakilder til POI-laget: rapport/apne-data.md.

## Sola finner byen (28.10)
Introen: overskyet → solkant vandrer over byen → kastskygger vokser fram → sola lander på 250°/42°. Lyset følger kameraets vei (bearing),
så det er riktig uansett bildefrekvens; avbrutt intro henter resten inn på 0,8 s. Shaderen: `solHer(wq)` i GL_SOL_F (02_lys) gir 0–1 per
punkt, `skyggeMask()` og de lyse tonene blandes med den; `U_SOL` deles av alle materialer gjennom `kobleSol()` (15_loop ved load).
Stillbilder langs veien: `node verktoy/sol-intro-stills.mjs ut/enkel/index.html rapport/_sol` (u 0, 0,25, 0,5, 0,75, 1), fordi
programvare-GPU-en ikke kan vise introen i fart; dommen i fart er Vegars, på /prove/.

## Faste ID-er: bygningsnummeret fra Matrikkelen (26.10)
Hvert bygg har en fast nøkkel i `id`: `bnr-<bygningsnummer>` når bygget finnes i Matrikkelen (Kartverket, CC BY 4.0), ellers `pb-<løpenummer>`. Bygningsnummeret er statens nøkkel, den samme kommunen, Forsvarsbygg, meglere og Riksantikvaren bruker, og det finnes i alle norske byer. `matrikkel` på bygget har bygningsnummer, uuid, bygningstype, kulturminne/SEFRAK og adresse- og matrikkelenhet-id (eierkoblingen).
Rettelser, porter og legende peker på id, aldri på plass i lista. Alle id-er som er delt ut, står i kilder/id-register.txt; en id slettes aldri, bygget skjules med grunn. Regel 14 passer på dette.

    python3 verktoy/matrikkel.py hent     henter bygningspunktene (kilder/matrikkel-bygningspunkt.json)
    python3 verktoy/matrikkel.py koble    gir nye bygg id, oppdaterer matrikkelfeltet, rører aldri en id som finnes

All lesing og retting av data går gjennom datalag.py, som bygg.py, regelsjekkene og verktøyene deler.

## Rettelseslaget (23.10)
Grunndataene i data/ er generert (OSM, trykkfila, kvartaltegningene) og kan lages på nytt. Alt Vegar retter ligger i data/rettelser.json, én linje per rettelse, og legges oppå ved hvert bygg:

    [{"emne":"bygg","id":"bnr-193867537","op":"sett","felt":"vegg","verdi":[214,96,80],"hvem":"Vegar","dato":"2026-10-24","grunn":"trykkfila"},
     {"emne":"bygg","id":"pb-12","op":"skjul","hvem":"Claude","dato":"2026-10-23","grunn":"flyfoto: parkeringsplass"}]

Operasjoner: sett (felt = verdi), skjul og ny. Rettelser slettes aldri, de overstyres av en nyere linje (et skjult bygg vises igjen med `sett skjul null` og grunn).

`ny` (29.10) legger til et objekt grunndataene ikke har: `{"emne":"bygg","id":"pb-25","op":"ny","verdi":{…hele bygget, med id…},"hvem":…,"dato":…,"grunn":…}`.
datalag.legg_paa_rettelser lager alle nye objekter først (bakerst i lista, i rekkefølgen de står), så sett/skjul kan peke på dem uansett hvor
linjen står; samme id i flere ny-linjer: den nyeste vinner; en ny-id kan ikke finnes i grunndataene. Plassene til grunndataene endres aldri
(rapport/hoyder og regel 02 bruker plass i lista). Id-en registreres i kilder/id-register.txt som alle andre, og regel 14 teller nye bygg med.
Redigeringsmodusen skal skrive nye objekter på samme måte. Flytting er `sett p`.

## Vinduer og dører på hus uten tegning (27.10)
Fasit er husene lest fra kvartaltegningene (`fasade_kilde: kvartaltegning` og v33-rettelser). De andre (`antatt`) får vinduer og dører fra reglene målt på fasiten:

    python3 rapport/vinduer/mal_tegningene.py    måler fasit-husene på nytt (rapport/vinduer/maalinger.json)
    python3 verktoy/vinduer_regler.py           lager vind for de antatte husene som rettelser (idempotent; --tørt viser bare)
    python3 rapport/vinduer/kontrollark.py      fasadetegninger før/etter og fasit til sammenligning

Endres h på et antatt hus, kjøres vinduer_regler.py på nytt (rettelser følger ikke høyden av seg selv; regel 17 sier fra).

## Bakkeflatene mot ortofoto 2024 (27.10)
Fasit for torg, gater, plener, gårdsrom og parkering er kommunens ortofoto 2024 (bare kontroll, ikke i git, se KILDER.md).

    python3 verktoy/flater.py hent        ortofotofliser + kommunens parkeringslag
    python3 verktoy/flater.py id          faste id-er til grønt (gr-) og gårdsrom (ga-)
    python3 verktoy/flater.py parkering   data/parkering.json og data/flater.json fra kilder/flater-maalt.json (flater målt for hånd)
    python3 verktoy/flater.py maal        gress i gårdsrommene og klipping av grønt over parkering, som rettelser
    python3 verktoy/flater.py ark etter   kontrollark per område i rapport/flater/

Tegnes i src/17_bakkeflater-og-parkering.js (plener, gårdsrom, målte flater, parkering). Regel 15 måler avvikene.

## Vannet mot ortofoto 2024 (27.10)
Fasit for strandlinja (Glomma, vollgravene, kaiene, Isegran) er det samme ortofotoet. data/vann.json er OSM-vannet (kilder/vann-osm.json) rettet mot vannmasken fra fotoet, med fast id (vn-) og kanttype per kant: k = kai/mur/brygge, n = naturlig. Kanttypen og det fotoet ikke ser (smale grøfter i sivet) står for hånd med grunn i kilder/vann-maalt.json. Under trekroner og takutstikk (kartets egne trær og hus) gjelder OSM-kanten.

    python3 verktoy/vann.py hent        ortofotoflisene over hele kartrammen
    python3 verktoy/vann.py maske       vannmasken (kilder/ortofoto-2024/vannfasit.png, ikke i git)
    python3 verktoy/vann.py lag         data/vann.json og data/vannfelt.json (g-kanalen = kai, r = avstand til land)
    python3 verktoy/vann.py kontroll    kontrollark før/etter per strekning i rapport/vann/ (bildene ikke i git) og avvik.json

Tegnes i src/03_bakke-vann-grønt.js: naturlig kant skyller inn med skum, kai og mur står rett og rolig. Regel 16 måler.

## Bryggene mot ortofoto 2024 (27.10)
Fergeleiet (Gamlebyen og Sentrum), gjestebrygga i Toldbodgaten, Isegran og båtplassene langs Glomma. OSM gir strukturen (omriss, flytende eller fast); ortofotoet avgjør om brygga finnes og hvor. Det OSM mangler, er målt for hånd i fotoet (kilder/brygger-maalt.json, med grunn), og «sett» der er lista over bryggene som synes i fotoet, som regel 18 teller mot. Faste id-er (br-) med ankerpunkt (kilder/brygger-anker.json) som vannflatene. Typer: fast (på stolper, ca. 1 m over vannet), flytebrygge (ca. 0,4 m), utrigger (smal bom).

    python3 verktoy/brygger.py hent     OSM over kartrammen (kilder/brygger-osm.json)
    python3 verktoy/brygger.py maal     data/brygger.json (utriggerne i en «rad» flyttes til der fotoet viser bommene)
    python3 verktoy/brygger.py ark      kontrollark før/etter per område i rapport/brygger/ (bildene med ortofoto ligger bare lokalt)

Tegnes i src/18_brygger.js. Regel 18 måler dekning, at ingen brygge står på land (data/vann.json), og at fotoet viser brygge under hver av dem.

## Grå hus: fargene i tegningen som vektor (28.10, forsøk, ikke lagt inn)
132 hus i Gamlebyen står hvite/grå; 48 av dem er dømt riktige mot 2019-trykket (hvite hus), 39 har fått trykkets farge, og 43 mangler dom
(20 var skjult av trær/tekst i trykket, 23 står utenfor det dømte arket). 165 hus utenfor vollene har ingen farge i noen tegning.
Gamlebyen+Isegran2017.ai (Dropbox, Gamlebyen kart tegning) er samme artwork som 2019-trykket og har lagene i behold, så husflatene kan
leses som vektor uten trær (verktoy/farger_tegning.py, kilder/ai bare lokalt). Registreringen tegning→trykk er på 1,4 px, men
modell→trykk (fra px2019 i rapport/farger2019.json) er på 5–25 px, og husene er tegnet fritt, så fotavtrykket treffer ofte nabohus,
gate eller tre. Forslagene i rapport/farger-tegning/forslag.json er derfor ikke lagt inn. Veien videre er den samme som for v30:
kontrollark per hus der Vegar dømmer, eller Street View-runde som i 2015.

## Grunnmuren fra kommunekartet (29.10)
Fasit for husomrissene i Gamlebyen er kommunens oppmålte omriss (FKB), lest som vektor fra kommunekartet Vegar lastet ned fra kartportalen
(kilder/kommunekart/kommunekart.pdf, bare lokalt; transformasjonen til modellmeter i pdf_til_modell.json). Kommunekartet brukes som mål for vår
egen modellering, ikke vist i kartet. Alt legges inn som rettelser med grunn som begynner med «kommunekart FKB 29.10».

    python3 verktoy/grunnmur.py            omriss, tak, nye bygg, matrikkelfelt, piper/arker, tegnede vinduer flyttet (idempotent)
    python3 -I rapport/hoyder/hent.py      høydene måles på nytt på de nye omrissene (forskyvningen står fast fra tall.json)
    python3 -I rapport/hoyder/legg_inn.py
    python3 verktoy/grunnmur.py            andre gang: nye bygg får første høydegjetning, alt annet er likt
    python3 verktoy/vinduer_regler.py      vinduer på antatte hus etter de nye veggene og naboene
    python3 verktoy/grunnmur.py ark        kontrollark rapport/grunnmur/oversikt.png (ikke i git); plan og tall i rapport/grunnmur/plan.json

Per hus i Gamlebyen (verktoy/kommunekart.py: i_gamlebyen; bare hus helt innenfor kartrammen):
- én-til-én: `sett p` (og ph, r, rf, tk); id, farger og vinduer følger huset.
- ett modellhus over flere kommunehus: delen der husets matrikkelpunkt står, beholder id-en; resten blir nye bygg (`ny`). Tegnede vinduer
  som står på en utskilt del, følger med dit (delen får `fasade_kilde: kvartaltegning` og `fasade_fra`).
- flere modellhus i ett kommunehus: kommunens omriss deles mellom dem (nærmeste modellhus), så alle id-er beholdes.
- kommunehus uten modellhus: står et skjult modellhus der, vises det igjen med kommunens omriss (alle 9 skjult 23.10 etter Google-flyfotoet
  står i kommunekartet og i ortofotoet); ellers nytt bygg med `bnr-` fra et matrikkelpunkt som hører til omrisset, eller neste `pb-`.
  Under 6 m² hoppes over og listes. Nye hus får nøytral farge (vegg 226/222/212, tak 150/144/138) til Vegar velger.
- modellhus uten kommunehus slettes aldri; skjules bare når Kartverkets DOM−DTM ikke har noe over 1 m og huset ikke har navn.
- røres ikke: kirka, Kaserna, portbyggene. Flater i PDF-en som ligger inni en større flate er bygningsdeler (tas bort), med mindre
  matrikkelen har et eget bygg i dem.
Taket regnes fra fotavtrykket for hver husrekke med et endret hus (verktoy/tak.py, rett skjelett); gavlene arves fra det gamle taket der
veggen står omtrent samme sted, ellers tak.gavl_regel. Regel 20 måler resultatet (IoU >= 0,7 per kommunehus, ingen modellhus over to).
verktoy/matrikkel.py koble jobber på grunndataene; kjør grunnmur.py etterpå, så matrikkelfeltet på de rettede husene følger omrisset.

## Fasadene fra Street View (29.10)
En agent leste fasadene av i Google Street View i Vegars Chrome: kilder/streetview/avlesning.json (77 hus, bare tall og ord; bildene
ligger aldri i repoet). Fargene legges inn av verktoy/streetview_farger.py, fasadene av:

    python3 verktoy/streetview_fasader.py          vinduer per etasje, dører, arker og piper på gatesiden (idempotent; --tørt viser bare)
    python3 verktoy/streetview_fasader.py ark      kontrollark rapport/streetview-fasader/ark.png (endret) og ark-fasit.png (fasithus)

Gatesiden er veggen som vender mot kamerapunktet (viewpoint i pano_url) innenfor heading ± 35°, uten hus i siktlinja. Vinduene står
etter reglene i vinduer_regler.py (akser, brystning, etasje, hjørneklaring), men med antallet fra bildet; dørene der friteksten sier
(venstre/midt/høyre, sett fra kameraet). Huset får `fasade_kilde: streetview` og `fasade_sv` (veggen som er sett), så vinduer_regler.py
lar det være; regel 17 sjekker det med to lettelser som følger av kilden (dør på den sette veggen, overtallige vinduer i en etasje
med flere vinduer enn etasjen under). Fasithusene fra kvartaltegningene endres ikke, bare sammenlignes
(rapport/streetview-fasader/sammenligning.md). Hus der merknaden sier at det er usikkert om det er riktig hus, står med grunn i
kilder/streetview/hopp.json. Har gateveggen ikke plass til tallene, hoppes huset over og listes (trolig feil vegg eller feil hus).
Rekkefølge: grunnmur.py → vinduer_regler.py → streetview_fasader.py (kjøres på nytt når omriss eller h endres).

## Registeret: fasiten for hva som skal finnes (29.10)
kilder/register/gamlebyen.json har ett element per kommunehus i Gamlebyen (FKB-omriss innenfor avgrensningen til grunnmur.py),
koblet til Matrikkelens bygningsnummer, Kartverkets adresser og modellens id, med areal (fotavtrykk), høyde-, fasade- og fargekilde,
Street View-status og om huset har kort. Nøkkelen er tyngdepunktet (`fkb-x_y`), ikke plassen i PDF-en. Telling og hull med grunn:
kilder/register/avstemming.json. Boligareal/bruksareal finnes ikke i åpne data (krever innlogging i Matrikkelen); byggeår heller ikke.

    python3 verktoy/register.py hent      adresser i hele avgrensningen, alle postnumre (kilder/register/adresser-omraade.json)
    python3 verktoy/register.py           registeret, avstemmingen og Street View-gålista (kilder/register/streetview-mangler.json)
    python3 verktoy/register.py kort      huskort: nye for adresser uten kort (bakerst i data/adresser.json); kort som står i et annet hus
                                          enn adressepunktet, flyttes dit (bare bygg_id; kortet følger adressepunktet etter grunnmuren)
    python3 verktoy/register.py ark       kontrollark rapport/register/oversikt.png (bare lokalt)

Rekkefølge: adresser.py koble skriver data/adresser.json på nytt fra grunndataene, så register.py kort kjøres etter den.
Soner: «gamlebyen» = huset står i et kommunehus i avgrensningen; «randsone» = huset er i modellen, men utenfor kommunekartets ramme
(Heibergs gate, Cicignongata, Bings gate …); «utenfor» = utenfor avgrensningen (Nabbetorpveien, Prestelandet, Gudeberg allé …).
Regel 21 regner registeret på nytt og er rød når en adresse i Gamlebyen mangler hus eller kort, et kort står i et annet hus enn
adressepunktet, eller et kommunehus (eller en adresse i randsonen) mangler hus uten unntak med grunn i kilder/register/unntak.json.

## Byggene: kjeden, merknadene og det som står på taket (29.10, natt/bygg)
Rettelseslaget lar nyeste linje vinne, og hvert verktøy flytter sine linjer bakerst når det kjøres. Derfor er rekkefølgen fast:

    python3 verktoy/grunnmur.py              omriss og tak fra kommunekartet (planlegger uten id_flytt sine linjer)
    python3 verktoy/id_flytt.py              hus over på riktig bnr-id etter Matrikkelen (kilder/id-etter-matrikkel.json)
    python3 -I rapport/hoyder/hent.py        høydene måles (hoyder.json har id per hus; plassen i lista brukes ikke lenger)
    python3 -I rapport/hoyder/legg_inn.py    høyde og takhelning på id
    python3 verktoy/vinduer_regler.py        vinduer etter reglene på antatte hus
    python3 verktoy/streetview_fasader.py    Street View, alle sider («sider» i avlesningen); veggen etter retningen når kamerapunktet bommer
    python3 verktoy/fasade_tegning.py les_fra_kontroll   koblingen tegning↔hus fra forrige kontroll (kilder/fasade-kobling-kontroll.json,
                                             skrevet av `kontroll.py avvik`); håndkoblingen i fasade-kobling.json går foran. To runder
                                             kjede→bygg→kontroll gir samme kobling (sjekket 30.10, «stabil»)
    python3 verktoy/fasade_tegning.py legg_inn   vinduer fra kvartaltegningene som vektor (kilder/fasade-tegning/, se under)
    python3 verktoy/streetview_farger.py     veggfarger fra Street View 2016+ (fargeregelen, se «Fargene» under)
    python3 verktoy/tak_farge.py             takfarger: ortofoto 2024 (mellombåndet pikselvis: falmet tegl eller grått), tegningen bare der fotoet ikke ser
    python3 verktoy/vegg_nye.py              veggfarger: tegningen > Street View før 2015 > nabohuset; farge_kilde
    python3 verktoy/bygg_merknader.py        merknadene på enkelthus (kilder/bygg-merknader.json): Vegars kvartalskontroll og avgjørelser mot kildene
    python3 verktoy/fasade_former.py         former fra tegningen (rundbuevinduer, portaler, piper; kirkas høyder og silhuett)

Høydene følger id-en (29.10): hoyder.json var nøklet på plassen i bygg-lista. Når et nytt bygg kom inn foran de andre nye byggene
(rettelser med op ny), flyttet alle plassene seg ett hakk, og målt høyde havnet på nabohuset. Nå har hver måling id, legg_inn.py og
regel 02 slår opp på id.

Piper og arker står på taket: datalag.hoyden_styrer regner høyden fra takflatene (h + t·th) hver gang, og pipene flyttes opp til
mønet (datalag.til_monet; `piper_fri: true` på huset slår det av). Før ble høyden lagret og flyttet med høydeendringen, og en rettelse
regnet mot ny høyde ble flyttet en gang til (arker på −2,08 m). Regel 13 sjekker at piper og arker står på takflaten.

Nye felt på bygg (tegnes i src/07): `takform: "knekk"` (knekktak/mansard, takflatene deles ved bruddet i datalaget, datalag.KNEKK),
`sokkel: {h, farge, skygge}` (natursteinsetasje i egen farge), `takvinduer: [[x, y, bredde, høyde]]` (flate vinduer i takflaten),
`veggfelt: [[x1, y1, x2, y2, r, g, b]]` (del av en vegg i egen farge: to fasader under ett omriss i kommunekartet).

Kvartaltegningene som vektor (verktoy/fasade_tegning.py, under arbeid): flatene i .ai-fila er egne stier, vinduer og dører er hull i
veggflatene. Verktøyet legger modellen inn i tegningen (globalt kamera, så per blokk og per hus, kantmatching mot strekene), kobler
flatene til modellvegger og leser elementene i andel av veggen. Koblingen er ikke sikker nok alene der tegningen er satt sammen av
biter eller frihånd avviker mye (Kvartal3, Kvartal4BITMP); kilder/fasade-kobling.json tar flate -> «id/vegg» for hånd.
Kontrollark per kvartal: verktoy/bygg_ark.py (rapport/bygg/kvartal-<tegning>.png). Utsnitt med ortofoto og DOM: verktoy/se_her.py.

Koblingen for hånd (30.10) har disse formene per hus i kilder/fasade-kobling.json: `17` (flaten, siden etter bunnkanten),
`"11/SØ"` (siden gitt), `"19/SV@4"` (veggen gitt, indeks i vegger.vegger slått sammen), `{"f": [27, 46], "side": "SV@6", "fra": 0,
"til": 0.755}` (tegningen viser flere modellhus i én vegg: husets del) og `{"f": [19], "side": "SØ@1", "plass": [0.58, 1]}` (flaten er
bare en del av modellveggen). Hull i flaten er vinduer og dører; dører tegnet som egne flater oppå veggen, også i et hakk i
bunnkanten, telles med; biter av samme dør slås sammen; et hus med én etasje får én rad. Alle 17 tegninger er lest (Tøihuset fra
Dropbox, scanninger). Vegger tegningen ikke viser: Street View der kameraet så veggen (streetview_fasader.py skriver
rapport/streetview-fasader/fasit-sv-vegger.json for fasithusene), ellers reglene.

    python3 verktoy/sv_avvik.py          tegningshus som avviker fra Street View: feil vegg / feil vindu / endret siden 2015 (rapport/bygg/sv-avvik.md)
    python3 verktoy/bygg_naer.py visninger | ark    nærbilder ved største zoom og pikseltetthet 2 ved siden av tegningen (rapport/bygg/naer/)

Sprosser (src/07): post og losholt holdes minst ~1 px brede og tones ut over 0,2–0,32 m per piksel; sprossen i nedre ramme (seks ruter)
vises først under 0,075–0,13 m per piksel (største zoom på mobil). Største zoom i kartet er zoom 6 (src/00, maxZoom).
## Parkering og statuen på Torvet (29.10)
Parkeringen er kommunens: verktoy/parkering.py lager data/parkering.json fra kommunens parkeringslag (kilder/parkering-kommunen.json),
reglene og prisene fra kommunens sider (kilder/parkering-regler.json) og flatene målt i ortofotoet (kilder/flater-maalt.json og
kilder/parkering-maalt.json). Hver plass får kategori (hc, el-lading, beboer, buss, bobil, avgift, tidsbegrenset) etter regler på
kommunens type/navn/kommentar, regler i klartekst og kilde-URL. Antall skrives bare der kommunen oppgir det. verktoy/flater.py parkering
kaller den samme koden.

    python3 verktoy/parkering.py hent       kommunens lag på nytt, med liste over nye/borte/endrede plasser
    python3 verktoy/parkering.py lag        data/parkering.json
    python3 verktoy/parkering.py ark [orto] rapport/torvet/parkering.png (orto: på ortofotoet, bare lokalt)

Statuen er Frederik II (Wilhelm Rasmussen, bronse, 1917); i Tamburparken står «Sittende pike» (Arne Durban, 1957–58). data/statue.json har
plass, retning (kompassgrader), sokkelleddene, figurens form og høyde med kilder (poster med tegnes:false har bare kommunens punkt); src/20_statuen-paa-torvet.js tegner bare det dataene sier (sokkel som stabel av kvadratiske ledd, figuren i
platerustning med kommandostav og hånd i siden). `visningsskala` i dataene er 2,0 (se Landemerker under; 29.10 stod den på 1, før det 1,3 som i tegningen). Sokkel og figur er
virkelige mål; skalaen gjelder bare visningen. Kontrollark: `python3 verktoy/statue_ark.py` (fire vinkler mot referanseprofilen, ett ark per skulptur). Regel 21 og 22 passer på dette.
## Landemerker: dramatisk, ikke korrekt (Vegar 30.10)
«For at det skal funke i et slikt kart må tårnet fungere mer dramatisk – ikke korrekt. Og det samme må statuen. Dette er landemerker
man bruker for å orientere seg.» Regelen: dataene har de målte tallene (DOM, foto, ortofoto), og en egen visningsskala forstørrer
landemerket i kartet. Kontrollene og reglene leser de målte tallene. I dag: kirketårnet (bygg.kirke.visning {skala 1,6, detalj 1,3},
verktoy/fasade_former.py KIRKE_VISNING, src/06), statuen på Torvet (data/statue.json visningsskala 2,0, src/20) og rådhustårnet
(deler[].visningsskala 1,35, verktoy/landemerker.py RAADHUS_TAARN, src/07 bygTaarn). Nye landemerker får samme felt.
## Bakken i Gamlebyen mot ortofoto, kommunekart og DOM (29.10)
Overflater, gater, gjerder/murer/hekker og trær i Gamlebyen (innenfor vollene og vollene selv = landskap.fest + brosteinsflaten)
er lest av kildene med verktoy/bakke.py. Fasit per piksel (0,25 m): ortofoto 2024 der det ser bakken; kommunekartets arealtype
(gateareal, grøntareal, vann) der det ikke ser (trær, skygge, takutstikk), så nærmeste piksel fotoet ser. Hus = modellens omriss,
trær og høyde = Kartverkets DOM−DTM (rapport/hoyder/kilder).

    python3 verktoy/bakke.py overflater   data/flater.json (gress/bed/grus/asfalt/brostein fra fotoet; fl-1…4 og parkering står foran)
    python3 verktoy/bakke.py gater        bredde, midte og flatetype for veibåndene (data/landskap.json)
    python3 verktoy/bakke.py gjerder      data/gjerder.json (gjerde/mur/hekk sett i fotoet langs eiendomsgrensene og gårdsrommene)
    python3 verktoy/bakke.py traer        trærne flyttet til kronene i DOM−DTM (antallet uendret)
    python3 verktoy/bakke.py ark [N …]    kontrollark rapport/bakke/kvartal-NN.png (ortofoto | med kartets linjer | modellens bakke ovenfra)

Innenfor brosteinsflaten er brostein grunnen og flatene er avvikene; på vollene er gresset (terrenget) grunnen. Brostein og grus
skilles på farge og tekstur, men lys belegning i sol kan ikke alltid skilles i fotoet: en flate med annen type enn grunnen må være
minst 15 m² og ses i sol på halve arealet. Det som er dømt for hånd, står i kilder/bakke-maalt.json (prøvepunkter, faste flater).
Gjerder, murer og hekker: fotoet (mørk/grønn smal stripe langs eiendomsgrensene), Street View-avlesningen (utsagnene «stakitt
til venstre», «hekk foran» … plassert i åpningen til nabohuset eller ved gatekanten; `SV_AVLESNING=<sti>` peker på avlesningen) og
det som er målt for hånd (kilder/bakke-maalt.json «gjerder»). Tegningen (2017/2019-trykket) er prøvd som kilde for murene i
åpningene langs gata, men registreringen modell -> trykk (2–8 m) er for grov; slås på med TEGNING_GJERDER=1 når tegningene er
registrert per kvartal.
Trær: ett tre per tretopp i DOM−DTM; trær uten topp i et tett felt minst 5 m fra hverandre; dubletter og trær uten vegetasjon
(dømt med øyet i fotoet) tas ut med grunn (kilder/bakke-maalt.json «traer_fjernet», «traer_dommer», «traer_nye»).
Gater: gatene dømt i Street View-bildene (kilder/bakke-maalt.json «gater») går foran fotoets brostein/grus; gangveier som er gress
i fotoet nesten hele veien, tas ut (rapport/bakke/veier-fjernet.json). Innkjørsler og plasser: `bakke.py innkjorsler`.
Gata (`bakke.gatemaske`): kommunekartets gateareal + veibåndene; kommunekartet tegner mange gater i Gamlebyen hvite, så gatearealet
alene mangler dem. Ingen gjerde, mur eller hekk får stå i gata eller i et hus (regel 33 feiler ellers). Gatene måles også utenfor
vollene der kommunekartet dekker (`bakke.gate_omraade`). Oppmerkede parkeringsfelt: `bakke.py parkeringsfelt` (kommunens lag +
radene målt i ortofotoet, også kilder/parkering-maalt.json fra torvet-arbeidet), tegnes som hvite streker i src/17.
Regler: 31 overflater, 32 gater, 33 gjerder, 34 trær (alle måler mot kildene, krav 95 %).
Rekkefølge: grunnmur.py → bakke.py gater (fra grunndataene) → overflater → innkjorsler → parkeringsfelt → gjerder → traer → ark.

## Overganger og flyt (29.10)
Alt som beveger seg, tar tid og kurve fra src/15_bevegelse.js (BEV); stil.css får dem som CSS-variabler (--t-kort-inn, --k-inn …). Nye
animasjoner legges der, ikke som tall i koden (regel 11 sier fra). Kameraflytt går gjennom `glidKamera(mål, type)` (easeTo, alltid avbrytbart
av en ny gest). Huskortet: bunnark under 720 px bredde, sidepanel over; tilbake speiler inngangen.

    node verktoy/flyt-test.mjs ut/enkel/index.html rapport/flyt/maaling.json [klikk dobbel hjul dra avbryt hjem intro mtrykk ark klyp mdobbel redusert]
    PYTHONPATH=regler python3 regler/22_flyt.py

Testen kjører med Playwrights falske klokke (16 ms per bilde) og ?tegn=0 (kameraet og tilstanden oppdateres, byen tegnes ikke), så den måler
hopp, rykk, bråstopp og ankerpunkt, ikke bildefrekvens. Bildefrekvens og følelsen i fingrene ses i ekte Chrome og på telefon (tast d, ?d=1).

## Flyt uten lavere oppløsning (02.11, natt/flyt3)
Vegar: «ikke dårligere oppløsning, heller motsatt, og vise at vår løsning er råere». Oppløsning, skygger, AO, strek og speil er urørt;
det som er spart, er arbeid som ikke synes:
- Bakkeflatene (plener, flater, parkering, vann, brostein) slås sammen per materiale og plass (src/21_flyt.js): 651 nett blir 17,
  tegnekallene per bilde går fra 762 til 388 i hjemmevisningen (og færre i speilpasset). Rekkefølgen mellom materialene er den samme.
- Vann i bildet (`vannISyne()`, 21_flyt: rutenett på 8 m over vannflatene, 33 x 21 skjermpunkter lagt ned på vannet, regnet bare når
  kameraet har flyttet seg): uten vann i bildet tegnes ingenting når kartet står stille (før 10 hele bilder i sekundet), og speilpasset
  hoppes over. Kommer vannet inn, tegnes speilet i samme bilde. Flyt-testen teller speilets alder bare når vann er i bildet.
- Streken (01): minimum-dybden (pikselen og naboen til høyre og over) regnes i et eget R32F-pass; streken slår opp én verdi i stedet for
  tre (ca. 120 -> 40 dybdeoppslag per piksel med fire prøver). Samme tall. `?mintex0=1` gir den gamle veien.
- Lerretet har ikke lenger MSAA (00: antialias false): byen tegnes med MSAA i eget mål og FXAA til slutt, over hele lerretet.
- Ingen ny tekst eller nye lister per bilde i speilet og målingen (matrisen sammenlignes direkte).

    node verktoy/flyt_maal.mjs <ut.json> for=<a/index.html> etter=<b/index.html>   ro, ro tett på, panorering, zoom, klikk på hus
    RUNDER=3 GPU=1 BREDDE=480 HOYDE=300 SCEN=ro,pan …                             GPU=1: venter på GPU-en etter hvert pass (leser én piksel)

Per bilde logger siden (window.__logg) render() i laget, oppdater(), speilet, skyggekartet, 3D, strek og FXAA. Programvare-GPU-en gir
relative tall; ekte bildefrekvens leses i Chrome med tast d. Rapport: rapport/flyt/flyt-02nov.md.

## Rene tak og husdeling etter tegningen (30.10, natt/tak)
Kontrollen (verktoy/kontroll.py) viste at husene ikke lignet tegningene: taket var regnet som rett skjelett over hele husrekka
(verktoy/tak.py), så hvert sprang i kommunekartets omriss ble en takflate og rekka fikk ett sammensatt valmtak. Vegar tegnet rene hus:
én kropp med saltak, gavler og møne, vinkelhus som to kropper. Nå:

    python3 verktoy/husdeling.py                ett modellhus per tegnet hus: delinger, sammenslåinger, skjul, nye (kilder/husdeling.json)
    python3 verktoy/husdeling.py linjer <tegn>  fasadelinjene: modellens husgrenser og tegningens veggflater i meter langs gata
    python3 verktoy/husdeling.py sprang <tegn>  sprang i mønet i Kartverkets DOM (husgrenser i taket) og nærmeste fasadegrense i tegningen
    python3 verktoy/husdeling.py forslag <tegn> fasadegrensene i tegningen lagt ned på modellveggene (rapport/tak/deling-*.png, bare lokalt)
    python3 verktoy/tak_enkel.py                rent tak per hus (tak2/gavl2/takform; h og th fra DOM der rapport/hoyder ikke har sikker måling)
    python3 verktoy/tak_enkel.py fra_kontroll   takform og mønretning lest av tegningene (avvik.json) inn i kilder/tak-tegning.json
    python3 verktoy/tak_enkel.py ark x y r navn plan: DOM−DTM ved siden av modellens takflater (rapport/tak/)

Taket (tak_enkel.py): omrisset deles i høyst tre nesten-rektangulære kropper (snitt gjennom de innoverbøyde hjørnene, korte snitt
foretrekkes); hver kropp får det nederste av noen plan (sal, valm, halvvalm, pult bare på smale bygg, flatt), ender som støter mot en
annen kropp forlenges inn i den (kilrenne), og huset får det øverste av kroppenes tak. Takform og mønretning: kilder/tak-tegning.json
(tegningen) går foran; ellers tilpasses alle former og begge mønretninger til DOM−DTM (h og th fritt), og den enkleste som passer
velges (saltak foretrekkes). tak.py brukes ikke lenger i Gamlebyen.
Husdelingen (husdeling.py): kuttlinjene står i modellmeter med grunn; biten med husets matrikkelpunkt beholder id-en, nye biter får
bnr- fra et matrikkelpunkt eller neste pb- (skrives tilbake i fila, så de er faste). Sammenslått: det første huset får hele omrisset,
de andre skjules (regel 20 har dem som unntak med grunn). fasade_tegning.py legg_inn fordeler vinduene fra tegningen etter hvor de står
langs veggen, så de følger med når hus deles eller slås sammen. Nye biter legges i tegningens liste i kilder/kvartal-kobling.json.
Kjeden (bygg_kjede.py): grunnmur → id_flytt → husdeling → tak_enkel → hoyder → … → bygg_merknader → register.py kort (kortene følger
adressepunktet når husene deles).
Kontrollen: kvartal-kobling.json kan ha «biter» ({ids, d: [dx, dy] pt, grunn}) for hus Vegar tegnet som en egen bit et annet sted på
arket; forskyvningen settes for hånd og finjusteres av blokksøket. Hvert kontrollark kjøres for seg (render kan krasje på én tegning).

## Oppsett på en ny maskin
Python 3 med opencv-python-headless, numpy, scipy, shapely, pyproj, tifffile, pymupdf (kommunekartet) og scikit-image (bakke.py); Node 22 og `npm install` (esbuild til bygget, ESLint til regel 08); Playwright med Chromium til nettlesertestene.

## Regler på Mac minien (06.11, Vegar: «bruk Mac minien … du bestemmer»)
Hele regelsjekken går på Vegars Mac mini (Vegars-Plex.local, Intel UHD 630, aldri i dvale), med ekte skjermkort i stedet for SwiftShader.
- Oppsett i `~/sot-maskin/`: `node/` (Node 22), `py/` (Python 3.12 via uv, pakkene over), `repo/` (klonen, Playwright + Chromium via npm).
- Kjøring fra iMac-en: `ssh Vegars-Plex.local 'nohup sh ~/sot-maskin/repo/verktoy/maskin-kjor.sh [gren|commit] [nr …] > ~/sot-maskin/kjor.log 2>&1 &'`.
  Skriptet sjekker ut grenen, henter Google-flyfotoet fra git-historikken og ortofotoflisene fra kommunen, og kjører `regler/kjor.py`
  med `PW_GPU=1`. Ferdig når siste linje i kjor.log er «FERDIG <kilde>».
- `verktoy/pw.mjs`: alle nettlesertestene henter Playwright herfra. Uten PW_GPU tegnes det med SwiftShader som før (skyen).
- Data-reglene (01, 15, 16, 18, 20, 21, 31–33, 39) krever flyfotoet og ortofotoet. I skyen mangler de og reglene krasjer; på minien går de.

## Koden: moduler, eiere og publisering (05.11)
Vegar 05.11: «fiks spagettien». Før var de 25 filene limt sammen til ett skript der 263 navn delte samme rom, 12 variabler ble skrevet
fra andre filer enn sin egen, og 13 tidlige filer brukte noe fra senere filer. Nå:
- **Hver fil i src/ er en ES-modul** som importerer det den bruker og eksporterer det andre bruker. `src/main.js` laster dem i rekkefølge;
  `bygg.py` pakker dem til én modul med esbuild (`npm install`), så kartet er fortsatt én side (enkel) eller side + data (server).
- **Ingen modul importerer fra en senere modul.** Trenger en tidlig modul noe fra en senere (tegneløkka, husvalget, ferga), slås det opp
  i `SENERE` (tilstand.js) når det brukes; eieren registrerer det nederst i fila (`registrer({...})`). Regel 08 er rød ellers.
- **Én eier for delt tilstand.** `TILSTAND` (tilstand.js): tegneløkkas flagg (skyggekart skittent, intro ferdig, speil, sist beveget/tegnet).
  `KVAL` (kvalitet.js): oppløsning, strek, skyggelegging og trinn, med all logikk som endrer dem. Ingen annen modul skriver KVAL (regel 08).
- **Kvaliteten trappes aldri ned av seg selv** (Vegar 05.11: «akkurat det jeg har ønsket det hele tiden»). ?adapt=1 slår måleren på for test.
- **Lint per modul** (regel 08): no-undef på hver fil for seg fanger navn som ikke er importert, i tillegg til lint av den pakkede modulen.
- **Kommentarene sier hvorfor koden er slik nå.** Når og i hvilken rekkefølge står i CHANGELOG.md (kommentarhistorikken er flyttet dit).
- Omleggingen kan gjentas og etterprøves: `verktoy/omlegging-05nov/` (1 håndgrep, 2 moduler, 3 datoer; kjørt på 3b93557).

Publisering (publiser.sh, lagt om 05.11 etter at forsiden ble byttet uten ja to ganger):
- `sh publiser.sh prove` bytter bare /prove/. Forsiden og /backup/ hentes fra gh-pages slik de står.
- `sh publiser.sh forside` bytter forsiden (og /prove/ til samme bygg). Den gamle forsiden flyttes til /backup/v<versjon>-<dato>/ og føres
  i lista. Krever Vegars ja, grønne regler (eller `TILLAT_RODE='<hans ja>'`) og grønn maskinsjekk mot samme kilde.

## Hurtigsporet: /rask (10.11, PAG-1504, Vegar: «Hurtigspor først»)
Vegar skal kunne dømme et hus, få det rettet og se endringen på sekunder, ikke vente timer på full kjede + ~45 regler. Flyten er:
**Vegar dømmer hus → agent retter i kilden → commit → `sh rask.sh` → lenke til huset i saken.**
- `sh rask.sh` (egen fil, gren gate/rask) legger kildens **committede** tilstand ut på
  `pageblack-official.github.io/fredrikstad-fortress-town/rask/` på under 10 min fra commit (målt 61–174 s, 3 forsøk 10.11).
- Det **bygger enkelt** (ett samlet artefakt, ~3–4 s) og kjører **bare de raske vaktreglene** som stopper et ødelagt kart:
  bygger og laster + ingen JS-feil (`verktoy/last-test.mjs`) og regel 48 (vinduer ikke oppå hverandre). Resten av reglene hører
  fortsatt til /prove1 og /prove (publiser.sh), ikke hit. En diff mot forrige /rask-bygg sier hvilke **hus (bnr)** som endret seg
  (fra `data/bygg.json`); ett samlet artefakt kan ikke bygges per hus, så diffen brukes til lenka og rapporten.
- Det rører **bare mappa rask/** på gh-pages. /prove, /prove1, /backup og forsiden står urørt. Vanlig commit oppå gh-pages,
  **aldri force-push** (ved avvist push hentes gh-pages på nytt og rask/ legges oppå igjen). Samme deploy-nøkkel som publiser.sh (remote `pages`, alias github-sot).
- Siden viser **kilde-commit + tidspunkt** i et hjørnestempel nederst til høyre (`#raskmerke`), så Vegar ser at det er den nye.
- **Lenke per hus:** `rask/?hus=<bnr>` (bnr = bygningsnummer, f.eks. `?hus=193870325` = Hovedvakten). Et lite inline-skript gjør
  `?hus=<bnr>` om til den eksisterende delings-lenka `#hus=bnr-<bnr>` (15_lenke.js) som løfter huset og glir kameraet dit (gjenbruk av __gate/standpunkt-mekanikken i bevis-arkene). Lenka limes rett i saken der huset dømmes.
- Full dom i fart er fortsatt Vegars, på /prove/ med ekte skjermkort (maskinsjekken). /rask er det raske blikket mellom dommene.

## Brukeropplevelsen (05.11, Vegar: «kjør dette»)
- **Været** (src/23_vaer.js): MET Norway nå. Skyet = gråvær uten kastskygger (U_SOL.sky i solHer), regn/sludd/snø på eget lerret,
  tåkeslør, snø på tak/bakke/kroner (U_SOL.sno), årstidsfarge på grønt (U_SOL.aarstid). Merket oppe til venstre: temperatur og vær,
  trykk for å vise kartet i sol, skyet, regn, snø eller tåke. Test: ?vaer=sol|skyet|regn|sno|taake, ?aarstid=, ?sno=, ?vaer=0.
  LIV 2 steg 7 (20.11): menyen har to kolonner, Lys (Soloppgang, Dag, Solnedgang, Kveld) og Vær (Sol, Skyer, Skyet, Regn, Snø, Tåke).
  Lyset er en verdi (23_vaer SOLVALG/settSolValg → hendelsen 'solvalg'), ikke en konstant; solgang.js glir 4 s fra det som står i
  bildet. ?vaer=opp|ned|skyer|dag|kveld åpner med valget. Test: verktoy/liv2_meny.mjs (trykker gjennom menyen i telefonformat).
- **Søk og kategorier** (src/24_sok.js, data/steder.json): «Finn» oppe til venstre (eller / og ⌘K). Kategoriene gir nåler i kartet;
  et sted i et bygg løfter bygget og viser stedet i kortet (åpningstider, telefon, nettside, Veibeskrivelse til Apple/Google Maps).
- **Lista i Finn viser hvert sted én gang** (06.11, Vegar: Parkering hadde samme gate tre ganger): steder.py slår sammen samme
  kategori + navn + type (parkering: samme gate) til ett sted med `punkter`; kartet har én nål per plass, og kortet viser typen og
  merknaden til plassen du trykket på. Typen står ikke i navnet; gatenavn rettes etter Kartverket (kilder/gatenavn-kartverket.json).
  Regel 47 er rød ved like linjer.
- **Se på det før det går ut** (06.11, Vegar: «du er ikke i en sky lenger»): endringer i grensesnittet sjekkes med skjermbilder på
  Mac minien (ekte skjermkort), smal og bred skjerm: `PW_GPU=1 node verktoy/sok-bilder.mjs ut/enkel/index.html /tmp/sok 451 840`
  (hver kategori i Finn + kortet) og `verktoy/naal-bilder.mjs`. Bildene ses på før /prove/, ikke bare tallene.
- **Du er her** (src/25_her.js): knappen over pluss/minus. Prikken vises bare innenfor 1,4 km fra Torvet; ellers sier kartet avstanden.

## Maskinsjekken (05.11)
Testene her tegner med programvare (swiftshader) og ser ikke det et ekte skjermkort gjør: feilen 05.11 (kvaliteten falt ved første
bevegelse på Vegars iMac) var grønn i alle regler. Derfor, før forsiden byttes:
1. `sh publiser.sh prove`, vent til /prove/ har den nye kilden (`<meta name="kilde">` i siden = `git log -1 --format=%h -- src data regler bygg.py datalag.py assets`).
2. I Vegars Chrome (Claude in Chrome): åpne /prove/?skip=1, kjør innholdet i `verktoy/maskin-sjekk.js` med javascript_tool.
3. Lagre svaret som `rapport/maskin.json` og commit det. Den er rød når oppløsning, strek eller skyggelegging endrer seg etter to
   rotasjoner, når kvalitetstrinnet ikke er 0, eller når oppløsningen er lavere enn skjermen og pikselbudsjettet gir.

## Regler som må være grønne før publisering
01–04 innhold mot kildene (02: Kartverket er fasit for høyde, tegningene for fasade – Vegar 28.10), 05 én tegnekvalitet, 06 bygger og laster, 07 ingen JS-feil i bruk (interaksjonstesten), 08 ESLint på den sammensatte modulen og hver modul for seg, ingen import fra senere modul, 09 publisert versjon = VERSJON og kjent kilde på forsiden og /prove/ (artefaktbygget lagt ned 06.11; publiser.sh venter selv til /prove/ viser ny kilde), 10 ytelsestrinn 2 tegner likt som trinn 0 (mobil, nærbilde), 19 skyggekartet dekker bildet og tegnes ikke på nytt under dra, 22 overganger uten hopp, rykk og bråstopp (flyt-test). `PYTHONPATH=regler python3 regler/kjor.py` (kjører fra hvilken som helst mappe; 07 og 08 gikk bare fra prosjektmappa før 23.10).

## Agenter: brief og mottakskontroll (23.10)
Vegar: «jeg liker ikke at du ikke merker noe agenter glipper.» Derfor:
- Briefen sier hvilken kilde som er fasit, hva som ikke skal røres (src/, data/), og hvilket bevis som skal leveres: kontrollark (bilde), tall (antall, dekning, sikkerhet), og verktøyet som lagde det (så kjøringen kan gjentas).
- Mottakskontroll før noe legges fram eller bygges videre på, gjort av hovedtråden, ikke agenten selv:
  1. Mot briefen: brukte agenten kilden den fikk? (23.10: fargeagenten leste det isometriske trykket der husene er tegnet fritt; Vegar måtte peke på 2019-JPG-en.)
  2. Mot kilden: minst tre stikkprøver hovedtråden gjør selv (åpne bildet, slå opp tallet, kjøre kallet).
  3. Mot beviset: kontrollarket ses på, tallene i rapporten stemmer med fila, `git status` viser at bare rapport/ er rørt.
  4. Avvik agenten selv flagger («usikkert», «ikke verifisert») gjentas til Vegar, de forsvinner ikke i oppsummeringen.
- Det samme for egen publisering: regel 09 henter Pages og sjekker versjonen. (23.10: publiser.sh stoppet stille, Pages stod på v27 hele kvelden.)

## GitHub
Repo: github.com/PageBlack-official/fredrikstad-fortress-town. natt/samlet = kilden, gh-pages = det som ligger ute (publiser.sh prove | forside). Pages: pageblack-official.github.io/fredrikstad-fortress-town

## Fargene: regelen fra 30.10 (Vegar)
Mange husfarger kom fra Street View-bilder fra august 2010, ELDRE enn tegningene. Vegar samlet selv husfargene med Street View i 2015;
tegningene og 2019-trykket er fasit for den tiden. Regelen (koden: verktoy/tak_farge.py, streetview_farger.py, vegg_nye.py):
- TAKFARGE: ortofoto 2024 (kilder/ortofoto-2024) er nyeste kilde og ser rett ned på taket: det avgjør kuløren for alle tak. Hver
  takflate måles for seg (omrisset flyttet dit taket står i fotoet: høye tak heller 1–3 m), flatene i blå skygge tas ut; teglrødt leses
  på rødt (a* i Lab) på flatene i lys, grått på medianen i sol, kobber som blågrønt. Falmet/mosegrodd tegl og brungrå betongstein gir
  samme tall i fotoet: der, og der trær eller slagskygge dekker taket, avgjør tegningen. Samme kulør i foto og tegning: tegningens farge.
- VEGGFARGE: nyeste kilde vinner: Street View 2016 eller senere (bilde_dato i kilder/streetview/avlesning.json) > tegningen
  (kvartaltegningen lest av kontrolløren, ellers trykkfargen dømt mot 2019-trykket, ellers 2017-tegningen som vektor) > Street View
  før 2015 > udømt trykkfarge > nabohuset. Merknadene (kilder/bygg-merknader.json) vinner over alt.
- Tilnærmet riktig er nok, feil kulør er ikke lov (tak_farge.familie / samme_kulor).
- Hvert hus har `vegg_kilde`/`vegg_aar` og `tak_kilde`/`tak_aar`; verktoy/kontroll.py gir «avvik med grunn» bare når kilden for akkurat
  den fargen er nyere enn tegningen (2016+). verktoy/tak_fra_ortofoto.py er erstattet av tak_farge.py (linjene er tatt ut).
- Kontrollark: `python3 verktoy/tak_farge.py ark` -> rapport/farge/tak.png og tak-<kvartal>.png (ortofoto | modellens tak ovenfra; bare
  lokalt, viser ortofotoet). Byttene: rapport/farge/bytter.md (før -> etter, kilde, dato), rapport/farge/tak.json og vegg.json.

## Fasadesegmenter: flere fasader på ett hus (30.10, natt/fasade2)
Når Kartverkets DOM har sammenhengende møne og Matrikkelen ett bygningsnummer, men tegningen viser flere fasader på samme vegg
(egen farge, egen vindusrytme), forblir kroppen og taket ett hus (Kartverket/DOM vinner for geometri). Veggen deles i segmenter:

    python3 verktoy/fasadesegmenter.py finn [tegning ...]    forslag fra tegningene (kontrollørens kamera) i kilder/fasadesegmenter.json
    python3 verktoy/fasadesegmenter.py kobling               segmentvegger uten fasadeavlesning inn i kilder/fasade-kobling.json
    python3 verktoy/fasade_tegning.py les_for_haand <tegning>  vinduene på dem (så legg_inn i kjeden)
    python3 verktoy/fasadesegmenter.py                       rettelsen «fasadesegmenter» (i kjeden etter vegg_nye.py)

kilder/fasadesegmenter.json: «hus» per hus og vegg {a, b, segmenter: [{fra_m, til_m, tegning_rgb, flater}]}, «dom» (forslagene
sett på kontaktarket: godkjent/ikke med grunn) og «for_haand» (satt for hånd, finn rører det ikke). Bare godkjente og håndsatte hus
legges inn: finn gir mange falske (takflater, smale biter, gavler fra nabohuset). Veggen slås opp på nytt i dagens omriss (samme
retning, nærmeste), så den tåler ny grunnmur. Grensene står i andel av den tegnede fasaden (frihånd: lengre eller kortere enn modellen).
Fargen per segment: Street View 2016+ der siktlinja treffer segmentet (eller sidens «fasader» fra venstre) > tegningen > Street View før 2015.
src/07 tegner hvert segment som en veggflate i egen farge og brannmurlinjen som en 14 cm mørk loddrett kant. kontroll.py dømmer
fargen per segment (veggfarge_segmenter i avvik.json); «slått sammen» blir «avvik med grunn» når veggen har segmenter.

Vinduer ved ny brannmur (30.10): bredden på et tegnet element står i andel av veggen avlesningen ble gjort på; når huset er delt,
regnes den om til husets vegg (fasade_tegning.legg_inn), og korte vegger (2–3 m) godtar ett vindu (klassifiser). De delte husene har
igjen alle elementene fra før delingen (889).

Registrering blokkvis (kontroll.py, 30.10): hver «bit» i kilder/kvartal-kobling.json er sin egen blokk med egen forskyvning (søk ±«sok»
pt, standard 8). «kamera_fast» {w: [målestokk, dreiing, tx, ty], grunn} setter det felles kameraet for hånd når fri tilpasning har to
minima (kvartal6); resten tas av bitene, ikke av én global skala.

## Landemerkene (30.10, natt/landemerker)
`python3 verktoy/landemerker.py` (sist i kjeden, etter fasade_former.py; begge stod ikke i bygg_kjede.py før, så linjene deres ble
overstyrt når kjeden gikk på nytt). Form fra 2015-tegningene, plass og høyde fra DOM−DTM, farge fra Street View/ortofoto. To nye
gjenbrukbare elementer i src/07, styrt av data (et nytt tårn eller en ny arkade = en ny post i verktøyet, ingen ny kode):
- `deler: [{form: 'taarn', c, r, sider, skaft, krage, h, ut, tinde_h, tinder, vegg, veggs, topp, vinduer {z, b, h}, stang, flagg}]`
  (bygTaarn): mangekantet skaft, utkraget brystning med tinder, flatt tak, flaggstang, ett rundbuevindu per side. Rådhustårnet.
- `arkader: [{a, b, z0, h, topp, n, bredde, dybde, mork}]` (bygArkade): rundbuer med dybde langs veggen a→b, ramme i veggfargen og
  mørk bakvegg. Rådhusets gatefasade og gårdsarkaden på 13394024 (Kvartal10).
Høyder som tilpasningen per hus måler feil (tårn i omrisset, DTM på vollkrona ved Voldporten) står for hånd med grunn i
kilder/hoyde-unntak.json; rapport/hoyder/legg_inn.py legger dem inn og regel 02 måler mot dem. Voldportens portmur står i data/porter.json
(med kilde). verktoy/kontroll_iso.mjs slår av frustumtesten under kontrollrenderen (portbygg og bygg med deler ble kastet før).
Rapport: rapport/landemerker/landemerker.md.

## Atrium, vingemurer, terrengflikker og statuen mot fotoene (30.10, natt/atrium)
Tre nye gjenbrukbare elementer, alle styrt av data og lagt inn av `verktoy/landemerker.py` (sist i kjeden):
- `bygg.atrium {gaard, kant, z, topp, glass, ramme}` (bygAtrium, src/07): innglasset gårdsrom med karm og glasspyramide (kvadrat) eller
  glassvalm (rektangel), sprosser i karmfargen. Ringtaket rundt står i tak2/gavl2 og regnes av `atrium_tak()`: rett skjelett med
  gårdsrommet som hull der bare veggene i `takfot` har takfot (resten er brannmurer); med konvekst gårdsrom er det eksakt,
  t = min(min_s d_s, max_k w_k·g_k), og helningen per gårdsromskant (w_k) og h/th tilpasses Kartverkets DOM−DTM (`atrium_hoyde()`).
  Postene står i `kilder/atrier.json` (et nytt atrium = en ny post); `tak_farge.py` tar gårdsrommet ut når takfargen måles.
  Første bruk: 16308102 (Kvartal14). h/th står i kilder/hoyde-unntak.json; landemerker.py sier fra hvis DOM-tilpasningen flytter seg.
- `porter[].vingemurer [[x0,y0,x1,y1,h0,h1,tykk]]` og `porter[].bunn` (src/10): skrå murer ved porten, toppen fra h0 ved porten til h1
  ved foten, over veien i porten. Voldporten: SØ fra Street View 2010/2019 og ortofoto 2024 (foten), NV fra Street View 2010.
- `data/terrengflikker.json` (src/08): Kartverkets DTM lagt over det beregnede festningsterrenget der det er feil, med myk kant.
  Voldporten: vollen i terrenget stod 12 m for langt øst og 3 m for høy, så buen og murene stod i en eng. Hele festningsterrenget
  bør på sikt lages fra DTM på samme måte (det beregnede terrenget er OSM-voller + brosjyren).
- `arkader[].felt {z0, z1, bredde, dybde}` (bygArkade): høye innfelte felt over hver bue i etasjen over (13394024, Kvartal10).
Statuen (src/20, data/statue.json): posituren rettet etter Google Street View mai 2024 (rett forfra) og aug. 2010 (figurens venstre
side), sett i Vegars Chrome (bare som arbeidsreferanse, ikke i repoet; URL-ene står i kildene).

## Tegnede hus uten modellhus (30.10, natt/manglende)
Kontrollen finner flategrupper i 2015-tegningene uten modellhus under («tegnet_uten_modell»). `verktoy/manglende.py` legger hver gruppe
ned på bakken (tegningens kamera baklengs: bunnkanten på z = 0, hele gruppen på z = 0 og 7 m) og lager kontaktark med kildene som avgjør
om huset finnes: tegning | modell | ortofoto 2024 og 2019 | kommunekartet | DOM−DTM i dag (Kartverket) og 2015 (kommunens laserskanning
fra tegningsåret, skiller «revet etter 2015» fra «tegnet fritt»).

    python3 verktoy/manglende.py liste       gruppene fra rapport/kontroll/avvik.json med plass på bakken (rapport/manglende/grupper.json)
    python3 verktoy/manglende.py signaler    kommunehus uten modellhus, skjulte hus, matrikkelpunkter og høyde > 2,5 m utenfor modellhusene
    python3 verktoy/manglende.py ark [T …]   kontaktark rapport/manglende/<tegning>-<nr>.jpg (bare lokalt)
    python3 verktoy/manglende.py se x y [r]  de samme kildepanelene for et punkt

Dommen per gruppe står i kilder/bygg-merknader.json «tegnet_uten_modell» (tegning, senter_pt, utfall, kategori, grunn) og leses av
kontroll.py avvik: med dom blir gruppen «avvik med grunn» (eller «lagt inn»), uten dom «feil». Et hus som finnes og mangler, legges inn
med kilder/husdeling.json («nye»/«deling») eller rettelseslaget; et hus Vegar tegnet som egen bit, kobles med «biter» i kvartal-kobling.json.
Kommunens DOM/DTM 2015 hentes av `hent_2015()` til rapport/hoyder/kilder/*2015_25832.tif (bare lokalt, lisens ikke avklart).

## Vinduene mot 2015-tegningene, runde 2 (31.10, natt/vinduer2)
Kontrollen (`kontroll.py avvik`) gikk fra 10 til 0 «feil» for vinduer; dørene har ingen «avvik» uten grunn. Det som ble bygd:
- Merknadene (kilder/bygg-merknader.json, `bygg_merknader.py`) har fått: `ved` [x, y] (velger veggen nærmest punktet når flere
  vender samme vei), `plass` [fra, til] (gjelder bare den delen av veggen, andel fra venstre sett utenfra), `rader_u` (vinduene der
  tegningen har dem, per etasje nederst først; en tom rad er en etasje uten synlige vinduer) og `bare_telling` (Vegars/Claudes
  håndtelling til kontrollen; vinduene fra fasadeavlesningen står). Kontrollen leser de samme feltene (rader uten vinduer telles ikke).
- Slått sammen hus (husdeling «sammen»): en vegg-merknad på det skjulte huset gjelder delen av vertens vegg som det gamle omrisset
  dekker, og vertens egen merknad resten (Artillerigården 868061 + 869572: 7/8 og 6/8 vinduer på hver halvdel).
- Kirka: buevinduene og dørene i skipet er data (`bygg.kirke.vinduer`, laget av `fasade_former.py` fra merknadene på kirka, ellers
  regelen src/06 hadde: 3 på lange vegger, 2 på korte, ingen ved tårnet). src/06 tegner dem; glass og dørblad har materialet
  `userData.vindu`, som `kontroll_iso.mjs` tegner som vindu (flatetype 3). Før så kontrollen null vinduer på kirka.
- Kontrollen gir «avvik med grunn» når modellen har nøyaktig det tegningen viser på veggen, men noen elementer står bak et nabohus i
  kontrollbildet (frihånd i tegningen), og når veggen er en arkade fra landemerker.py (buene er strek i tegningen, ikke hull).
  Rådhusets dør følger rådhusets grunn (sett i utsnittet: én rundbuet dør i endefeltet).
- `kontroll_iso.mjs`: id-passet leser det opprinnelige materialet (før så det kontrollmaterialet fra forrige pass), og en side som
  laster seg på nytt etter tapt WebGL-kontekst (programvare-GPU etter mange store bilder) gir én ny runde for jobben, så alle 18
  tegninger kan rendres i ett kall.
- `fasade_tegning.py les_for_haand <tegning> --bare id1,id2` leser bare husene med endret håndkobling på nytt; en full omlesing kan
  flytte gamle avlesninger til andre vegger når omrissene er endret siden (Kvartal2BITMP: 868096/pb-62).

## Tøihuset i fløyer (31.10, Vegar: «id-dele opp det bygget slik det faktisk er i dag»)
Tøihuset (bnr-193870279) er delt i tre fløyer med egne id-er: nordfløya mot Tøihusgaten (pb-68), østfløya mot Laboratoriegaten
(bnr-193870279, der matrikkelpunktet står) og sørfløya (pb-69). Kuttene står i kilder/husdeling.json og følger innerveggene fra
innerhjørnene; hjørnene går til nordfløya og sørfløya. «felles_tak» gjør at fløyene står som ett bygg:
- tak_enkel.py regner taket for hele omrisset (unionen av fløyene, originalens tegningsspek) og klipper flater og gavler per fløy;
- rapport/hoyder/legg_inn.py gir alle fløyene samme vegghøyde og takhelning (snitt veid med grunnflaten);
- husdeling.py gir fløyene navn («navn» i delingen), brosjyreteksten og feltet «floyer» (alle id-ene i bygget).
Leietakerne: kilder/virksomheter-plassert.json, lagt oppå data/virksomheter.json og data/adresser.json av
verktoy/virksomheter_plassert.py (siste steg i kjeden). «plassert» flytter en virksomhet fra Enhetsregisteret til riktig fløy,
«steder» legger til steder som ikke står der, og «hele_bygget» betyr at plassen i bygget ikke er kjent. Huskortet viser fløyas egne
steder øverst og de andre under «Også i Tøihuset»; adressen og bygningsnummeret står på alle fløyene.
Plassert med kilde: Fredrikstad Museum i nordfløya, Atelier & Galleri Tøihuset i østfløya. Uten kjent plass: Tøihussalen,
Bombardersalen, Kostymeloftet, Månefestivalen. Ikke lagt inn: husflidslaget, kunstforeningen, militærhistorisk museum, Østfold
Teater og Studium Actoris (bare i en udatert artikkel på lokalhistoriewiki). Vegar kan rette plassene i kilder/virksomheter-plassert.json.

## Lenka husker utsikten (02.11)
Hashen er `#view=lat,lon,zoom,pitch,bearing` (MapLibres egne tall: 5 desimaler på gradene, 2 på zoom, hele grader på vinklene), og
`&hus=<bygg-id>` når et huskort er åpent (f.eks. `#hus=pb-68` = Tøihuset, nordfløya). Koden står i src/15_lenke.js:
- skrives med history.replaceState (ingen nye historikkinnslag) når kameraet har stoppet (moveend), når et kort åpnes/lukkes, og ved
  pagehide/visibilitychange; også i localStorage (`smart-old-town:utsikt`), men den leses ikke ved oppstart: uten hash går introen.
- en lenke med view= eller hus= hopper over introen og solintroen (som ?skip=1, 15_loop map.on('load') kaller lenkeStart());
  hus= kaller velgHus som et klikk, så kortet, løftet og kameraets glid er de samme. Lukkes kortet (×, Esc, dra ned, nettleserens
  tilbake), forsvinner hus=; etter tilbake skrives utsikten på nytt ved popstate. Kortets historikkinnslag (kort_.historikk) er uendret.
- ugyldig hash ignoreres: tall som ikke er tall, et senter utenfor kartrammen (GRENSE+300 m), et hus som ikke finnes eller er skjult.
  Zoom og pitch klemmes til kartets grenser, bearing til −180…180.
- «Del» i huskortet: delingsarket på berøringsskjerm (navigator.share), ellers utklippstavla (med execCommand som reserve i sandbox);
  haken i knappen er bekreftelsen. Lenka er sidens egen adresse + hashen; i claude.ai-artefakten er det sandboxens adresse.
- history og localStorage står i try/catch; kartet virker uten dem (sandboxen i artefakten).

    node verktoy/lenke_test.mjs ut/enkel/index.html [mappe]   view=, hus=, flytting, lukking, tilbake, Del, ugyldige hasher, sandbox

## Mobilens sluttbilde (02.11)
Vegar 02.11 13:23, med skjermbilde fra iPhone: «Uansett versjon vil jeg at denne stillingen skal være siste frame på mobilvisningen».
Stående skjerm (bredde/høyde < 0,8) ender introen med asimut 193, faktor 1,22 og sentrum [12,67] (MOBIL_START), høyde 40°.
Bildet viser Torvet med statuen i midten, Det gamle rådhus bak, kirka oppe til høyre og elva nederst.
Faktoren regnes mot skjermhøyden, så utsnittet blir det samme på alle telefoner. Bred skjerm er uendret (asimut 200, faktor 1,3, [25,25]).
Fasit: rapport/mobil-sluttbilde/fasit.png. Regel 35 vokter tallene. De endres bare etter ny dom fra Vegar.

## To tomler som slipper hver for seg (02.11)
Vegar 02.11 14:18, mobil: «hopper bildet ganske langt mot venstre når jeg slipper tomlene».
Årsaken: tregheten måler farten fra midtpunktet mellom fingrene. Når den ene tommelen slipper, hopper midtpunktet til den som er igjen, og hoppet ble lest som et kast på 267–352 px.
Rettelsen ligger i src/15_bevegelse.js: målingen skjøtes når antallet fingre endrer seg, så farten fra hånda fortsetter uten hoppet.
Test: node verktoy/tomler_test.mjs ut/enkel/index.html. Den sjekker begge tomlene og én finger som kontroll. Gammel versjon får FEIL, ny får OK, og glir ca. 30 px slik ekte fart skal gi.

## Avvikslista og hus med eget fasadeverktøy (02.11, natt/avvik)
Vegar 02.11 16:44: «Kan du holde styr på dette slik at ting du gjør ikke havner i glemmeboken». Hver feil står i kilder/avvik.json til
den er rettet ved kilden, bevist (før/etter-bilder i rapport/avvik/) og har en vakt (regel eller test). Regel 36 er rød så lenge en sak er åpen.
- Kasernen (bnr-193867537) har eget fasadeverktøy: `verktoy/kaserna.py` (hotellet etter ombyggingen, SG&CO-illustrasjonene; dørene i
  gården og porten i muren mot gata fra Kvartal11). `datalag.EGNE_FASADER` gjør at de generelle fasadeverktøyene hopper over huset, og
  kaserna.py står i kjeden etter landemerker.py. 29.10–02.11 lå Kvartal11 og Street View 2010 over (veggen mot torget: 11 av 45 vinduer).
  Regel 37 sammenligner det effektive bygget med `kaserna.beregn()` og teller vinduer per akse på hver yttervegg.
- Gårdsmurene (data/teglmurer.json) skrives av kaserna.py: `port` er en port i muren, `aapninger` [fra, til, id] der et portbygg
  (data/porter.json, typ mur) står i muren, så muren ikke går gjennom buen (src/19). Regel 38 passer på at porter og murer er fri for
  småbygg og at ingen mur går gjennom et portbygg.
- bakke.py: sonen rundt hus der ortofotoet ser tak og vegg i stedet for bakken er 0,2 × mønehøyden (minst 1,25 m). Med 1,25 m for alle
  ble Kasernens tak som heller ut over torget lest som tre «bed» langs fasaden.

## Bakkelag, sokkel og Street View-koblingen (02.11, natt/avvik, A8–A12)
- Bakkelagene (A8): flatene på bakken ligger bare centimeter fra hverandre. Rekkefølgen avgjøres av `bakkelag(mat, lag, underlag)` i src/03
  (polygonOffset): terreng/brostein 0 < veier 1 < flater 2 < parkering 3 < gress 4, og hver farge i et lag har eget underlag. Et nytt bakkemateriale
  skal få lag, ellers flimrer det i fart. Veiene (src/08) deles opp til halve terrengrutenettet og legges minst 6 cm over terrenget. Regel 42.
- Sokkelen (A9/A10): `sokkel {h, farge, skygge, type}` tegnes bare av src/07 (3 cm ut, vinduene 5 cm), løftes med huset. `type: naturstein` gir
  steinmønster (src/05, mat(..., {stein})). verktoy/sokkel.py (i kjeden før bygg_merknader.py) leser «kjeller_sokkel» i Street View-avlesningen;
  merknadene og kaserna.py går foran. Regel 41.
- Street View-koblingen (A12): verktoy/sv_kobling.py (i kjeden før streetview_fasader.py) sjekker hver observasjon med stråler fra kamerapunktet
  (pano_url) og skriver dommen i kilder/streetview/kobling-geometri.json. Alle verktøy leser avlesningen gjennom `sv_kobling.les()`: bare
  observasjoner som peker på huset, og nyeste godkjente observasjon er hovedavlesningen. 02.11: 78 av 332 observasjoner (48 hus) pekte på et annet hus.
  Regel 43. Vegars egne dommer (som Mormors Café, okergul) står i kilder/bygg-merknader.json.
- Regel 39 kjører kjeden i en kopi: alt i data/ skal være det kjeden gir. Et felt som kopieres ved husdeling (husdeling.py), må stå i unntakslisten
  hvis et senere verktøy setter det (sokkel, 02.11).

## Blanke vegger, steinetasje og brostein på brostein (02.11, natt/avvik, A10/A13–A15)
- verktoy/blanke_vegger.py (i kjeden etter landemerker.py): en fri vegg på minst 3 m uten vinduer får vinduer i husets rytme, med mindre
  tegningen, en merknad eller Street View sier at veggen er blank. bygg_kjede.py tar ut linjene før kjeden går (de bygger på resultatet). Regel 44.
- Utegnede vegger på tegnede hus får husets tegnede vindusrader, ikke reglenes 3-meters etasjer (fasade_tegning.rader_som_tegnet).
  Vinduer over takfoten som ikke hører til en ark, tas ut i datalag.hoyden_styrer.
- sokkel.etasje: steinen går fra bakken til underkant av andre etasjes vinduer; sokkel.hele: hele veggen. Høyden regnes i
  datalag.sokkel_etasje hver gang. sokkel.py setter dem fra Street View-materialet («1. etg naturstein», «murt naturstein»). Regel 41.
- Portaler (porter typ mur) uten dømt farge får grått puss (vegg_nye.py, PORTAL_PUSS). Regel 38.
- Brostein tegnes ikke oppå brosteinsgrunnen (src/03 iBrostein; src/08 veier, src/17 flater): streken tegnet kanten som skjøt. Regel 45.


## Arbeidsdeling: minien gjør jobben, metoden ligger her (08.11, Vegar)

Kartet bygges på Mac minien (ekte GPU, synlig Chrome for Street View). All metode skal kunne kjøres herfra, steg for steg, av en agent
uten forhistorie: det er grunnlaget for en skill som lager neste by raskere. Derfor:
- Hvert steg er et skript i repoet. Ingen engangskode i en chat eller i skyen; trengs et steg som ikke finnes, legges det inn her først.
- Lærdom skrives her samme dag (feller under), ikke bare i en samtale. Agenten på minien kjenner bare det som står i repoet.
- Publisering skjer fra minien: `sh publiser.sh prove1` pusher med egen deploy-nøkkel (remote `pages`, ~/.ssh/sot_deploy), vanlig push, aldri force.
- Før du melder en feil: sjekk kilden (status i Paperclip, prosessen med ps, loggen, siden ute). Et merke eller et notat er ikke en feil.

## Rettede fasader fra Street View (07.–08.11)

Vei: `verktoy/sv_rett_plan.py <id…>` (env UNNTA = prøvde panoramaer, SV_UT = skuddfil) → `node verktoy/sv_hent.mjs <skudd> <utmappe> d/3`
(tre nettlesere, synlig Chromium) → `verktoy/vegg_for_skudd.py` + `verktoy/rett/anslag_u.py` → hjørner etter `verktoy/rett/HJORNER.md`
→ `verktoy/rett/rett.py` → elementer i meter etter `verktoy/rett/ELEMENTER.md` → `verktoy/rett/overlegg.py` (kontaktark) → øyekontroll
→ `verktoy/rett/konverter.py` → `kilder/gate/rett-*.json` → `verktoy/bygg_kjede.py` (fasade_rett.py sist) → kontroll → regler → publiser.
Tall: runde 3: 281 skudd → 24 vegger; runde 4: 175 → 24; runde 5 (bare simulerte hus): 48 → 0 (alt bak trær, voll, mur).

Feller (alle sett 07.–08.11):
- Kontroll per vegg: antall elementer i datalag på veggen = antall lest (≥ 0,25 m). Tellingen fanger ikke alt: lag også før/etter-bilde
  med gatekameraet fra samme standpunkt (git stash data + flytt rett-fila ut, bygg, render; legg tilbake).
- Kirka har egen modell (bygg.kirke.vinduer i fasade_former, tegnes i src/06). Vind på kirka gir doble buevinduer. fasade_rett hopper over `x['kirke']`
  og datalag.EGNE_FASADER (Kaserna).
- Typ 2 (port) tegnes alltid med rundbue (src/07). Rett port = typ 1. Bue må leses («bue»: 1) for å få typ 2.
- En vegg kan se «ferdig lest» ut men bare delvis være målt: 75 vegg4 (PAG-1597, 3d) hadde 1. etg lest vindu-for-vindu
  i 3b/3c, mens 2. etg hele tiden sto som en jevn plassholder-rytme i `rett-v4-kjerne.json`. fasade_rett (sist i kjeden) tegnet
  plassholderen tro — ingen regel overstyrte. Les ALLE etasjer i meter, ikke bare bakkeplanet, før en vegg kalles ferdig.
- Vinduer som når over takfot − 0,1 m fjernes av datalag (A13). fasade_rett kapper karmen 0,15 m under takfot.
- h = 6,0 er standardhøyde på umålte småbygg: rettingen strekkes feil. Avvis.
- Samme Street View-bilde kan bli valgt for to hus (870317-6 / pb-2-0): avvis begge.
- Veggfarger bare fra bilder 2016 og senere; vinduer og dører fra 2010-bilder er gyldige (Gamlebyen er fredet, de endres ikke).
- Vegger publikum ikke ser (bakgård, inn mot nabo) simuleres etter reglene og holder ikke et hus åpent.
- Regel 22 var rød 07.–08.11 uten feil i kartet: kortets CSS-overgang går på ekte tid, testens klokke er falsk. flyt-test.mjs venter nå til kortet står.
- `publiser.sh` krever regelrapport kjørt mot siste kilde-commit: commit først, så reglene (~35 min), så publiser.
- Python-heredoc inni osascript → ssh feiler stille. Skriv skriptet til fil og kjør fila.
- Gatekameraet (`front_stand.py`) kan stå inne i et annet hus: les bildet før du bruker det som bevis.

## En oppgave på N hus er N hus (08.11, Vegar: «Jobben var 28 hus»)

PAG-1467 kontrollerte 28 hus, lukket 6, rettet ingen og ble satt til done, og skyøkta meldte det videre som ferdig. Regel:
- «Usikker» og «åpen» er ikke sluttstatus. Er noe usikkert, skaff bedre bilde eller les det i meter (metoden over). «Aldri gjett» betyr «les det», ikke «la det ligge».
- `verktoy/rett/ferdig_sjekk.py` skal gi exit 0 før oppgaven settes til done. `trenger_vegar` krever spørsmål og hva som er prøvd.
- Meld antall lukket av antall bestilt, ikke at en oppgave er «done».
## Veggfarger fra Street View (08.11)

Oppgaven står i `rapport/farger/OPPGAVE.md`. Vei: `verktoy/rett/farge_liste.py` → `farge_kandidater.py` (filter) → kontaktark og øyet → `--flett` → `farger_inn.py` → `bygg_kjede.py` → `farge_kontroll.py` → regler → publiser.
Ordene står i `verktoy/rett/FARGER.md`.

Feller:
- `farge_kandidater.py` er et filter, ikke en dom. Fasit (28 bilder) ga 0 feil kulør, men uavhengig kontroll mot lesninger for hånd ga 7 avvik på 31 hus: nabohus (Googles posisjon 3–5 m feil), hvit i sol som egentlig er lys beige (bildet er utbrent), tegl med hvite bånd. Ingen lesning inn uten øyet.
- `farger_inn.py` bytter ut ALLE sider merket «rettet fasade 07.11». Gi den alltid hele `kilder/gate/farger-rett.json` (bruk `--flett`), ellers forsvinner de gamle.
- Grå i bildet kan være blågrå, rosa eller hvit i skygge. Grønn og blå er det samme som løv og himmel i tallene. Disse blir aldri kandidater fra skriptet.
- `sv_rett_plan.py` krever at hele veggen er i bildet; det er strengere enn farge trenger. Med `MIN_AAR=2016` og UNNTA er det få skudd igjen: panoramaene fra 2024 er stort sett hentet allerede, og de som mangler ser ikke hele veggen.
- Google-bilder skal ikke i git: ny hentemappe får egen `.gitignore` med `*`, kontaktark i `rapport/farger/ark/`.
- `verktoy/rett/FARGER.md` lå bare i skyen til 08.11 (LESMEG-regelen: alt skal ligge her).

## 09.11 Dom-ark
ferdig_sjekk exit 0 betyr bare at feltene er fylt. Ved oyekontroll av 26 tegnet holdt 13 (farge, kamera, utbrent bevis). Kilder: status/sot-tegnet-28.md. Regel: farge vurderes som riktig kulor (gront hus gront), ikke noyaktig tone. Oversiktsbilde med skjermpunkt: verktoy/oversikt_ring.mjs.

## Nattlys per vindu og vinduer oppå hverandre (09.11, PAG-1496, natt/vindu-lag)

**Nattlyset satt per piksel, ikke per vindu.** I src/07 (`vindMat`) ble `paa` (lys inne om kvelden) regnet av `floor(vWq.xz*0.7)+floor(vWq.y*0.4)` i fragment — et rutenett på ca. 1,4 × 2,5 m lagt over hele byen. Et vindu som krysset en rutekant ble halvt lyst og halvt mørkt. Fiks: regn `paa` per instans i vertex (`vPaa=step(0.34, fract(sin(dot(floor(instanceMatrix[3].xz*2.)+floor(instanceMatrix[3].y*2.), vec2(12.9898,78.233)))*43758.5453)))`) og send som varying. Da er hvert vindu helt lyst eller helt mørkt. Test: `?natt=0.9` ved bnr-193868452, ekte GPU (verktoy/bilde.mjs, `EKSTRA='&natt=0.9'`).

**Dobbeltlag: samme fasade lest to ganger.** Vinduer som lå oppå hverandre i bygg[].vind kom IKKE fra data/bygg.json (ren der) — de kom fra rettelseslaget. Rotårsak i `verktoy/gate_avlesning.py`:
- `lag_fasade_maalt` bruker `deler=(k,n)` bare i x0/x1-grenen (linje 191–196). Bildeboks-grenen (`u0`, linje 183–189 → `fra_bilde`) mapper til ABSOLUTTE veggkoordinater og hopper over `del/deler` helt.
- `MAALT_FOR[(id,wi)]` (modul-global) samler lesninger per vegg og `kjor()` skriver `resten + gate` ved ren konkatenering (linje 303/310/324) — ingen sammenslåing eller dedup mellom to lesninger.
- Følge: for bnr-193868452 hadde veggen med normal −0.4,−0.9 to Street View-datoer (del 0/2 = 2010, 11 bokser; del 1/2 = 2024, 7 bokser) som begge dekket samme veggdel og ble lagt oppå hverandre → 18 elementer i to rader (z≈2,6 og z≈3,6). De to radene er GENUINT uenige om høyde (ulik øyehøyde/kamera 2010 vs 2024).

**Slik ble det rettet (PAG-1496, 09.11):**
- **bnr-193868452 — re-lest fra den brukbare vinkelen.** aug. 2010-skuddet (`rapport/gate/sv/bnr-193868452-0.jpg`) viser hele den gule fasaden rett nok forfra; mai 2024 er skrått og bygget er malt om. Huset er 1½ etasje: ÉN vindusrad på veggen + arker i taket (lest for seg som «7 arker»). Fiksen: i `kilder/gate/avlesning.json` droppet jeg mai 2024-lesningen (standpunkt -1) og satte 2010-lesningen (-0) til `deler:1`. Da gir gate_avlesning én ren rad (21 vinduer, 0 overlapp). Dette er «les veggen på nytt fra den brukbare vinkelen» — ikke flikk: 2010-tallene står som de ble lest.
- **Generator-overlappene — nytt kjede-steg `verktoy/avdobling.py` (sist, etter fasade_rett).** Skyver overlappende vinduer fra hverandre (ekte duplikater, brøk ≥ 0.6, droppes) per vegg OG mellom hus, med samme overlapp-definisjon som regel 48. Idempotent (egen GRUNN fjernes først, som blanke_vegger). Fanget alle de andre: bnr-193868479 (antatt-duplikat 97 %), bnr-193972012 og bnr-193870279 (kvartaltegning, rader for tett), bnr-193820573 (streetview, to brede dører), og Provianthus↔Brannbatteriet (pb-1 var samme fasade lest to ganger, 100 % mellom husene → pb-1-laget droppet, Provianthus beholdt alt). `kilder/avdobling-unnta.json` holder de maalt-veggene som skal re-leses utenfor (de flikkes aldri).
- **bnr-193972276 — ingen brukbar vinkel.** mai 2024-skuddet er for skrått og veggens nære hjørne går ut av bildet; nov 2020 peker på festningsmuren. Da kan ikke `rett` rette ut hele veggen. Per regelen «finnes ingen brukbar vinkel: si det, ikke gjett» lot jeg den stå (unntaks-lista) og meldte den til Vegar i stedet for å gjette. Den tall-leste overlappen (tall vinduer tolket som to etasjer) venter på en bedre kilde / Vegars øye.

**Ny regel 48 (`regler/48_vinduer_ikke_oppaa_hverandre.py`).** Flagger overlapp > 5 % av minste vindu, per vegg (normal samme vei, sentre innen 0,6 m) OG mellom hus. Kjøres mot kartdata (datalag), ikke råfila. `publiser.sh` fikk HARD stopp på regel 48 i alle moduser (også /prove og /prove1, der andre røde regler ellers slipper gjennom): rød = ingen publisering. Lærdom: en overlapp-regel som dømmer sluttdataene fanger alle kilder (maalt, antatt, tegnet) på én gang. «Rett i kjeden» (avdobling), «les på nytt der det går» (452) og «regel som stopper utgang» (48) er tre ulike beskyttelser; den latente gate_avlesning-bugen (deler ikke brukt i u0-grenen) er dokumentert, men ikke patchet — å klippe absolutte u0-lesninger kunne flyttet vinduer på andre deler-hus, og regel 48 + avdobling fanger uansett dobbeltlaget.

## Fletting av gate/innhold → gate/kamera + /prove1-publisering (12.11, PAG-1497, «0 kjør»)

Fletta hus-innhold + leservei (gate/innhold, def6d24+3a25da8) og Hotell Kasernen-koden (98873af) inn i fort+mobil-grena (gate/kamera, 486a7d9+db1f73f). `git merge --no-ff gate/innhold`. Feller og metode:

- **Kilden flettet rent — bare avledede filer kolliderte.** src/24,26,30,main.js,16 (begge grener rørte dem) auto-flettet uten markør. Konfliktene lå kun i `ut/enkel/index.html`, `ut/server/*` (genererte) og `rapport/01`,`rapport/06` (QA-rapporter). Regel: genererte ut/ **bygges på nytt** fra flettet kilde (`py/bin/python3 bygg.py enkel` + `server`), aldri «velg side» — da kan du miste den ene grenas kildeendring i det byggede resultatet. For rapport/01,06: ta gate/kamera-sida (`git checkout --ours`) — gate/innhold-sida var en **krasj** (`cv2 'NoneType' has no attribute shape`) fordi det worktreet mangler lisensiert `kilder/ortofoto-2024/`. Rapportene regenereres uansett av `regler/kjor.py` etterpå.
- **kjor.py full runde tar ~20 min, ikke 2.** Browser-reglene (19,22,32,33,34,35,46,48) er trege også på Metal. Kjør i bakgrunnen (`nohup … &`) og poll på PID / `rapport/rapport.md`-mtime — ikke med 2-min timeout. kjor.py buffrer stdout (loggen ser tom ut til slutt) og skriver samlerapporten `rapport/rapport.md` FØRST helt til sist. Rule 22 (flyt) krasjet i en tidligere kjøring på et playwright-artefakt-spor, men gikk grønt på ny kjøring — flaky, ikke ekte feil.
- **02 er kjent rød sammen med 03.** CEO-porten sa «03 kjent rød, 10/48/49 grønn, noe annet rødt → stopp». Men regel 02_hoyder_maalt (142 hus uten sikker Kartverk-høyde) er den samme data-QA-røde som 03 og var byte-identisk rød FØR fletting — altså ikke en regresjon. `publiser.sh prove1` lister 02+03 og slipper dem gjennom ved design (bare 48 og 49 er hard-stopp på prove/prove1). Sjekk alltid om en «annen» rød er lik pre-merge-tilstanden før du stopper.
- **Skjermkort av hus-kort og gjeste-visning (ekte GPU).** Hus-kort åpnes rett via URL: `index.html?skip=1#hus=<bygg-id>` (LENKE.hus i src/15_lenke, kjører velgHus ved last). Gjeste-visning: `?gjest=<id>` (leser data/partnere.json, åpner på partnerbygget, «åpner 2027»-nål). Gangtid i et stedkort: `?gjest=kasernen` + `window.__sok.velgSted('<navn>')` → kortet viser «N min å gå fra Hotell Kasernen». Finn-lista viser «N min unna» på turene. Vanlig kart (uten `?gjest=`) er uendret — ingen hotell-merking, ingen gangtid-regning (gange.js bygger nettet lat, bare når noen spør).
- **Kontaktark bygges med PIL på minien** (`py/bin/python3`, PIL 13): crop venstre kortfelt (x 6–444, y 58–772) fra PC-bildene, grid 5×2 + hotell-rad. Lagret `20 Paperclip/.../status/sot-kasernen-innhold.jpg`.

## Isegran-fortet (pb-4): mål vinkler i ortofotoet, ikke på øyet (PAG-1557, 12.11)
`b.fort` (satt via `data/rettelser.json`, tegnes i `src/07` under `if(b.fort)`) har tre vinkel-/målfelt med kilde: `aapning` (grader, åpningens retning mot land), `aapning_m` (åpningsbredde i meter, parallelle vanger), `elveside` (grader, gangbanens/bjelkenes side — **avledet av vannet**). Feller:
- **Vinkelkonvensjonen er data-planet, ikke kompass.** `P(r,a)=cx+r·cos a, cy+r·sin a`; +x=øst, +y=nord, a mot klokka fra øst. En tidligere økt satte `aapning=268, elveside=50` på øyemål — 268° peker rett i **vannet** (sør), ikke mot stien, og 50° (NE) er feil elveside. Riktig: **åpning 214°** (SW, der grusstien kommer inn fra land), **elveside 335°** (SE, der elva faktisk ligger). Mål alltid i `flis_-448_-192` med et vinkel-rutenett tegnet fra `cx,cy` (verktoy-snutt: `flater.ortofoto` + ticks per 5°), og kontroller mot to uavhengige holdepunkt: åpningen skal ligge omtrent **motsatt** kruttkjeller-bygget (mørkt tak i NE), og `elveside` skal peke på faktisk vann (nærmeste kant i `data/vann.json`, her 340°).
- **Elvesida skal avledes av vannet, ikke av åpningen.** Ikke `g0+π`. Nærmeste vann-kant til `(cx,cy)` i `data/vann.json` ga bæring 340° (invers-kvadrat-vektet 330°) → satt 335°. Gangbanen går fra åpningens elvesidevange og rundt til `elveside`.
- **Åpningen er et parallelt gjennombrudd**, ikke et kakestykke. `iGap` fjerner mur der mid-radius-punktet ligger innenfor ±`aapning_m`/2 vinkelrett på retningen; vangene bygges som to flate, parallelle endeflater (asin-vinkel per radius). Et radialt kutt (gammel `aapning_bredde` i grader) blir bredere utvendig — feil.
- **Bevis-render:** map har trær rett ved åpningen som skjuler den i skrå vinkel; et nær-topp-ned-skudd (`?hoyde=66`, pitch ~24) viser åpning + gangbane rent. Zoom er klemt på faktor 6 (`maxZoom=zoomFor(6)`), så nærbilde av døra lages ved å **croppe** et zoom-6-bilde, ikke zoome mer.

## Isegran-fort v6 — Fables rettinger (12.11, PAG-1557)
- **Dørgruppas retning: `rotation.y = g0`, IKKE `-g0`.** three.js: lokal +x (1,0,0) går til (cos θ,0,−sin θ); modellretning azimuth a er (cos a, 0, −sin a). Så for at døra skal vende mot åpningen (a=g0) må θ=g0. `-g0` speiler og døra peker 146° feil vei (Fable: «peker mot vest»). Døra ligger bakerst (`dd=ri−4`, retning `g0+π`), haugen (torvtaket) ~1,9 m høy (SphereGeometry hemisfære, scale.y≈0,66) så den leses som haug, ikke sirkel på plenen.
- **To-tonet plen = pb-4-hull i det gamle terreng-bitmapet, ikke en skygge.** `src/08` `gress(x,y)` er `gammel(x,y)` (bakt bitmap TER0) `|| FEST`. pb-4 var et bygg, så bitmapet har ikke gress der → lys bar bakke inni fortet. Et flatt plen-disk oppå ble en NY feil (bright flat vs. tegnet, penselstrøk-plen). Riktig fiks: legg fort-interiøret (`ri`) inn i `gress()` som egen sone, så terrenget selv tegner plen der (samme materiale/tekstur, ingen søm). «Ikke mal over» = ikke legg et disk oppå; fiks kilden til gresset.
- **Trær foran åpningen: utvid `FORTSONER` (src/12) med en approach-sone**, ikke flytt enkelttrær. `{x:cx+(ro+7)cos(aapning), y:cy+(ro+7)sin(aapning), r:9}` fjerner trærne på grus-tilkomsten utenfor åpningen. Regelen leser `b.fort.aapning`, så den følger med om åpningen flyttes.
- **Steinflate + fundament:** lys brostein-flate (BoxGeometry, y≈0,05) langs g0-aksen fra åpningen til døra; fundamentet er ÉN firkant av fire lave murer (ikke løse klosser) — Fable pkt 3.

## Isegran-fort v7 — Fables andre runde (12.11, PAG-1557)
- **Flate/stripe-orientering: `rotation.y = g0`, ikke `-g0`.** Samme feil som dørvendingen: en BoxGeometry med lang side langs en akse i modellen må ha `rotation.y = g0` for at lang-X skal peke i modellretning (cos g0, sin g0). `-g0` speiler → flata/stripa blir en diagonal planke på tvers (Fable: «peker ikke mot åpningen/døra»). Gjelder ALT som skal ligge langs åpning→dør-aksen.
- **Torvtak som tønnehvelv, ikke flat ellipse (dome).** Et skalert hemisfære-dome (SphereGeometry scale.y) leses flatt ovenfra. Bruk en **halvsylinder** (`CylinderGeometry(r,r,L,seg,1,false,0,π)`, `rotation.z=π/2` → akse langs x, dome opp) med akse bakmur→åpning, loddrett natursteinsfront med teglbua i, vingemurer. `castShadow=true` + den buede siden gir lys topp/mørke sider → leses som haug også fra dronevinkel.
- **Mørk stripe/flekk ved murens innerfot = gress-sonen nådde ikke helt inn.** `src/08` FORT-radius `ri−0.2` lot en tynn ring bar bakke stå mot muren. `ri+0.4` legger gresset inn under murfoten; flekken/«hakket i kappen» forsvinner.
- **«Hakk i kappen» var TO ting — sjekk begge.** (a) mørk stripe ved innerfoten (gress-sonen, fikset `ri+0.4` over). (b) selve murkronens topp ble trappete fordi fort-meshen tegnet kappe-trekantene med SAMME `{stein:true}`-materiale som veggflatene — stein-mønsteret projiserte på den horisontale toppen og ga en sagtann-kant. Fiks: skill kappa ut i en EGEN flate (`capPos`) med flatt materiale `mat([168,164,156],dim)` uten stein. Da er toppen jevn hele veien rundt; de loddrette steinflatene beholder teksturen. (Fable v7 pkt 5, PAG-1557.)
- **Skjul kart-UI i bevis:** `page.addStyleTag` med `#topp,#hjem,#sok,#hint,#kort,#raskmerke,.maplibregl-ctrl,.maplibregl-ctrl-group,.maplibregl-control-container{display:none!important}` ETTER at kameraet står (ikke før — noen knapper styrer visning). Faktor-6-klemmen gjelder fortsatt: nærbilde av døra lages ved å croppe et zoom-6-bilde.

## Isegran-fort v8 — Vegars runde 4 (13.11, PAG-1557)
- **Les ALLTID originalbildet, ikke den nedskalerte i arket.** Vegar: plassen i midten er SIRKULÆR, ikke firkantet (v7 hadde 6×5 rektangel). Lag utsnitt av originalen (`rapport/ferdig/isegran-orig-utsnitt/`), forstørr 3× uten skarping, mål mot murens innerdiameter. Rund plass = `CylinderGeometry(r,r,0.09,44)`, ikke Box.
- **Bjelkene RADIELT: `rotation.y = a` (ikke −a).** En bjelke som skal stå vinkelrett på muren (som merker på en urskive) må rotere med +a, ikke −a (samme speilfeil som flate/dør før). Plasser inner ende ved `ri` (rC=ri+Lbj/2), så bjelken stikker UT over ytterkanten og ALDRI inn over åpningen. Rekka går fra åpningens vange (`g0+sgn·(asin(Wd/2ri)+0.06)`) mot `elveside`. Vegar: «som en viser som går fra venstre mot høyre, stopper ved inngangen.»
- **Grå granitt, ikke beige.** Fort-murens farge `[150,146,138]` lsite for varm/beige; stein-shaderen (src/05) toner bare ±20 % og fader på avstand, så basisfargen MÅ være nøytralt grå ([137,138,135]) for at begge flater skal lese som granitt. Gjelder også kappe og alt natursteins-tilbehør i fortet.
- **Lav bred teglbue, ikke «steinhus med kuppel».** Fjern den HØYE loddrette natursteinsfronten (den + dome = kuppelhus). Buen er en flat, bred segmentbue satt direkte inn i gresshaugens front: halvsylinder `CylinderGeometry(1.2,1.2,0.62,…,0,π)`, `rotation.z=π/2` (dome opp, bredde langs Z), `scale.set(0.5,1,1)` flater HØYDEN (ikke bredden — scale.z smalner den feil, scale.x senker den). Gresshaugen stiger mot bakmuren (halvsylinder strukket bakover, scale.z≈1.45).


## Ytelse: måle før man retter (13.11, Vegar: «det lagger på telefonen, og introen lagger også på Mac-en»)
- **`GPU=finish` måler ikke GPU-tid på ANGLE/Metal.** gl.finish() venter ikke, så pass-tidene (3D/blekk/fxaa) i __logg er CPU-tid. Ekte kostnad: tid mellom kartets bilder når kartet tvinges til å tegne hvert rAF (verktoy/fylle_maal.mjs), og varianter som slår én ting av om gangen. `tegn=0` (ingen by) gir 60 bilder/s = målet er ikke selve testoppsettet.
- **Fordeling på minien (2560×1440, før):** MSAA 4x halvflyt ~38 %, instansene (vinduer/trær) ~15 %, skyggeprøvene ~12 %, byens nett ~11 %, blekk/AO/ss nesten ingenting. Oppløsningen (?pix) skalerer lite. Rett det største først og mål på nytt.
- **Hakk i introen = kompilering, ikke tegning.** Se i sporet etter `onFirstUse` og `getProgramiv`. Alt som tegnes for første gang midt i en bevegelse (trær som vokser fram, speilet, skyggekartet, en ny variant av et materiale) gir et bilde på 0,5 s. Oppvarmingen i 15_loop må dekke alt nytt som legges til senere: nytt materiale = sjekk intro_maal før og etter.
- **Fargerommet i målet er en del av programnøkkelen.** renderer.compile() må kalles med det målet passet faktisk tegner til (post.forvarm), ellers kompileres programmet på nytt i første bilde.
- **Bildet skal se likt ut:** hver ytelsesendring får verktoy/bilde_ab.mjs (hjem + nær) og et utsnittsark før den publiseres.

## Voldportgaten 14.11: bygd fra tekst, ikke fra bildet
Runde 1–2 leste tre fotograferte hus (Voldportgaten 75/73/71) feil fordi fasadene ble bygd fra en **tekstbeskrivelse**, ikke fra Street View. Reglene:

- **Et hus vi har på foto leses fra fotoet, ikke fra ord.** `bygg_merknader.py` («antall per etasje» → jevn rytme) er verktøyet for ANTATTE hus (kvartaltegning uten foto). For et hus på Street View: rektifiser (`verktoy/rett/`, LESMEG «Rettede fasader fra Street View») og mål **hvert vindu/dør/port/butikkvindu/bånd i METER fra hjørnet** (ELEMENTER.md), sett `fasade_kilde=streetview`. Aldri gi bare et antall og la verktøyet fordele jevnt.
- **Grønn regel 17 på et fotografert hus er et FARETEGN, ikke en kvittering.** Regel 17 krever lik avstand mellom vinduene. Et ekte bygg har ujevn rytme; legger du de ekte posisjonene inn, blir 17 rød. Blir 17 grønn, er rytmen **pålagt av regelen**, ikke lest av bygget. Kontrollér mot fotoet, ikke mot 17.
- **Antall fra et muntlig anslag er et anslag.** «8 vinduer i 2. etg» sagt i en setning er ikke en telling per vegg. Tell i det rektifiserte bildet, per vegg, per etasje.
- **Kontroll = render vs foto side om side (1280×720), element for element i meter (±0,3 m).** Tekst-mot-tekst («✓ på karakter») slipper en fake jevn rytme gjennom. Fås ikke bildet til minien (Vegars skjermbilder i ~/Downloads, tilgang nektet), er jobben ikke gjort — skaff bildet eller hent Street View selv (`sv_hent.mjs`).
- **«Merknadene vinner over alt» betyr at en feil merknad også vinner.** Tekst-avledede merknader overstyrer alt annet; da må merknaden komme fra en målt kilde, ikke fra en beskrivelse.

## Motoren: lyse flater og valmtak (14.11)
Fire «feil på huset» i FUNN-RUNDE3C var egentlig **render-kode**, ikke data (runde 4, `gate/voldport-1411`):

- **Lyse vegger ble blå og fargede valmtak grå i skyggen.** Samme årsak: skyggetonen i `mat()` (`src/05_bygg.js`) ble kjølt for hardt — `KALD` (b=1,07) pluss at skyggetonen kuttes kjøligere i rødt (0,72) enn i blått/grønt (0,80). På en lys vegg tipper det blått; på en halvbelyst himmelvendt takflate vasker det mot grå. Rettet med en mildere `KALD2` (sterkere demping på tak enn vegg) + lite rødløft på de **lyse** tonene. Bakkens kastskygge (`medSkygge`) er en annen kodevei — den rører man ikke, ellers lekker rettingen ut på gata.
- **Verifiser en global lysretting med FØR/ETTER fra samme kamera, ikke på følelsen.** 6 faste standpunkt, 1280×720, `verktoy/r4_standpunkt.mjs` (instant `__vis`, deterministisk). Mål **retningen** på de endrede pikslene (rødt opp / blått ned) og at **ikke-bygg-flater er svarte i diffen** (gate/himmel/trær uendret). Rendringen er bit-stabil (to like render = 0,00 % diff), så hver endret piksel er ekte — da er «< 1 % utenfor målflatene» en målbar påstand, ikke en gjetning.
- **En grå takflate kan være grå i dataene.** De fleste grå takene i Gamlebyen *er* grå (skifer/sink). Den globale motoren kan bare varme **skyggesiden** av et farget tak; den kan ikke gi et grått datatak farge. Ikke jag en «feil» som er en ekte farge. Jf. [[verifiser-render-ikke-kode]].
- **Opt-in-endringer i motoren skal være dørgende døde til data slår dem på.** Foring (bredere/mørkere smyg) tegnes bare når elementet har egen farge (`v[12]`), tospeils (`spross 3`) bare når sprossefeltet er 3. Flagget bæres i aInfo.w (+1000) så alle andre vinduer rendres byte-likt som før — null regresjonsrisiko utenfor husene som opter inn.

## Lokale kilder i worktree (16.11, Vegar: «nesten alle takene har blitt gråe»)
Ortofoto-flisene (kilder/ortofoto-2024/*.jpg|png), DOM/DTM 2015 (rapport/hoyder/kilder/*.tif) og andre lisensbundne kilder er gitignorert og finnes bare i ~/sot-maskin/repo. Et nytt worktree har dem IKKE. Kjeden i gate/voldport-1411 kjørte tak_farge.py uten flisene: flater.ortofoto hoppet stille over manglende fliser, bildet ble hvitt, og 252 tak ble «lys grå» [176,176,172]. Det gikk ut på /rask 16.11 09:12.
- flater.ortofoto stopper nå med FileNotFoundError når en flis mangler (aldri hvitt bilde igjen).
- Før kjeden kjøres i et worktree: lenk de lokale kildene inn (sh status-skriptet fiks_tak.sh viser hvordan: ln -s fra repo/kilder/ortofoto-2024 og repo/rapport/hoyder/kilder).
- Før /rask eller publisering fra et worktree: sammenlign bygd data mot det som ligger ute (felt endret utenfor målhusene). Bare målhusene skal endre seg.

**Porter: DTM under porthuset er vollkrona, ikke veien (16.11, Vegar: gress i tunnelen, løs stein).** Voldporten: bakken midt under huset 3,1 m over veien, ved NV-hjørnene 1,6–1,9 m. Terrengnettet gikk gjennom buen, og NV-vingemurene (1,3 m) lå begravd så bare en bit stakk opp et stykke ut. Fiks: src/03 senker bakken i portpassasjen til pt.bunn (PORTPASS/iPort), src/10 legger brosteinsgulv gjennom passasjen og hever vingemurens topp til minst 0,3 m over bakken langs hele muren. gj-366/438/439 skjult i rettelser (dubletter av vingemurene / løs plate). Studio (PAG-1627) bommet: rettet portvingens retning i stedet for å se at bakken lå over muren. Lærdom: sjekk hAt mot høyden på det du bygger før du flytter geometri.

## Ytelse måles på telefonen, ikke på minien (19.11, Vegars iPhone)
Samme utsnitt over byen, samme rute (`?d=1`, linja «siste bevegelse … = N/s»): v38 uten MSAA i 3D-passet 13 bilder/s (70 ms mellom bildene), med `?msaa=2` 38/s (25 ms). Målingen 13.11 på minien sa det motsatte (MSAA = 38 % av bildetida). Regel fra v39 (src/01): berøringsskjerm får 2 prøver, maskin med mus 0, `?msaa=N` overstyrer. Mac med Apple-brikke er ikke målt.
- Veien som fant det på 20 min uten kodeendring: /backup/-versjonene og /prove1 med `?d=1` på telefonen. De gamle gikk i 41–50/s, og eneste forskjell i ruta var «msaa 2» mot «msaa 0».
- `?maal=1` viser bare SISTE bevegelse: et lite sveip ved skjermbildet skriver over målingen. Be om skjermbilde uten å røre kartet.
- Innzoomet (x2,9) gikk v39 i 14/s også med MSAA 2. Ikke undersøkt.

## Slipp på telefon: fingerens klokke, halen og minstefarten (19.11, Vegar: «flytter kartet seg litt … ikke konsekvent»)
Slipploggen (`?d=1`) viste 7–8 px kryp etter at fingeren stod: vår egen treghet med ca. 30 px/s. Fire årsaker i src/15_bevegelse.js, alle rettet i v40:
1. Prøvene ble stemplet med `performance.now()` da de ble behandlet. På en opptatt telefon kommer berøringene i bunke, og to punkter flytting ble høy fart. Nå: hendelsens eget `timeStamp`.
2. Tommelen ruller idet den løfter. Nå teller ikke de siste `BEV.treghet.hale` ms (25) før løft.
3. All fart over null ga glid. Nå: `BEV.treghet.min` (pan 60 px/s; Android bruker 50 dp/s som minste kast).
4. Fart nøyaktig null ble overlatt til MapLibres treghet. Nå: dødt stopp på berøring. Mus er som før.
Farten leses som posisjon ved (løft − hale) mot posisjon ett vindu før, med posisjonen holdt mellom prøvene, så en finger som bremser til stopp får fart null. Glidehalen stopper når under 0,3 px gjenstår (før: 1,3 s med hendelser uten flytt). Slipploggen beholder de tre første radene.
Test: `node verktoy/slipp_test.mjs ut/enkel/index.html` (bremser til stopp, tommelrull, sakte dra i bunke, kast i bunke) sammen med tomler_test.mjs. Testene på minien var grønne mens telefonen glapp, fordi berøringene der kom jevnt: bunke-sakene er laget for det. Tallene er første forslag og skal dømmes av Vegar på telefonen.

## Fryst bybilde og livlag (19.11, SOT LIV 1, PAG-1703)
Når kartet står, tegnes ikke byen på nytt for at vannet skal leve. 3D-passets ferdige bilde (farge + dybde) fryses, og bare livlaget
tegnes oppå. I bevegelse tegnes alt som før.
- **Hvem som ber om bildet, avgjør hva slags bilde det blir.** `map.triggerRepaint` er pakket inn i 15_loop: alle kall (våre moduler og
  MapLibre selv) betyr «fullt bilde». Bare pulsen (vannet, ferga i fart) ber om et livbilde, gjennom den uinnpakkede funksjonen. En ny
  modul som endrer byen og ber om et bilde, får derfor alltid et fullt bilde. Ikke kall `_tegnKart` fra andre steder.
- **Frysebildet** (01 `post.frys`): ett 3D-pass med livlagets egne nett skjult (fergene), kopiert med `blitFramebuffer` til `rtFrys` og
  `rtLiv`. MSAA-målet kan ikke tegnes videre på: three r160 forkaster det etter oppløsningen (`invalidateFramebuffer`). Derfor kopi.
- **Livbildet** (01 `post.renderLiv`): nettene på lag 2 (LIV) tegnes i `rtLiv` uten tømming, bakgrunn eller skyggekart, med dybdetest
  mot den frosne dybden. Vannet er ugjennomsiktig og ligger på samme dybde hver gang, så det skrives helt over. Der ferga var i forrige
  bilde, hentes det frosne bildet tilbake først (rektangel-kopi). Lysene må også på lag LIV, ellers tegnes ferga uten sol og med et nytt program.
- **Streken bare der livet er:** fullskjermstreken var 40 av 63 ms i et livbilde (2560×1440). Livmasken lages én gang per frys: vannets
  nett med overstyrt stoff som bare skriver der dybden er lik den frosne (vannet synes), utvidet 8 px (strekens rekkevidde). Streken
  forkaster alt utenfor masken og fergenes rektangler; resten står i `rtF` fra frysebildet. FXAA kjøres over alt (MapLibre tømmer lerretet).
- **Felle:** et gjennomsiktig nett oppå vannet (blandet inn i det frosne bildet) ville forsvunnet der vannet tegnes på nytt. Ingen finnes
  i dag (F3: 0,002 % avvik). Legges noe gjennomsiktig over vannet, må det inn i livlaget.
- **Felle:** `gl.finish` venter ikke på ANGLE/Metal. Kostnaden måles med `window.__maal='les'` (én piksel leses etter hvert pass) og
  nettleseren uten vsync-tak (`--disable-gpu-vsync --disable-frame-rate-limit`).
- **Trinnet (F4)** måles i oppvarmingen: fem livbilder, én piksel lest etter hvert, beste av tre × pulsens takt i ro = GPU-andel.
  Berøring: trinn 2 til 20 %, 1 til 45 %. Mus (på strøm): 2 til 50 %, 1 til 80 %. **Felle:** målingen påvirkes av alt annet som
  bruker skjermkortet samtidig (en måling i bakgrunnen ga trinn 0 på minien). Tester som skal se en effekt, setter `?liv=2`.
- **Effektene** (src/liv.js, hver med egen bryter): vind (`?vind=0`, `?vind=fart,fra`), skyskygger (`?skyer=0/1`, delvis skyet, trinn 1,
  i sluttpasset/FXAA, 0 tegnekall), røyk (`?roeyk=0/1`, under 5 °C, trinn 2), kjølvann (`?kjolvann=0`, i vannets stoff, trinn 1),
  fugler (`?fugler=0`, trinn 2). Røyk og fugler er ett punktlag tegnet rett på lerretet etter FXAA, med dybdesjekk mot byens dybde
  i skyggeleggeren: 1 tegnekall, likt i fart og i ro, ingen maske å holde i orden.
- **Felle (skyskyggene):** en `//`-kommentar midt i en GLSL-linje i en mal-streng kommenterte bort resten av linja, så skyggeleggeren
  ikke kompilerte. Last-testen var grønn fordi skyene er av der. Kjør bildeprøven med effekten PÅ; `liv_bilde.py` melder `blank`.
- **Felle (inntoning):** effekter som toner inn skal gå på klokka (`performance.now`), ikke på `dt` fra 15_loop (klippet til 0,1 s):
  ellers toner en treg maskin saktere, og F3-sammenligningen mellom to faner sprekker.
- Måling: `PW_GPU=1 node verktoy/liv_maal.mjs ut/enkel/index.html <mappe>` (F2 + skjermbilder for F3), `python3 verktoy/liv_bilde.py <mappe>` (F3).
  `?frys=0` slår frysen av (A/B). `window.__frys()` viser tellerne.

## Kartet måler seg selv og velger oppløsning i bevegelse (20.11, SOT YTELSE 1, PAG-1723)
I ro tegnes alt i full oppløsning, tall for tall som før. I bevegelse tegnes 3D-passet, minimum-dybden, streken og speilet i et
**utsnitt** (andel f av bredde og høyde, nede til venstre) av de samme målene, og sluttpasset (FXAA) skalerer opp. f velges av
ytelsesmåleren i `src/kvalitet.js`. Rapport med tall: `rapport/ytelse/RAPPORT.md`.
- **Metoden:** mål pass for pass før du velger løsning. `PW_GPU=1 BREDDE=2048 HOYDE=927 DPR=2 node verktoy/ytelse_maal.mjs <ut.json> a.html [b.html]`
  (prøvene `dra` = Fables panBy hvert rAF, `zoom` = easeTo +1,2, `pass` = tid per pass med `__maal='les'`; `VAR=[{navn,q}]`, `VARIG=s`,
  `MOBIL=1 CPU=4` = telefonprofil). Bildene: `verktoy/ytelse_bilder.mjs` (ro + serie rundt byttet, `?t=5` låser vannet) og `ytelse_bilder.py`
  (Y2: andel > 8/255; Y3: lyshet, forskjell etter Gauss-uskarphet og beste forskyvning mellom bildene).
- **Felle: `?skala`/`?pix` skalerte bare 3D-passet.** Blekk (`rtF`) og speilet sto i full lerretsoppløsning. Alt som leser 3D-målene, må
  følge med, ellers flytter du bare kostnaden.
- **Felle: ny størrelse på målene koster ~200 ms per bytte** på 4096×1854 (minnetildeling, `verktoy/ytelse_realloc.mjs`). Bytt aldri
  størrelse per gest. Bruk `viewport` på målet og skaler oppslagene (`TX(t,p)` i 01, `uvS`/`uvMax`, `reflS` i vannet, overlayets `res`).
- **Felle: `min()` i alle oppslag kostet 25 % i blekkpasset** (78 → 100 ms) også i ro. Utsnittregningen ligger bak `#define UTSNITT` og
  kompileres bare inn i bevegelse. Begge variantene kompileres i `post.forvarm()`. Et nytt pass som leser 3D-målene, må bruke `TX`.
- **Felle: heltalls-strek.** s1/s2 er hele tegnede piksler (gulv 1/2), så lavere oppløsning ga bredere og mørkere strek (−2,5/255, blink
  ved bytte). `gK1/gK2` = √(bredde i ro / bredde nå). Sjekk alltid middel-lysheten over byttet, ikke bare skarpheten.
- **Felle: tommelen gir nytt kamera hvert 2.–3. bilde.** Uten `BEV_HOLD` (120 ms) blinket det mellom skarpt og mykt, og programmet byttet
  hvert bilde. Utsnittet står til kameraet har stått i 120 ms, og så ber `puls()` om det skarpe bildet.
- **Felle: `panBy({duration:0})` setter ikke `map.isMoving()`.** Måleren regner «i bevegelse» som `isMoving()` eller at kameraet flyttet seg
  siden forrige rAF. Ellers får Fables test ingen målinger.
- **Felle: et synkront oppvarmingsbilde skiller ikke CPU fra GPU.** En strupet telefon (CPU-bundet) så ut som en treg GPU og startet på
  trinn 3–4. `ytelseStart(cpu, alt)` starter lavt bare når CPU-tida alene holder 22 ms. Etterpå retter gevinstsjekken begge veier.
- **Felle (måling):** minien svinger ±15 % mellom kjøringer (3D-passet mest). Kjør før/etter vekselvis i samme økt, minst 3 runder, og
  zoom over 8 s (`VARIG=8`), ikke 3 s. Mange store PNG-er (`toDataURL` på 7,6 Mpx) i én Playwright-økt krasjer innimellom node. Kjør da
  variantene hver for seg.
- **Brytere:** `?maaler=0` (av, f=1 som v41), `?trinn=0..4` (tvunget), `?skala=` (slår også måleren av), `?msaa=`. `?d=1`-linja `ytelse:`
  viser trinn, f, gulv, utsnitt, median, vinduer, oppvarming, liv kuttet og hvorfor. `window.__ytelse()`, `window.__utsnitt()`.

## Husark: ett ark per hus, lest fra ett bilde (20.–21.11, PAG-1724, Vegar: «kan vi lage en regel slik at vi får rettet mange hus»)
Metoden: (1) `verktoy/husark_bilde.py <id>` velger per fasade mot gate/plass det nyeste, mest vinkelrette panoramaet som får med hele
høyden, ut fra fotavtrykket; `sv_hent.mjs` henter lese- og kontrollbildet (rapport/hus/sv/, gitignorert). (2) Les bildet åpent, fasade for
fasade, og skriv `kilder/husark/<id>.json` (format i rapport/hus/RAPPORT.md): mål i meter, u fra venstre hjørne sett utenfra, z over
husfoten; usikre felt merkes, det modellen ikke kan tegne står i `ikke_uttrykt` med grunn. (3) Vegar eller Fable godkjenner
(`godkjent.ja`); da legger `datalag.legg_paa_husark` arket oppå rettelsene (ingen linjer i data/rettelser.json røres). (4)
`verktoy/husark_kontroll.py <id>` lager ark foto | modell (rapport/hus/ark/, gitignorert, legges ved saken). (5) Regel 52 er rød når et
godkjent ark har et element modellen ikke tegnet.
Fellene: Street View-lenkas pitch over 88,5 kan ikke tegnes av gatekameraet (kontrollbildet er derfor vannrett). Vidvinkel nær veggen
(fov ~100) holder for fagdelingen nede, ikke for høyder over 5 m — les høyder i et fjernere bilde og skaler til hjørnene (Googles posisjon
ligger 1–3 m feil). Normalen: den som står ute og ser inn, har høyre hånd mot (−ny, nx); bytter du venstre/hoyre, vender alt inn.
Hver ny farge er et nytt materiale = ett tegnekall til (vegg og tak to hver): velg byens eksisterende farge når den ligger nær fotoet.
Fotavtrykkets små knekker (2°) teller som hjørner i regel 04 — sjekk vinkelen før du flytter et vindu som står der bildet viser.
Formene (koder i vind[11] er 6 krysspost, 7 tredelt, 8 buet åpning i tegl, 9 tofløyet dør med overlys / plankeport; typ 3 med b≠h er
ovalt) og feltene `frontispiser`, `baand`, `trapper` står i rapport/hus/RAPPORT.md. Halvvalm med mål og form per ende: `tak_enkel`
`k['halv']`, `k['ende_former']`.

## Husregisteret: én sannhet per hus, ingen gjetting (22.11, PAG-1738, Vegar 21.11)
Metoden står i metode.md. Kort: `husregister.py` leser kilden til hvert felt og hvert vindu av rettelseslaget (klasse
husark/maalt/tegning/foto/dom = kildet; utfylling/ukjent = ikke). `datalag.legg_paa_register` tegner ikke utfyllingen på
de 349 husene i Gamlebyen, og godkjente husark røres ikke. Med `HUSREGISTER_STRENG=0` tegnes kartet som før (til måling).
`vinduer_regler.lag_vind` gir ingen vinduer (`VINDUSREGLER=1` til måling), og vinduer_regler.py og blanke_vegger.py står ikke i
kjeden. Kjeden flytter håndlinjer (hvem ikke Claude) slik at de vinner eller taper som før kjøringen.

    python3 verktoy/husregister_kjor.py status     registeret og rapport/husregister/status.md
    python3 verktoy/husregister_vakt.py            nye panoramaer og nye filer i kilder/arkiv -> hendelser på husene de ser


**23.11 (Vegar 20:06):** YTELSE 1 (3fadbdf, oppløsning i bevegelse) er tatt ut igjen. Vegar avviste den 20.11 13:33 («Vi dropper det med oppløsningen»); tilbakerullingen ble ikke gjort i husgrenen og kom med på /prove 23.11 som pikselgrafikk i bevegelse.

## Utfylling-v39 (midlertidig): gamle vinduer på hus uten godkjent husark (24.11, PAG-1831, Vegar 24.11 06:27, valg A)
Husregisteret tok utfyllingen ut av kartet, så 276 hus uten godkjent husark sto med blanke vegger (2 766 vinduer mot 5 025 i v39).
Til husene er lest, tegnes vinduene, dørene og portene v39 (d6cd102) hadde, som et eget lag oppå arkets tegning:

    python3 verktoy/utfylling_v39.py --v39 <by.json bygd fra d6cd102>   øyeblikksbilde: kilder/husregister/v39-vinduer.json
    python3 verktoy/utfylling_v39.py                                     laget: kilder/husregister/utfylling-v39.json (+ rapport/vinduer-2411/utfylling.md)

- **Kilden** er v39-kartet (blanke_vegger.py, vindusrytmen fra kvartaltegningene, SV-auto, rettelsene slik de sto). Hvert
  element festes til veggen i dagens omriss det står på (under 0,6 m, samme normal, samme id først). Det tegningen alt har, det
  som står over takfoten og det som overlapper over 5 % med noe som står, legges ikke på. Blanke frie vegger som er igjen
  (delte omriss: pb-70–74) får vinduer av blanke_vegger.beregn i husets rytme.
- **Merket:** hvert element står i registeret med klasse `utfylling` og kilde «utfylling-v39 (midlertidig): v39 <id>» (eller
  «blanke_vegger.py … dagens vegg»), og feltet `vinduer` på huset er `utfylling`. Det er gjettet, ikke lest.
- **Regelen:** laget legges bare på hus som tegnes fra arkets tegning (`datalag.bygg_fra_arkene` → `legg_paa_utfylling`). Når
  et husark godkjennes (`godkjent.ja = true`) eller huset kommer i Vegars dom, tegnes huset den andre veien, og utfyllingen
  forsvinner for det huset uten kodeendring. Linjene for huset kan stå igjen i utfylling-v39.json; de tegnes ikke.
- **Godkjente hus, vegg for vegg (Fable-mottak 24.11 07:20):** et godkjent ark sier at fasadene som ble lest er riktige, ikke
  at vegger ingen har lest er blanke. En fri vegg (≥ 3 m) som arket ikke har noen fasade langs (`verktoy/vegglesning.py`: samme
  normal, under 1 m fra veggplanet, minst 5 % av lengden), får utfylling-v39 på den veggen: v39-elementene som sto der, ellers
  blanke_vegger i husets rytme, og på lave bygg (garasjer, takfot under ca. 2,5 m) et lavt vindu 0,6 m under takfoten. Nøkkelen
  er `godkjent_ulest` i utfylling-v39.json, merket «utfylling-v39 (midlertidig, vegg uten lesning)» per element i registeret.
  `datalag.legg_paa_utfylling_ulest` legger det på etter arket, og sjekker hvert element mot arket ved hver bygging: det tegnes
  bare når det står over 0,6 m fra alle fasadene arket leser (samme mål som `behold_ulest`). Leser arket veggen senere,
  forsvinner utfyllingen der uten kodeendring. Vegger arket leser røres ikke. En kilde i arket som sier at en vegg uten fasade
  er blank, føres i `vegglesning.BLANK_ETTER_KILDE` (tom per 24.11).
- **Garasjer unntatt (Vegar 24.11 10:49: «Legg på /prove, unnta garasjer»):** `vegglesning.UNNTATT_GARASJER` (9 godkjente
  garasjer med takfot 1,9–2,6 m) får ingen utfylling. Alle frie vegger uten lesning på dem er blanke etter kilde
  («Vegar 24.11 10:49: unnta garasjer»), og regel 44 godtar dem. Vegger arket leser er som før. Uthus er ikke med, heller ikke
  de med `tegning.bygg.type` garage. Garasjer uten godkjent husark har v39-vinduene som før. Ny garasje i unntaket: legg id-en i settet og kjør
  `verktoy/utfylling_v39.py`.
- **Regel 52** godtar utfylling-v39 på hus som ikke er godkjent, og på godkjente hus bare når hvert element står på en fri vegg
  uten lesning; ellers rødt. **Regel 44** er like streng som i v39 for alle hus: blank fri vegg uten kilde er rød, også på
  godkjente hus. Blank etter kilde = veggen er lest i arket (eller står i BLANK_ETTER_KILDE).
- `HUSREGISTER_UTFYLLING=0` gir kartet uten laget (måling før/etter). Kjør verktøyet på nytt etter en omrissdeling, så nye
  biter får vinduer og elementer på flyttede vegger følger veggen.
- Laget skal bort når husene er lest. Det er ikke en kilde, og ingen verktøy skal lese det som en.

**LIGNER (16.12, regel A6):** `verktoy/ligner.py [--tørt]` sorterer ikke-godkjente husark i TEGNES/HOLDES (kilder/husark-ligner.json); `datalag.legg_paa_ligner` legger bare de leste fasadene (vinduer, dører, porter, trapper, veggfarge) på kartets vegger, skalert til kartets vegglengde, og geometrien står; `LIGNER=0` gir kartet uten, `--hold id:grunn` holder et hus. Kontrollen retter elementet, ikke huset (fredag-1, `datalag._ligner_rett`): for nær hjørne eller oppå hverandre flyttes, over kartets vegg senkes (< 0,3 m) eller tas ut; loggen står nederst i rapport/ligner/liste.md.

## Omriss og terreng fra DOM/DTM (PAG-1970 GEOMETRI 1, Vegars dom 26.11 00:55: «skript som måler, ikke agent som gjetter»)
    python3 verktoy/omriss_dom.py --kalibrer                  kalibrering mot de godkjente husarkene (kilder/husregister/omriss_dom.json)
    python3 verktoy/omriss_dom.py <id …> [--skriv] [--bilde <mappe>]
Metode: DOM 2015 − DTM 2015 (Kartverket NHM 1 m) > 1,8 m over omrisset + 3 m; takflater ved planfit (regionvekst, avvik < 0,35 m),
slått sammen til takkropper der flatene møtes uten sprang (< 0,7 m langs grensa). Kropp med møne ≥ 1,0 m fra hovedkroppens, mot
ytterveggen (≥ 2 m) og jevn (rms ≤ 0,7, ikke under trekrone) → `deler[]` type hus (takfot p25 av kantrutene + 0,4 eller planet for
pult, møne p90, form fra planfit). Kant per vegg = der DOM − DTM faller under halve takfoten, minus kalibreringen
d = 0,21 + 0,19·sin(retn) + 0,35·cos(retn) (288 vegger på 103 godkjente ark: takutstikk + DOM forskjøvet 0,4 m mot NNØ).
Hele huset flyttes (`omriss_dom_flytt {dx, dy}`, datalag flytter omriss, fasader, modellens elementer) når veggene sier det
samme (rest < 0,45 m, ≥ 0,7 m) og ortofoto 2024 ikke motsier (kantstyrken langs veggene faller ikke under 95 %). Vegg ≥ 0,7 m
innenfor DOM-kanten uten lest fasade → stripe `deler[]` type bort. Terreng per vegg: DTM 1 m 0,5–2 m ut og fall ut fra veggen
(terrasse); kartets bakke er allerede DTM (2 m). Alt skrives som data i `geometri_dom` i arket, med kilde per felt
(dom2015 / dtm2015 / ortofoto2024). Det som ikke kan avgjøres (for lite, under terskelen, samme høyde som naboen, nabotak,
terrassemur), står i `geometri_dom.kan_ikke` med grunn. Godkjenning endres ikke av verktøyet.
Hus som ikke er godkjent, tegnes fra arkets `tegning` (regel 52), så geometrien skrives inn der (CEO 27.11, vei A):
    python3 verktoy/husregister_ark.py --tegning <id …>        (verktoy/geometri_dom_tegning.py, idempotent: kjeden + arkets geometri_dom)
`tegning.bygg` = hovedkroppen (flyttet etter `omriss_dom_flytt`, omrisset minus `deler[]`, taket lagt om til de nye veggene med samme
møne), `tegning.deler` = delene av type hus som bygg «<id>~<n>» (datalag.bygg_fra_arkene legger dem inn, regel 52 sjekker dem).
Vinduer over delens DOM-takfot tas av veggen og logges (`tegning.geometri_dom.vinduer_ut`, «dom2015 takfot X m < vinduets topp Y m»);
utfylling-v39 tegnes bare på hovedkroppens vegger (`utfylling_ikke_tegnet` med grunn). Nye vegger på hovedkroppen
(`bygg.vegger_ikke_sett`) og delenes vegger (`deler[].felt_kilder.vegger`) er «ikke sett» etter TEGN USETT. `fasade_tegning`/`fasade_rett`
følger veggen geometrisk (også over til en del), loggen står i `geometri_dom.kantnummer`.

## Fasit og kilderang (03.12)
    ~/sot-maskin/py/bin/python verktoy/fasit.py lag|sjekk    fingeravtrykk per bygg og felt (kilder/fasit/bygg.json), ca. 9 s, tegner ikke
    ~/sot-maskin/py/bin/python verktoy/hvem.py <id> …        per vegg: kilde som tegner nå, vinduer/dører, fil og felt som må endres
- Kjør `fasit.py sjekk` før og etter enhver endring i datalag/bygg_maalt/rettelser: rc 0 = kartdataene er urørt. Er endringen
  villet, kjør `lag` og lagre fila i samme commit.
- fasit.py bruker samme miljø som ../gemini-test/bygg-ark.sh (MAALT=maalt-inn, MAALT_TVING fra tving-ider.txt) når MAALT ikke
  er satt, og sender vegg-loggen til en tempfil, så gemini-test ikke røres. Annet miljø gir annen fasit.
- Veggnummer i fasit/hvem er kanten p[i] -> p[i+1]. Gemini-målingenes «vegg» er nummeret i vegger.vegger() (kanter under 0,3 m
  er tatt ut), så de kan avvike; hvem.py kobler dem på midtpunktet.
- Rekkefølgen og motsigelsene står i KILDERANG.md. De viktigste: MAALT_TVING slår godkjente husark (9 hus i Torvgaten),
  velg.py og bygg_maalt avgjør det samme med to regelsett, og vegg-materiale.json skrives etter Vegars dom.
- Tallene 03.12: 538 bygg (531 synlige), 4485 vinduer, 308 dører, 89 porter, 95 trapper.

## Vegars rettinger med rett.py (03.12)
    ~/sot-maskin/py/bin/python verktoy/rett.py "Artillerismien vegg=rød tegl tak=rød tegl" "Toldbodgaten 39B takform=saltak trapp=bort"
    ~/sot-maskin/py/bin/python verktoy/rett.py vis | palett | angre <hus> [felt]
- Hus med id, navn eller adresse. Felt: vegg, tak (palettord eller r,g,b), takform (saltak/valm/halvvalm/knekk/flatt/pult), trapp=bort.
- Skrives til kilder/vegar.json. `datalag.legg_paa_vegar` kjøres sist i `alle()` og sist i `bygg_maalt._anvend_maalinger`,
  så Vegars ord står over godkjent husark, dom, målt og regel. Nyeste linje per hus og felt vinner.
- Fargene kommer fra kilder/palett.json per materiale (tegl/panel/puss setter også teksturen), ikke fra foto-piksler:
  solbelyste Street View-piksler ga bleke teglhus (Artillerismien, Marketenteriet). Endres et tall i paletten, følger alle hus med ordet.
- takform bygges på nytt fra omrisset med tak_enkel, mønehøyden beholdes.
- Etter rett.py kjøres fasit.py sjekk; den skal bare vise husene du rettet. Godtatt: `fasit.py lag` og commit begge filene.

## /rask-bygget og huskortet med lang tekst (07.12, PAG-2105)
Byggeveien til /rask (STEG 0 07.12: byte-likt med det som lå ute, bortsett fra `<meta name="kilde">`):
    MAALT=../gemini-test/maalt-inn MAALT_TVING="$(cat ../gemini-test/tving-ider.txt)" ~/sot-maskin/py/bin/python verktoy/bygg_maalt.py
    cp ut/enkel/index.html ut/lest/index.html
    sh ../gemini-test/publiser-rask.sh "rask: <hva som er nytt>"      (commit-teksten er argument fra 07.12; uten argument stopper skriptet)
- `verktoy/bygg_lest.py` er IKKE /rask-veien (gir 501 bygg mot 538). `python3 bygg.py enkel` uten MAALT gir andre trapper/vinduer på 70 bygg.
- Kildekart-kommentarene i bygget har tmp-mappas navn; sett TMPDIR=/tmp/ og se bort fra de linjene når du sammenligner.
Huskortet tåler lang tekst (src/16_interaksjon.js «lang tekst», src/stil.css, src/kropp.html):
- Kortet er aldri høyere enn skjermen (border-box, max-height = skjermen − 68 px topp − 16 px bunn − safe-area). Tittel, × og knapperaden
  (`.fot`: «Les mer» + «Del») står; bare `.rull` klippes eller ruller (overscroll-behavior: contain).
- Smal (< 720 px): «kort» = høyst 45 % av skjermhøyden, klippet ved bunnen av en hel linje (linjeBunn måler tekstlinjene med Range),
  uttoning til 12 % (`.klipp`). «full» (`#kort.full`) = teksten ruller inne i kortet. «Les mer»/«Vis mindre» (aria-expanded) eller grepet/
  tittelen opp/ned bytter. Byttet er FLIP på transform med BEV.kort.inn/kurve.inn opp og BEV.kort.ut/kurve.flytt ned; kameraet står.
  «Les mer» vises bare når teksten er målt for lang, eller et felt har en egen `lang`.
- Bred: sidepanelet; `.rull` ruller under tittelen, uttoning når det er mer under.
- Tekstfelt fra data kan være streng eller `{kort, lang}` (`tekstFelt(el, v)`, eksportert fra 16): «kort» viser kort, «full» og bred viser lang.
  Brukt for .hist (bygg-innhold historie), .b (byggets tekst, stedets merknad).
- Kontroll: `PW_GPU=1 PW_MODUL=$HOME/sot-maskin/repo/node_modules/playwright/index.js node verktoy/kort-lang.mjs ut/lest/index.html rapport/<mappe> [hus-id] [m393 s451 l852 d1440]`
  (ekte tekst, prøvetekst 2500 tegn og 12 steder, bare i nettleseren; maal.json har høydene) og `node verktoy/kort-dra-test.mjs ut/lest/index.html`
  (grep opp/ned, rulling i «full», Les mer/Vis mindre; exit 1 hvis kameraet flytter seg eller noe feiler).

## Spøkelser i «Finn» (07.12, PAG-2105 del B)
    ~/sot-maskin/py/bin/python verktoy/steder.py spokelser     legger kilder/spokelser.json inn i data/steder.json (bare kategorien spokelse; alt annet står byte for byte)
- `steder.py bygg` ga 07.12 fire andre bygg_id-er enn data/steder.json (geometrien har flyttet seg siden 05.11). Bygg ikke hele fila
  på nytt for å legge til én kategori; bruk en egen underkommando som spokelser.
- Kategorien `spokelse` («Spøkelser», #34405a, laken med takket kant) står etter Severdigheter. Valgt kategori-knapp får en lys ring rundt
  merket, så mørke merker skilles fra den mørke knappen.
- Hvert hus i kilder/spokelser.json: bygg_id, navn, adresse, kort (≤ 280), lang (≤ 1200), adresse_grunn og kilder[] (tittel, medium, utgiver,
  aar, url, hentet). Kortet viser fortellingen som .hist med «Les mer», kildene som lenker og «Fortelling, ikke fakta: …» nederst.
  Usikre adresser står i «usikre» og kommer ikke på kartet. Spor (betalingsmur, robots, 404) står i «spor».
- Regel 47 er rød fra før 07.12: osm-n831600437 peker på pb-66, som ikke finnes. Det kommer ikke fra spøkelsene.
- Kontroll: `node verktoy/ikon-bilder.mjs ut/lest/index.html <mappe> spokelse ["A=<svg-innhold>" …]` (ikonraden, nålene, valgt sted, nærbilde).

## VF&H-basen i «Finn» (07.12, PAG-2105 del C)
    ~/sot-maskin/py/bin/python verktoy/vfh.py      legger VF&H inn i data/steder.json (idempotent; forrige runde tas ut først)
- Kilde: kilder/vfh/produkter-gamlebyen.json (159 produkter fra VF&H-snapshot 25.11, med Kartverkets punktsøk per produkt),
  kilder/vfh/aapningstider.json (fra stedets egen nettside, URL + dato; 10 av 48). VF&H-basens egne åpningstider er fra 2016–17 eller en
  utløpt sesong og brukes ikke. Bilder fra basen brukes ikke (fotografens rett er ikke avklart). Maya (VF&H) ga fri bruk 25.11.
- Kobling: oppgitt adresse → data/adresser.json; ellers nærmeste registeradresse fra punktsøket (40 m). Uten registeradresse = utenfor.
- Utvalget står i VALG i verktøyet (48 av 159: mat, butikker, gallerier, museer, overnatting, turistinformasjon). Ikke med: aktiviteter uten
  fast sted, utleielokaler, catering/julebord, transport, tjenester, alt utenfor Gamlebyen.
- Sammenslåing: samme sted i steder.json (OSM/Vegars liste) får bare felt som mangler; `sted.vfh.felt` sier hvilke, `vfh.felt_kilder`
  kilden per felt, `vfh.erstattet` det som ble byttet (åpningstider fra egen nettside vinner over OSM). Nøkkel: `vfh.simpleview_tlp`;
  `vfh.oppdatert` = simpleview_updated_at, så en senere runde henter bare det som er endret.
- `merknad` (kort tekst) er nøkterne fakta fra VF&H-teksten, skrevet om og kjørt gjennom ki-sensur (VF&H-tekstene er reklamespråk).

## Byggeår, navn og historie per bygg (07.12, PAG-2105 del D)
- kilder/bygg-innhold.json: historie.verdi kan være `{kort ≤ 280, lang ≤ 1200}` (nye) eller streng (eldre). Regel 49 godtar begge.
- 17 hus fylt fra lokalhistoriewiki (kategorien «Gamlebyen i Fredrikstad», 53 artikler med «Infoboks bygning»; 29 var brukt fra før).
  Et hus får tekst bare når to kilder peker på samme bygg: wikiens infoboksadresse, wikiens koordinat (Kartverket punktsøk 30 m) og
  modellens navn. Modellens navn er feil på noen hus (bnr-193918239 heter «Bullgården» i modellen, men er Prestegården i Voldportgaten 69;
  Bullgården er Toldbodgaten 37 = bnr-193868320). Innholdets navn vinner i kortet.
- API: `https://lokalhistoriewiki.no/api.php?action=parse&page=<tittel>&prop=wikitext&format=json`; kategori:
  `action=query&list=categorymembers&cmtitle=Kategori:Gamlebyen_i_Fredrikstad&cmlimit=500&cmnamespace=0`; koordinat: `prop=coordinates`.

## Byggeår fra SEFRAK, delte tekster, navnelista og kilde-hash (07.12, PAG-2116)
    python3 verktoy/sefrak_aar.py [--tørr]     SEFRAK-tidsangivelse som byggeår («1775–1799») på hus uten byggeår (idempotent)
    python3 verktoy/del_historie.py [--tørr]   eldre historie-strenger -> {kort (hele setninger ≤ 280), lang (ordrett)}
- sefrak_aar: kilde kilder/arkiv/sefrak-gamlebyen-22112026.json. Hus med byggeår fra en annen kilde beholder det; verktøyet rører bare
  tomme felt og sine egne (note «SEFRAK tidsangivelse …»). Flere poster på ett bygningsnummer: enige = perioden, ellers hovedbygningen
  (objektnavn «HOVEDBYGNING») eller den eneste som ikke er side-/uthus, ellers tomt. 07.12: 44 -> 237 av 441 hus i data/bygg.json.
- Et eksakt år fra wiki/verneplan (Forsvarsbygg 2006) erstatter SEFRAK-perioden når de stemmer overens.
- Navnelista modell / kartbrosjyren 2015 / lokalhistoriewiki: rapport/innhold2/navn.md. Rang for tittel: Vegar og brosjyren over wiki.
  Innholdsnavnet i kilder/bygg-innhold.json vinner i kortet (src/16 fyllKort), så et wikinavn der slår brosjyren. Ikke legg inn flere.
- `<meta name="kilde">` er siste commit som rører datalag.KILDE_STIER (src, data, regler, bygg.py, datalag.py, assets, kilder, verktoy,
  VERSJON); samme liste i publiser.sh og regler/09, kjor.py. Bygg fra urettede filer får «-urettet» (regel 09 blir da rød).
  `<meta name="bygg-sum">` = sha256 av siden (12 tegn): skiller to ulike bygg også når MAALT (../gemini-test, utenfor repoet) er endret.
- Hygge og Lykke pekte på pb-66, som ble slått sammen inn i bnr-193867928 (Voldportgaten 75). Regel 47 er fortsatt rød for en dobbel
  fra VF&H-runden: «Du og jeg pappa» (osm-n10100990020 på bnr-193867944, vfh-2198003 på bnr-193868622).

## Tre deler i husbyggeren (16.12, deler-16122026, bevist på Marketenteriet)
HUSOPPSKRIFT.md (roten) er oppskriften: hus = deler som puslespill, kildene gir målene, det skal ligne fra gata. Tre deler manglet;
de ligger nå i husarkveien (`datalag.legg_paa_husark` → src/07) og kan brukes av alle hus, men er bare slått på for bnr-193868037.
1. **HALVVALM** (`hus.takform.ender[].inn` / `.fall`): `inn` = m fra gavlveggen til der mønet starter, `fall` = m fra mønet ned til
   toppen av gavlveggen. Står bare én av dem, er standarden 1,6 / 1,1 (`datalag.HALVVALM_INN/FALL`). Gavlveggen kuttes vannrett i
   mønet − fall (gavl2 fra tak_enkel). Bygget på det som fantes (`dybde`, `gavl_til`, PAG-1987): `inn` er dybden, `fall` er
   halvvalmens løft per ende. `ender[].dybde` og `takform.gavl_til` virker som før.
2. **FLØY GJENNOM TAKET** (fasade-element `form: ark` med `gjennom: true`, `u` = senter langs veggen, `b` = bredde, `takfot` og
   `spiss` i m over bakken): murt gavl i fasadelivet. Bygd videre på `frontispiser` i src/07 (ingen parallell del): fronten er ÉN flate
   i veggens stoff (tegl) fra under bakken til spissen, uten list og uten kant ved hovedtakfoten. `datalag._klipp_takfot_ved_floy`
   tar bort hovedtakets takfot (0,12 m inn) foran fløyen, så takkanten ikke stikker ut over fløyveggen. Dybden (`_floy_dyp`) er der
   fløymønet møter hovedtakets flate; står spissen over hovedmønet, går fløyen til mønelinja og lukkes bak med en gavltrekant.
   Uten `gjennom` er arken som før (vegg_h/reis/dyp, lys gavltrekant med list).
3. **TRAPP UNDER DØR** (`hus.trapp_under_dor: true`): hver dør med underkant over 0,12 m og uten egen `trapp` i arket får trapp, på
   alle fasader (også bak). Trinn fra `dor.trinn` eller z/0,17, 0,3 m per trinn, 0,3 m bredere enn døra, i sokkelens stein (A4: bare
   under dør; HUSOPPSKRIFT 4: alltid, også bak et gjerde).
Teglregelen (HUSOPPSKRIFT 4): ingen etasjebånd på tegl og mur. Gesims under takfoten er IKKE slått på for Marketenteriet: gesimsen i
src/07 er en ring rundt huset og ville tegnet kanten over fløyveggene som del 2 fjerner. Den må deles ved fløyene først.
Marketenteriet (husarket, godkjent 16.12 til dom): takfot 3,9, møne 7,6, halvvalm 1,6/1,1 i begge ender (NØ antatt lik SV), fløy NV
senter 6,68 b 4,63 takfot 6,3 spiss 8,0, fløy SØ senter 7,94 b 3,56 takfot 5,96 spiss 7,5, fire vinduer og dør på hver langside,
NØ-gavlen satt lik SV (antatt), to piper ved mønet (6,1 og 9,0 m fra SV), `takarker: lest` (modellens SØ-ark er bakfløyen). Farger =
Vegars «rød tegl» fra paletten. Regel 52 leser `takfot/spiss` på fløyene. Bevis: `fasit.py sjekk` bare dette huset; før/etter-ark i
~/Claude/sot-deler-16122026-foer-etter.jpg.

## Tak for hele byen (16.12, tak-hele-byen-16122026)
    ~/sot-maskin/py/bin/python verktoy/tak_fra_dom.py [--tørt] && ~/sot-maskin/py/bin/python verktoy/floy_dom.py [--tørt]     takendene og fløyene gjennom taket fra DOM − DTM for alle hus (kilder/tak-dom-ender.json, kilder/husregister/floy_dom.json; lister i rapport/tak-dom/), lagt på av datalag.legg_paa_tak_dom etter takakse og før Vegars lag; bilder: verktoy/tak_bilder.py <før-commit>

## Sammensatte hus: deler og fløyer (18.12, fredag-2)
    ~/sot-maskin/py/bin/python verktoy/deler_inn.py && ~/sot-maskin/py/bin/python verktoy/tak_fra_dom.py && ~/sot-maskin/py/bin/python verktoy/floy_dom.py && ~/sot-maskin/py/bin/python verktoy/ligner.py
- `deler_inn.py`: deler[] i et ikke godkjent husark blir egne kropper i tegningen («<id>~<n>»), hovedkroppen får arkets takfot/møne/takform,
  type inn skjuler det innlagte bygget (tegning.inn). Den udelte tegningen står i `tegning.bygg_udelt`. Liste: rapport/deler/liste.md.
  `husregister_ark.py --tegning <id>` på et slikt hus skriver tegningen på nytt uten delene: kjør deler_inn.py etterpå.
- `datalag.ligner_fordel`: en lest fasade legges på den kroppen veggen hører til, og deles der to kropper møtes i samme liv.
- `tak_fra_dom.py`: sammensatte hus måles fløy for fløy mot dagens omriss. Taket bygges om bare når fløyene gjenskaper dagens tak.
- `floy_dom.py`: en «fløy» som er husets eget møne på tvers av målt akse, slås av.
- Bilder: `verktoy/deler_bilder.py <før-commit> --hus id … --floy id …`.

## Logikken over hele byen: trapp under dør og gesims (18.12, fredag-3)
    ~/sot-maskin/py/bin/python verktoy/logikk.py [--bilder <før-commit>]     lista i rapport/logikk/liste.md, arket i ~/Claude/fredag-3-gate.jpg
- `datalag.legg_paa_logikk` gjelder alle hus, uten felt i arket. Den kjøres i alle() rett før Vegars lag og på nytt etter målt-laget.
  Det regelen har lagt på, har `regel: 1` og regnes ut på nytt hver gang. `LOGIKK=0` gir kartet uten.
- Trapp: dør med terskel 0,12–2,5 m uten trapp. Ikke luke (under 1,3 m høy), port (over 2,4 m bred), foran en port, inne i et annet bygg,
  eller der over 3 trinn går gjennom en mur. `trapp=bort` i vegar.json vinner.
- Gesims (`gesims.kanter`): stykker langs takfoten på teglhus, i veggens farge × 0,85. Ikke på gavler, over fløyer gjennom taket, mot et like
  høyt nabobygg eller på felt/segmenter i annen farge. Uten `kanter` tegner src/07 ringen som før (Infanterikasernen). Teglhus: aldri etasjebånd.
