# DØRER 6, løp C (19:37–19:46, `date`; de tre husene lest om hverandre)

| hus | godkjent | grunn |
|---|---|---|
| bnr-193868053 Undervisningsbrakka | nei | **SØ-langsida er nå lest** for hovedkroppen u 0–15,0. Kilden er aug. 2010 (q0d, rett på fra plassen, 41,5 m): fem vinduer og to dører med trinn. Kontrollert mot skråfoto 2024 mot W og N. GEOMETRI: det lavere tilbygget i NØ (u 15,0–19,1, eget lavere saltak) ligger i samme omriss og trenger deler[]. |
| bnr-193868037 Marketenteriet | nei | NØ-gavlen 47° er usett og ført i `vegger_ikke_sett`. GEOMETRI: tverrgavl midt på begge langsidene i et halvvalmet tak. Kartet tegner tak og vegg oransje/laks; fotoet viser brunrød tegl. |
| bnr-193867359 Smedjegata 86 | nei | NV-veggen 305° mot hagen er usett og ført i `vegger_ikke_sett`. GEOMETRI: fasaden «langside uthus» står på pb-71s omriss etter delingen og må flyttes til pb-71.json. |

## Dørene per vegg (detaljer i `rapport/dorer6/dorer-<id>.json`)
- **Undervisningsbrakka SØ:**
  - Alle panoramaer etter 2010 innen 28–31 m er sperret av Den gamle spisesal (bnr-193868045). q0a–c viser spisesalens vegg.
  - Det frie panoramaet aug. 2010 ser hele veggen.
  - Skråfoto mot W og N viser samme rekke i 2024.
  - SEFRAK (15,0 m) er brukt som målestokk (21,3 px/m). z ± 0,3, fordi foten står bak biler.
  - Prøvd uten treff: DOM, Askeladden, Vegars bilder og Dropbox.
- **Marketenteriet NØ:**
  - 0 panoramaer innen 60 m. Vidt søk ut til 200 m / 88° ga heller ingen.
  - v0h mai 2024 viser bare valmen over gavlen.
  - Skråfoto mot S: gavlen i slagskygge under en krone. Mot W: i skygge bak valmen.
  - Prøvd uten treff: SEFRAK -289, Kvartal3, Askeladden, Vegars bilder og Dropbox.
- **Smedjegata 86 NV:**
  - 48 av 50 panoramaer er sperret av pb-71.
  - De to frie linjene fra Toldbodgata 40 (2010 og 2020): omrissene ble projisert inn i bildet, og veggen står bak gårdsrommet der (hvitt hus, trapp, gjerde).
  - Skråfoto mot E: slagskygge og krone.
  - Dropbox: «Julegate Kirkegata» 2011 er et kveldsbilde av gata, ikke av denne veggen.

## Kontroll av de sette fasadene (ark i `rapport/dorer6/ark/`, prøvebygd godkjent i kopi)
- Brakka:
  - gavl_sv (v2h) og langside_nv (v3h) stemmer.
  - q0d: rekkefølgen stemmer, men tilbygget mangler i kartet.
  - Veggen er lys rosa i kartet og dempet rød i fotoet.
- Marketenteriet v0h: tverrgavl, dør og vindusakser står i riktig rekkefølge. Fargene er mettet oransje.
- Smedjegata 86 v3h/v2h/v1h: v1h-fasaden hører til pb-71.
- Overskriften på kontrollarkene sier «kartet slik det tegnes nå», selv om forbered sa «godkjent i kopien: 3». Det må sjekkes i kontroll.py før en true leses av arket.

## Dører som ga noe nytt
- Street View aug. 2010 fra plassen ved Artillerigården (gfPgRFsXM1Au7RxSEeddGw): Undervisningsbrakkas SØ-langside rett på, hele hovedkroppen.
- Skråfoto 2024 mot W/N som kontroll av den samme veggen.

## GEOMETRI (til en senere runde)
- bnr-193868053: tilbygget i NØ trenger deler[] med lavere saltak.
- bnr-193868037: tverrgavler på begge langsidene i halvvalmet tak.
- bnr-193867359: «langside uthus» flyttes til pb-71.

Endret: `kilder/husark/bnr-193868053.json` (ny fasade langside_so, godkjent-grunn), `bnr-193868037.json` og `bnr-193867359.json` (vegger_ikke_sett, ikke_uttrykt, godkjent-grunn). Ikke committet.
