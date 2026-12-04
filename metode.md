# Husregisteret: metoden (PAG-1738, Vegar 21.11: «en løsning som virker i all evighet»)

Slik bygges et kart der hvert hus har én sannhet, og der ingenting tegnes som om det var lest når det ikke er det.
Metoden er skrevet for Gamlebyen, men stegene gjelder for alle byer med bygningsnummer i et offentlig register.

## 1. Én nøkkel per hus
Hvert hus har en fast id: bygningsnummeret fra det offentlige registeret (Matrikkelen: `bnr-<nummer>`), ellers et løpenummer
som aldri brukes på nytt. Alt som sies om huset, peker på id-en, aldri på plassen i en liste.

## 2. Kilder i fast rekkefølge
1. oppmåling og dokument: kommunens omriss (FKB), høydemodell (DOM−DTM), fredningsdokument
2. tegning: oppmålingstegninger, kvartaltegninger, SEFRAK
3. gammelt foto
4. Street View: kontroll og fargen i dag

Hver kilde lastes ned én gang til `kilder/arkiv/<id>/` med dato, og leses derfra. Ingen leser kilden på nytt hver gang.

## 3. Kilde per felt, og ordet «ukjent»
Feltene i registeret er omriss, høyde, takform, veggfarge, takfarge, sokkel, piper og arker, og hvert vindu, hver dør og hver port.
Hvert felt har klasse, kilde og dato (`husregister.py`). Klassene er husark, maalt, tegning, foto og dom, som alle er kildet,
og utfylling og ukjent, som ikke er det.
Utfylling er alt en regel har satt der ingen kilde viser noe: vindusrytme, standardhøyde, høyde regnet fra tegningen,
nabohusets farge og simulerte fasader. **Utfylling tegnes ikke.** Et felt uten kilde tegnes nøkternt og står som «ukjent»
i registeret. Det er en jobb som venter, ikke en feil som skjules.

Fellen vi gikk i (22.11): en regel kan gjemme seg inni et verktøy som leser en kilde. Da får regelvinduene lesningens navn.
Steg 1 fant 1 049 utfylte vinduer. Da reglene ble slått av der de faktisk ble brukt (inni tegnings- og Street View-leserne),
forsvant 2 891. Regelen er derfor slått av ved kilden (`vinduer_regler.lag_vind`), ikke bare filtrert etterpå.

## 4. Huset leses fra ett bilde: husarket
`kilder/husark/<id>.json` leser huset fasade for fasade fra én kilde og godkjennes av et menneske. Et godkjent husark eier
huset og vinner over alt annet. Arbeidsgangen står i LESMEG under «Husark».

Mottakskontrollen i byggekjeden (`datalag.husark_ark`, `legg_paa_husark`) stopper byggingen når et godkjent ark ikke holder:
- Arket har ingen lest fasade (usett hus, eller bare kildesøk). Et slikt ark er kilder, ikke noe å tegne.
- Arket leser ikke takformen, og en kilde i arket (`felt.takform`) sier en annen form enn kartet tegner. Formen kartet tegner,
  leses fra takflatene og gavlene, ikke fra ordet i modellen: gavl over 0,4 m gir saltak, fire trekanter gir pyramide.
Takarkene (dormers) i modellen står til arket sier `"takarker": "lest"`. Da eier arket dem, også når det har null.
Klassen `dokument` er fredningsdokumentet, SEFRAK, landsverneplanen og oppmålingskartoteket. Står de som «tegning» i et ark,
leser registeret dem som dokument.

## 5. Kontrollen er målt, ikke dømt
Hver fasade sammenlignes med fotoet fra samme ståsted, og avviket måles automatisk: vindusposisjoner i meter, høyder
og farge i Lab. Er avviket over grensen, blir huset rødt i registeret.

    python3 verktoy/husregister_kontroll.py <id>|hendelser   -> kilder/husregister/kontroll/<id>.json

Kontrollen lager ingen render. Fasaden i husarket projiseres rett inn i fotoet med kameraet fra Street View-lenka, og modellens
trær står derfor ikke i veien. Først registreres kameraet: Googles posisjon ligger 1–3 m feil, så hele fasaden flyttes inntil
rammene passer, med høyst 1,5 m. Deretter søkes hvert element for seg, og avviket står i meter. Kuløren måles i a*b*. Lysheten
står for seg, fordi sol og skygge flytter den. Takfoten finnes der fargeskillet mellom vegg og tak er størst.
Måles bare når bildet holder: vannrett (pitch innen ±3°), fov ≤ 75 og minst 3 elementer sett. Ellers står fasaden som
«kan ikke måles», og huset blir verken grønt eller rødt. Huset er ferdig først når hver fasade er målt og grønn.
Krav til husarkene: ta et vannrett kontrollbilde (fov ≤ 75) per fasade og legg det i kilder/arkiv/<id>/ sammen med lenketallene.

## Høydemodellen som kilde for tak og bakke (22.11)
Kartverkets DOM − DTM (1 m) er en måling og står i rekkefølgen sammen med oppmåling og dokument:
- **Takfot og møne** måles i snitt tvers over huset. Standardhøyden 6,0 er en gjetning og skal byttes med målingen (Provianthuset: 3,8 over foten).
- **Takformen:** for hver ende av huset (hver fløy i et vinkelhus) måles hvor langt inn mønet starter, delt på halve bredden. Under 0,20 betyr gavl. Over det betyr valm eller halvvalm (`verktoy/tak_dom.py`). Sier en kilde valm eller pyramide og høydemodellen viser ingen fri gavl, tegnes taket etter kilden.
- **Inn i husarket:** `verktoy/tak_til_ark.py` skriver mønet og formen per ende inn i arket, med kilde. Dokumentet avgjør mellom halvvalm og helvalm, fordi høydemodellen ikke kan skille dem. Høydemodellen avgjør gavl eller ikke gavl. Når de to er uenige, står huset rødt. Knekktak (mansard) kan ikke ses i 1 m-ruter.
- **Omriss som slår sammen to hus**, deles der foto og høydemodell viser grensen (`kilder/husdeling.json`, med `id_punkt` for biten som beholder nøkkelen).
- **Bakken:** der DOM − DTM er over 1 m, ser ortofotoet en trekrone. Gress lest i ortofotoet tas ut der.
Skråfoto (Norge i bilder) krever lisens. Høydemodellen er det åpne alternativet for gavlene.

## Kartet tegnes bare fra arkene (22.11)
Hvert hus i registeret tegnes fra arket sitt, `kilder/husark/<id>.json`. Det finnes tre veier, og registeret sier hvilken som gjelder (`grunnlag`):
- **godkjent husark:** fasadene er lest fra bilder og godkjent (`legg_paa_husark`).
- **Vegars dom:** huset står slik han godkjente det (`legg_paa_dom`).
- **arkets tegning:** alle andre hus. `a['tegning']` er det kartet tegner, med klasse og kilde per felt og per vindu, dør og port. Det som står i `tegning.ukjent`, har ingen kilde og er tegnet nøkternt.

Modellen, rettelsene, kvartaltegningene, Street View og reglene er råmateriale. De leses inn i arket én gang:

    python3 verktoy/husregister_ark.py --tegning [id …]    (uten id: alle hus som ikke er godkjent eller i dommen)

Registeret leser tilstanden fra det samme arket: for hus som tegnes fra arkets tegning, er kilden per felt `tegning.kilder` og klassen per vindu, dør og port `tegning.elementer`. Rettelsene leses bare av `--tegning` (med `datalag.FRA_ARK = False`) når huset leses inn. Det er én sannhet per hus: endrer du en `kilder`-oppføring i arket, flytter huset seg i registeret. Endrer du rettelsene, flytter det seg ikke før huset er lest inn på nytt.

En endring i råmaterialet slår ikke ut i kartet før huset er lest inn på nytt. `husregister_kjor.py status` teller hus der tegningen er eldre enn råmaterialet (`tegning_foreldet`). Et registerhus uten tegning stopper byggingen. Regel 52 er rød hvis kartet tegner noe annet enn arket. `HUSREGISTER_FRA_ARK=0` gir kjeden uten arkene, til måling.

## 6. Tilstand per hus
- ferdig: alle felt er kildet, og kontrollen er grønn
- ukontrollert: alle felt er kildet, men kontrollen er ikke kjørt
- ukjent: minst ett felt er utfylling eller ukjent
- rødt: kontrollen har målt et avvik over grensen, eller en kilde i husarket (også et som ikke er godkjent) motsier det kartet tegner

    python3 verktoy/husregister_kjor.py status     -> kilder/husregister/register.json, rapport/husregister/status.md

## 7. Hendelsesstyrt: bare det som er nytt, kontrolleres
`python3 verktoy/husregister_vakt.py` sammenligner panoramalageret (Street View med dato) og kildearkivet med det vakta har
sett før. Kommer det et nytt panorama eller en ny fil, får bare husene der den nye kilden faktisk ser en fasade, en hendelse
i `kilder/husregister/hendelser.json`. Byen skannes aldri på nytt i sin helhet.

## 8. Overgangen må måles
Ingen overgang endrer et godkjent hus. Det måles felt for felt før og etter, og bildetiden måles før og etter
(`verktoy/ytelse_maal.mjs`). Kjeden skal gi samme resultat når den kjøres to ganger (regel 39).

## Ny by
1. Hent bygningspunktene og omrissene (Matrikkelen og FKB), og gi husene id.
2. Hent høydemodellen. Høyde og takform er da målt.
3. Last ned tegningene og fotoene per hus til `kilder/arkiv/<id>/`.
4. Kjør `husregister_kjor.py status`. Alt som ikke er kildet, står som ukjent.
4b. Les hvert hus inn i arket (`husregister_ark.py`, deretter `--tegning`). Fra nå tegnes kartet bare fra arkene.
5. Lag husark hus for hus der kildene finnes. Kjør vakta jevnlig.
