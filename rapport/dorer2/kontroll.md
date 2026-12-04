# DØRER 2 (PAG-1922, 26.11): Kulturminnesøk/RA/digitaltmuseum for Sanitærhuset og fem Isegran-hus

Resultat: ingen av de seks husene fikk en ny lest fasade. Ingen er godkjent, ingen ark er endret, og kartet er uendret. Alle seks står som usett i `usett.csv` med dørene og hva hver ga. Etter stengt-dor-regelen er de nå usett, og de skal tegnes nøkternt etter nabohus og tegning i en egen runde.

## Dører
- **Kulturminnesøk / Askeladden:** api.ra.no (OGC API: `kulturminner`, `KulturminnerFredaBygninger`, `brukerminner`). Ingen av husene har en oppføring. På Isegran står bare lokalitet 100636 (skipsvrak). Sanitærhuset står ikke blant de 40 fredede bygningene i rammen. Kulturminnesøk-siden er en JS-app, og API-et gir ingen bilder.
- **Riksantikvarens fotoarkiv:** det ligger på Wikimedia Commons (T015-serien). Det gir 18 Fredrikstad-filer, og ingen av dem viser disse husene (tollboden og pakkhuset 0257/0258).
- **digitaltmuseum.no/.org:** Cloudflare-sperre («Verifiser at du er et menneske»), både med curl og med Chrome via Playwright. Den er ikke omgått. api.dimu.org krever nøkkel. Europeana, som høster DigitaltMuseum, ga ingen av husene. Websøk fant bare ØFB.1973-00941 (seilbåt mellom Gamlebyen og Isegran, ca. 1900–1920).
- **Wikimedia Commons:** to kategorier pluss geosøk (400 m Isegran, 200 m Sanitærhuset). 20 bilder er åpnet (`cbilder/` lokalt, ikke committet). Bare c05 («Isegran.JPG», 29.08.2006) viser et av husene: Kabelmagasinets SØ-gavl. Den var lest fra før.
- **Nasjonalbiblioteket:** to Isegran-bilder, begge avstandsbilder.
- **lokalhistoriewiki:** Isegran, Isegran fort og Toldbodgaten. Bildene er postkort og avstandsbilder. To gamle bilder av kaia er udaterte og teller ikke.
- **Forsvarsbygg landsverneplan:** verneplanen for Fredrikstad festning (2006) finnes ikke på nett. Isegran-husene eies av kommunen.

## Det som fortsatt er usett, og hvorfor
Isegran har bare apr. 2010 i Street View, og ingen åpen kilde gir nyere fasadefoto. Sanitærhuset ligger under vollkanten, og bare apr. 2010 fra kaia viser veggene. Neste dør som ikke er prøvd, er digitaltmuseum i en vanlig nettleser med et menneske bak. Det er ikke Vegars jobb (aldri be Vegar ta bilder), men et oppslag på 5 minutter for den som åpner siden. Søk på «Isegran», «Kabelmagasinet», «Widdingstua» og «Sanitærhuset Fredrikstad» hos Østfoldmuseene og Fredrikstad museum.

## Regler
Ingen ark er endret, så 44/48/52 og dom_sjekk er som på 7b584fa (grønne, OPPFYLT). 93 godkjente ark er talt etter commit.
