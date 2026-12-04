# Hvilke kilder gir fasadedata? Fem hus fra «dokumentert og kontrollert» (PAG-1738, 22.11)

Laget av `verktoy/kilder_maal.py` (fast frø 2211). Kilden er lest, ikke bare telt.

| kilde | hus | gir konstruksjon | gir elementer (vinduer/dører) | gir farge |
|---|---|---|---|---|
| Askeladden | 2 | 2 | 0 | 0 |
| SEFRAK | 5 | 5 | 0 | 0 |
| lokalhistoriewiki | 1 | 0 | 0 | 0 |
| kvartaltegning | 3 | 0 | 1 | 0 |

Registeret for de fem husene, felt for felt (antall hus per klasse):

| felt | dokument | husark | maalt | tegning | foto | dom | utfylling | ukjent |
|---|---|---|---|---|---|---|---|---|
| omriss | 0 | 0 | 4 | 0 | 0 | 1 | 0 | 0 |
| hoyde | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| takform | 0 | 0 | 0 | 1 | 4 | 0 | 0 | 0 |
| vegg | 0 | 0 | 0 | 5 | 0 | 0 | 0 | 0 |
| tak | 0 | 0 | 0 | 4 | 1 | 0 | 0 | 0 |
| sokkel | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 |
| piper | 0 | 0 | 0 | 5 | 0 | 0 | 0 | 0 |
| vinduer | 0 | 0 | 0 | 2 | 0 | 0 | 2 | 1 |

## Offisersvakten (bnr-193870309)
- **Askeladden 116956-4 Offiservakten - Corps de garde**: konstruksjon: mur | felt: hovedmateriale=Teglstein; datering=1800 tallet, andre kvartal 
- **SEFRAK 0106-1105-268 OFFISERSVAKTEN**: konstruksjon: antallSkorsteiner, bredde, etasjetall, fasade, lengde, takform, underbyggingsKonstr, yttervegg | felt: takform=Helvalmtak; etasjetall=Hus i 1 etasje; yttervegg=Mur av teglstein; fasade=Alle typer sement-/kalkpuss; lengde=640; bredde=380; antallSkorsteiner=1; underbyggingsKonstr=Grunnmur. Naturstein uten bindemiddel (tørrmur)
- **lokalhistoriewiki Offisersvakten i Fredrikstad**: bare tittelen er hentet, teksten er ikke i arkivet
- **Registeret i dag** (feltet: klasse, kilde): omriss: maalt (kommunekart FKB 29.10); hoyde: maalt (Kartverket DOM−DTM, tilpasset takflatene (tak_enkel.py)); takform: foto (Gatevandring (gatekamera + Street View med dato)); vegg: tegning (2019-trykket (dømt)); tak: tegning (ortofoto 2024 (brungrå) = 2019-trykket (dømt): tegningens farge); piper: tegning (piper/arker fra grunndata, flyttet av kommunekart FKB 29.10: pipene står på det nye taket ); vinduer: tegning (tegning 6, foto 3) -> roedt
- **Street View**: 3 av 4 gatefasader sett i 2019+; anslått lesbare 1.5 (2.2 med delvis)

## Hovedvakten – det gamle slaveri (bnr-193870325)
- **Askeladden 116956-1 Det gamle slaveri**: konstruksjon: tak, valm | felt: hovedmateriale=Stein; datering=1700 tallet, andre kvartal 
- **SEFRAK 0106-1105-265 DET GAMLE SLAVERI, W. COUCHERONSV. 104**: konstruksjon: antallSkorsteiner, bredde, etasjetall, fasade, lengde, takform, underbyggingsKonstr, yttervegg | felt: takform=Vanlig saltak; etasjetall=Hus i 1 etasje; yttervegg=Mur av naturstein fuget eller tørr; fasade=Ingen kledning utenpå konstruksjonen; lengde=3340; bredde=1150; antallSkorsteiner=2; underbyggingsKonstr=Grunnmur. Naturstein uten bindemiddel (tørrmur)
- **Registeret i dag** (feltet: klasse, kilde): omriss: maalt (kommunekart FKB 29.10); hoyde: maalt (Kartverket DOM−DTM 1 m, vegg og takhelning tilpasset per hus (rapport/hoyder), sikkerhet h); takform: foto (Gatevandring (gatekamera + Street View med dato)); vegg: tegning (2019-trykket (dømt)); tak: tegning (ortofoto 2024 (rød tegl) = 2019-trykket (dømt): tegningens farge); sokkel: foto (sokkel fra Street View-avlesningen (verktoy/sokkel.py, 02.11)); piper: tegning (piper/arker fra grunndata, flyttet av kommunekart FKB 29.10: pipene står på det nye taket ); vinduer: tegning (tegning 28) -> ukontrollert
- **Street View**: 3 av 4 gatefasader sett i 2019+; anslått lesbare 1.5 (2.2 med delvis)

## bnr-193867804 (bnr-193867804)
- **SEFRAK 0106-1105-092 HOVEDBYGNING, KASERNEGT. 50**: konstruksjon: antallSkorsteiner, bredde, etasjetall, fasade, lengde, takform, underbyggingsKonstr, yttervegg | felt: takform=Vanlig saltak; etasjetall=Hus i 2 etasjer; yttervegg=Lafteverk; fasade=Vertikalt trepanel,høvlet,pløyd, med eller uten kantprofil; lengde=1100; bredde=800; antallSkorsteiner=1; underbyggingsKonstr=Grunnmur. Naturstein uten bindemiddel (tørrmur)
- **kvartaltegning Kvartal12, Kvartal14**: ingen fasadedata
- **Registeret i dag** (feltet: klasse, kilde): omriss: dom (husdeling etter tegningen: Vegars dom 10.11.2026: 51 Kasernegaten — den smale beige delen ); hoyde: maalt (Kartverket DOM−DTM, tilpasset takflatene (tak_enkel.py)); takform: foto (Gatevandring (gatekamera + Street View med dato)); vegg: tegning (Street View 2024 (laks); tegningen har grå (2019-trykket (dømt))); tak: foto (ortofoto 2024 (rød tegl) = kvartaltegningen Kvartal14 (IoU 0.59): tegningens farge); sokkel: foto (sokkel fra Street View-avlesningen (verktoy/sokkel.py, 02.11)); piper: tegning (piper/arker fra grunndata, flyttet av kommunekart FKB 29.10: pipene står på det nye taket ); vinduer: utfylling (utfylling 18, foto 5) -> ukjent
- **Street View**: 1 av 2 gatefasader sett i 2019+; anslått lesbare 0.5 (0.7 med delvis)

## bnr-193971334 (bnr-193971334)
- **SEFRAK 0106-1105-206 UTHUS I, RAADHUSGT. 18**: konstruksjon: bredde, etasjetall, fasade, lengde, takform, underbyggingsKonstr | felt: takform=Mansardtak; etasjetall=Hus i 1 etasje; fasade=Vertikalt over-og underliggerpanel, med eller uten kantskjæring; lengde=1200; bredde=680; underbyggingsKonstr=Grunnmur. Naturstein uten bindemiddel (tørrmur)
- **kvartaltegning kvartal6**: elementer: 3 vinduer/dører fra tegningen
- **Registeret i dag** (feltet: klasse, kilde): omriss: maalt (kommunekart FKB 29.10); hoyde: maalt (Kartverket DOM−DTM 1 m, vegg og takhelning tilpasset per hus (rapport/hoyder), sikkerhet m); takform: foto (Gatevandring (gatekamera + Street View med dato)); vegg: tegning (2019-trykket (dømt)); tak: tegning (ortofoto 2024 (falmet tegl); tegningen har rød (2019-trykket (dømt))); piper: tegning (piper/arker fra grunndata, flyttet av kommunekart FKB 29.10: pipene står på det nye taket ); vinduer: utfylling (utfylling 5, tegning 3) -> ukjent
- **Street View**: 1 av 2 gatefasader sett i 2019+; anslått lesbare 0.5 (0.7 med delvis)

## bnr-193971903 (bnr-193971903)
- **SEFRAK 0106-1105-053 UTHUS II, TOLDBODGT. 36B**: konstruksjon: bredde, etasjetall, fasade, lengde, takform, underbyggingsKonstr, yttervegg | felt: takform=Pulttak; etasjetall=Hus i 1 etasje; yttervegg=Bindingsverk; fasade=Vertikalt over-og underliggerpanel, med eller uten kantskjæring; lengde=600; bredde=200; underbyggingsKonstr=Punktvis bæring. Naturstein uten bindemiddel (tørrmur)
- **kvartaltegning Kvartal10**: ingen fasadedata
- **Registeret i dag** (feltet: klasse, kilde): omriss: maalt (kommunekart FKB 29.10); hoyde: maalt (Kartverket DOM−DTM 1 m, vegg og takhelning tilpasset per hus (rapport/hoyder), sikkerhet m); takform: tegning (rent tak etter tegningen og DOM (verktoy/tak_enkel.py, 30.10)); vegg: tegning (2019-trykket (dømt)); tak: tegning (ortofoto 2024 (brungrå) = 2019-trykket (dømt): tegningens farge); piper: tegning (piper/arker fra grunndata, flyttet av kommunekart FKB 29.10: pipene står på det nye taket ); vinduer: ukjent (ingen vinduer i modellen) -> ukjent
- **Street View**: 1 av 1 gatefasader sett i 2019+; anslått lesbare 0.5 (0.7 med delvis)
