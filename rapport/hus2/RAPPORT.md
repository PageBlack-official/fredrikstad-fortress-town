# SOT HUS 2: kalkylen over alle hus + Ekserserhuset, Ved Torvet, Provianthuset (PAG-1737)

Bestilt av Fable etter Vegar 21.11 23:22: «du måler og kalkulerer og deretter døgn etter døgn». Gren `hus-2011` fra 84b7eec (Bullgården). Studio, iMac, 21.11.2026.
Tidene under er iMac-klokka (commit-stemplene).

## Steg 0: kalkylen (`rapport/hus2/kalkyle.csv`, `kalkyle.json`)

`python3 verktoy/husark_kalkyle.py` (8 s). Bildevalget fra PAG-1724 (`husark_bilde.velg`) over alle 349 modellhus med midtpunkt i Gamlebyen-avgrensningen (`register.omraade`: innenfor vollene + Gamlebyen-rammen). Ingen husark i steg 0.
Nytt i bildevalget (`husark_bilde.Hinder`, brukes også når et hus velger bilder): siktlinja stoppes av voll, mur (ikke støttemur), trekrone/hekk og parkering, ikke bare av hus. Bullgårdens valg er uendret.

| | antall |
|---|---|
| hus | 349 |
| gatefasader (fri vegg 3 m+ mot gate, sti eller plass) | 927 |
| brukbare fasader (fri sikt, hele høyden, bilde fra 2019 eller nyere) | 293 |
| **hus der alle gatefasader er brukbare** | **34** |
| **hus der bare noen er brukbare** | **134** |
| **hus der ingen er brukbare** | **152** |
| hus uten gatefasade | 29 |

Grunn per fasade som ikke er brukbar: hus foran 338, for gammelt bilde (bare 2010) 92, ingen pano innen 45 m og 65° 83, tre/hekk 75, voll 19, bil (parkeringsflate foran) 11, for nær (ser ikke hele høyden) 9, mur 7.

Slik skal tallene leses:
- «Hus foran» er det største hinderet. Mange av disse fasadene vender mot gårdsrom eller trange smug, og dit kommer ikke bilen.
- «Bil» er lest av parkeringsflatene, ikke av bildet. Trær og hekker er DOM−DTM fra 29.10. Ingen bilder er åpnet i steg 0.
- Kalkylen er optimistisk: Provianthusets 2024-bilde rett foran ser Hovedvakten (verktøyet merket det riktig som hus foran). Ekserserhusets beste 2024-bilde av gavlen sto 33 m unna, og et 2010-standpunkt står i modellen under en vegg (Googles posisjon ligger 1–3 m feil). Det ses først på arket.

## Hus 1–3

| hus | start–slutt | min | commit | nye former | nye farger | /rask |
|---|---|---|---|---|---|---|
| Ekserserhuset bnr-193867510 | 23:28–23:35 | 7 | 1e12021 | 0 (nytt felt `behold_ulest`) | 0 | ikke publisert (se Publisering) |
| Ved Torvet bnr-193868495 | 23:35–23:40 | 5 | 499190d | 0 (nytt felt `takform.mone_langs`) | 0 | ikke publisert |
| Provianthuset bnr-193870317 | 23:40–23:46 | 6 | ad5b639 | 0 | 0 | ikke publisert |

Ark foto | modell per fasade: `python3 verktoy/husark_kontroll.py <id>` med `HUSARK_RAPPORT=hus2` gir `rapport/hus2/ark/` (gitignorert, Street View). Med `HUSARK_MERKE=-foer` mot forrige bygg gir den `*-foer.png`, altså modellen før arket. Modellbildene alene ligger i `rapport/hus2/modell/`.

### Ekserserhuset
- Gavlen mot Kasernegaten (z3, 33 m): blågrå dør med glass midt på, ett vindu på hver side av den, og to vinduer i gavlen over takfoten. Før sto det én vindusrad og ingen dør.
- Langsida (z0, 36 m gjennom trærne): lys grå tofløyet plankedør midt på, med 3 vinduer på hver side i fag (5,0 / 9,85 / 14,5 m fra døra).
- Sørgavlen (a1, 9 m, 66° skrått): 2 + 2 vinduer, plassert symmetrisk.
- Mål: takfot 4,0 og møne 7,8 (før 4,1 og 8,8). Halvvalm i begge ender, valmfoten 6,2–6,8 m.
- «Sunket» var gavlen: én rad, ingen dør, ingen valm. Høyden var nær riktig.
- Langsida mot hagen har ikke bilde. Elementene modellen hadde der står (`behold_ulest`).

### Ved Torvet
- Før: h 10,1. Nå takfot 3,8 og møne 6,7, med saltak i tegl (byens eksisterende 110/88/78) og rød vegg (eksisterende 176/74/62).
- Fotoet viser at veggen mot gårdsplassen er en langside med takfot, ikke en gavl. Mønet går derfor parallelt med den korte veggen (`mone_langs`).
- To sprossevinduer tett i tett. Gavlen mot Torvgaten har dør og vindu (36 m bak birka, usikre).

### Provianthuset
- Langsida mot Toldbodgaten: 8 svarte buede dører og luker i rød teglbue, med Bullgårdens form.
- Kilden er c8 fra aug. 2010, fordi ingen 2024-panorama har fri sikt. Døra i nordøstenden og vegghøyden 5,9 m er kontrollert i b8 fra mai 2024.
- Den oransje flaten var veggfargen (laks 252/188/144) i grunnmuren under husfoten. Foten står 1,35 m over bakken midt på langsida. Veggfargen er nå steingrå (eksisterende farge), og åpningene står ned til bakken.
- Natursteinen er varmere (180/166/160, samme tone som Bullgården). Taket er urørt.

## Krav

| | før (05b3a36) | etter (ad5b639) | krav |
|---|---|---|---|
| bildetid i bevegelse, dra (median av 3 runder) | 20,7 ms (20,7 / 20,1 / 25,8) | 20,6 ms (20,8 / 19,2 / 20,6) | ≤ 21,7 ms |
| tegnekall i 3D-passet | 426 | 426 | ≤ +2 per hus |

Målt på iMac, `PW_GPU=1 RUNDER=3 VARIG=8 PROVER=dra,pass node verktoy/ytelse_maal.mjs`, før og etter vekselvis i samme kjøring, 4096×1854.
Tallene er ikke sammenlignbare med minien i PAG-1724 (94 ms der).
Ingen nye farger: hvert hus bruker farger byen har fra før, så ingen husark koster et kall.

Regler: 52 er grønn for alle tre (og Bullgården). 41 og 48 er grønne. 44 er rød som før (Lysthuset, ikke berørt).

## Det jeg ser avviker på arkene
- Ekserserhuset z0k: kartets kamera står inne i et modelltre, så langsida kan ikke sammenlignes derfra. f0k fra sørenden viser langsida, men med veggen nærmere enn i fotoet (Googles posisjon).
- Ekserserhuset: oker 243/149/74 er mettere enn fotoet (ca. 205/140/65). Den er beholdt for å ikke koste et kall.
- Ved Torvet z4k: kameraet står 3–4 m nærmere naboens gråhvite gavl enn i fotoet, og birka i modellen dekker mer. Pipa mangler (står i arket).
- Provianthuset c8k: 2010-standpunktet havner flere meter feil i modellen, så åpningene er kontrollert i et eget modellbilde 14 m ut fra veggen (`rapport/hus2/modell/bnr-193870317-t40.png`). Plassene langs veggen er usikre ±1,5 m.
- Provianthuset a6k: der fotoet viser det hvite teglhuset og åpen utsikt, står Provianthusets vegg med to vindusrader i modellen. Det er fotavtrykket eller naboens, og hører ikke til denne saken. Den beige muren på bakken foran finnes ikke i fotoet.
- Natursteinsmønsteret leser som blokker på nært hold. Det er ett mønster for hele byen (står i arket).

## Publisering
`sh rask.sh` stoppet ved push: kjøremiljøet (Paperclip) setter `credential.helper` tomt og skriver `git@github.com:` om til https, og kjøringen har ingen GitHub-identitet. Jeg har ikke omgått det. Alle tre commitene ligger lokalt på `hus-2011`, og `sh rask.sh` publiserer alle tre på én gang når push virker fra et vanlig skall.

## Retting etter mottakskontrollen (Fable 21.11 23:45) og ny kilderekkefølge (23:50)

Studio 22.11 kl. 00:00–00:15.

**Motoren: farge som attributt.** `mat()` i `src/05_bygg.js` har fått en attributtvariant (`matA`, define `FARGE_ATTR`). Der leses fargen og skyggetonen per punkt (`aFarge`/`aSkygge`) i stedet for fra uniformen. Samleren i `src/07` flytter bitene til husark-husene dit og fyller attributtene fra materialets farge. En ny farge i et husark koster dermed ingen tegnekall, og hus uten husark tegnes som før. `?fargeattr=0` slår det av.
- Tegnekall: 426 → 424. Fem husark-hus deler nå 2 materialer i stedet for ett per farge.
- Bildetid i bevegelse (dra) på iMac, `PW_GPU=1 RUNDER=5 VARIG=8 PROVER=dra`, før (bf1a5c4) og etter vekselvis i samme kjøring: median **19,7 → 19,8 ms**. Krav ≤ 20,7 ms. Maskinen hadde last 11 under første forsøk, og de enkelte rundene spriker 19–26 ms på begge byggene.

**Fasadesegmentene:** et eldre lag (`fasadesegmenter`, tegningens farge per segment) malte langsida på Ekserserhuset i den gamle mettede oransje fargen oppå husarket. `legg_paa_husark` fjerner det nå, så husarket eier veggfargen.

**Kilderekkefølgen** er dokumentasjon først og Street View som kontroll. Hvert husark har nå `dokumentasjon` (hva kilden sier) og `felt_kilder` (kilde per felt). `felt_kilder` følger med ut i dataene (`bygg.husark.felt_kilder`).
- Ekserserhuset: Askeladden 116956-11 (1808, tre, fredet 2008) og lokalhistoriewiki (én etasje, bindingsverk med bordkledning, **halvvalm**). Det bekrefter takformen. Ingen mål, farger eller tegninger er oppgitt. Fotavtrykket i Askeladden er 41,1 × 13,0 m, likt modellen.
- Provianthuset: Askeladden 116956-2 (1674–96) og lokalhistoriewiki (granitt, gavlvegger i tegl, saltak med gavl i hver ende). Gavlene i tegl står i `ikke_uttrykt`, fordi ingen panorama ser dem fritt.
- Ved Torvet: SEFRAK 0106-1105-037 «Uthus II, Torvgt. 60 A»: 1½ etasje, **helvalmtak**, vertikalt over- og underliggerpanel, 8,40 × 5,60 m. Takformen er rettet fra saltak til valm. Dokumentasjonen vinner på konstruksjon, og gavlbildet z3 viser heller ingen gavltrekant.
- Ikke funnet på nett: Antikvarisk oppmålingskartotek, landsverneplanen (Verneplan for Fredrikstad festning 2006) og eldre foto av Ekserserhuset og Torvgt. 60 A. DigitaltMuseum blokkerer automatiske søk.

**Ekserserhuset** (Fable pkt. 1):
- Taket er mørk grå tegl 92/88/90, før rød 170/108/92. Halvvalmen leser nå som mørk trekant over gavlen. Geometrien var riktig: valmfoten ligger 6,3–6,8 m over bakken og er 41 % av gavlbredden, mot 42 % i fotoet. Det var den røde fargen mot himmelen som skjulte den.
- Veggen er dempet oker 222/168/110, med kulør og metning fra fotoet (sol 150/108/66, skygge 125/102/78). Før var den mettet 243/149/74.
- Døra i gavlen er hvit, med glassfelt øverst (Bullgårdens tofløyede fyllingsdør). Før var den blågrå og uten glass.
- Vinduene er sprossevinduer med 6 ruter og hvit karm, en form som fantes fra før. Før var de krysspost med 4 ruter.

**Ved Torvet** (Fable pkt. 2):
- Vinduene er sprossevinduer med 6 ruter og hvitere karm (240/240/234). Taket er helvalm etter SEFRAK. Veggen er mørkere rød 158/72/60, etter fotoet i skygge 69/49/45.
- Nabohuset til venstre er **Arnesgården** (bnr-193867545), ikke Kiørboegården. Det har fått et husark for gavlen mot gårdsplassen (v1, mai 2024). Veggen er lys grå-hvit 234/233/230 (før beige 253/240/214), og taket er mørk grå. Gavlen har bare ett vindu, i øvre etasje, og det sto alt riktig i modellen. Det er nå et sprossevindu med hvit karm. «Flere vinduer» i z4 er langsida mot Kirkegaten, og den står (`behold_ulest`).

**Vinduene** (pkt. 4): Bullgårdens former finnes. «Sprosser» (post, losholt og sprosse i nedre ramme, altså 6 ruter) brukes nå på alle tre husene der fotoet viser 6 ruter. 0 nye former.

Regler: 52 grønn for alle fem husark, 41 og 48 grønne, 44 rød som før (Lysthuset). Bygger og laster uten JS-feil.

Avvik som står igjen:
- Ekserserhuset: takfoten i gavlen mot Kasernegaten står 1,4 m høyere i det vestre hjørnet, fordi fotavtrykket er skjevt mot takkroppen. Det står i arket.
- Ved Torvet: glasset er lysere grått enn i fotoet. Glassfargen er felles for hele byen og er ikke endret her.

## Steg 0 på nytt: dokumentasjonen først, alle dører prøvd (CEO 22.11 00:13)

`~/sot-maskin/py/bin/python3 verktoy/husark_kalkyle_dok.py` (30 s) skriver `kalkyle.csv` og `kalkyle.json`. Forrige kalkyle, som bare telte Street View (21.11 22:49), ligger i `kalkyle-sv-2249.csv`. Det er bare telling, uten husark. Metoden står i skriptets hode.

**Kildene, hentet 22.11 og lagt i `kilder/dok/`:**
- Askeladden: `api.ra.no/kulturminner`, 116956-* og kirka 85918, koblet på omrisset.
- SEFRAK: `api.ra.no/sefrak_kartverket`, koblet på bygningsnummeret.
- Kvartaltegningene: `kvartal-kobling.json`.
- Lokalhistoriewiki: søk på de 57 husnavnene.
- Kommunens kulturminneplan: `kulturminner.json`.

**Street View, alle år:** `kilder/gate/sv_tid.json` (`verktoy/sv_tid.py`) inneholder tidsmaskinen for hvert panorama i lageret og for nabopanoramaene, i to ledd. Det gir 6 067 panoramaer, hvorav 3 820 er fra 2019 eller senere. Lageret hadde 931. Vinterbildene fra nov. 2020 og okt. 2019 er nye.

**Søket er utvidet:**
- Avstand opptil 80 m og vinkel opptil 75°. Det tar med nabogatene.
- Hele høyden trengs ikke i bildet.
- Husene regnes 1 m smalere i sikten, fordi Googles posisjon kan ligge 1–4 m feil.
- Tre er et mykt hinder. Bildet merkes «løv av» (okt.–apr.) eller «bak løv».

| avgjøres av | hus | minutter (anslag) |
|---|---|---|
| dokumentert og kontrollert | 197 | 2 106 |
| dokumentert, ikke sett i dag | 66 | 506 |
| bare sett | 72 | 588 |
| usett, tegnes etter nabohus | 14 | 98 |
| **sum** | **349** | **3 297 (ca. 55 t)** |

- **Gatefasader:** 619 av 927 er sett i et bilde fra 2019 eller senere, mot 293 før. 664 er sett i et bilde fra et hvilket som helst år.
- **Fasadene sett i dag:** 421 er uten tre, 182 med løv av og 16 bak løv.
- **Bare eldre bilde:** 45 fasader, nesten alle fra 2010.
- **Ikke sett fra noe sted:** 263 fasader. Grunnene er hus foran (210), ingen pano (29), voll (12), mur (6) og bil (6).
- **Per hus:** 148 hus har alle gatefasader sett i dag, 120 har noen, 52 har ingen, og 29 hus har ingen gatefasade.
- **Dokumentasjon:** SEFRAK 226 hus, kvartaltegning 198, Askeladden 45, lokalhistoriewiki 30, kulturminneplan 10. 21 hus har bare kvartaltegningen.
- **Tak:** ortofotoet 2024 dekker taket på alle 349 hus. Ingen tak ligger mer enn halvt under en trekrone.
- **Gavl:** gavlen kan ikke ses i ortofoto, og skråfoto er ikke hentet. Kolonnen står derfor «nei» på alle hus.

**Minuttene er et anslag** ut fra HUS 2: første pass tok 5–7 min per hus, og rettingen 21 min for fire hus. Formelen står i skriptets hode. Snittet per hus:
- dokumentert og kontrollert: 10,7 min
- dokumentert, ikke sett i dag: 7,7 min
- bare sett: 8,2 min
- usett: 7,0 min

Bullgården, Ekserserhuset, Ved Torvet, Provianthuset og Arnesgården er allerede gjort, men de er talt med.

**Kalkylen er fortsatt optimistisk:**
- Siktlinja er regnet mot modellen. Om bildet faktisk viser fasaden, ses først på arket.
- «Sett» betyr at et panorama står foran med fri linje. Det sier ikke at fasaden er lesbar på 80 m.
- At et hus er dokumentert betyr at det finnes en kilde. Om kilden sier noe om fasaden, er ikke lest ennå. SEFRAK gir som regel takform, etasjer, kledning og mål. Kvartaltegningen gir fasaden slik tegneren så den.

## Stikkprøve: er «sett i dag» også lesbar? (CEO 22.11 00:44, pkt. 1)

`verktoy/husark_stikkprove.py` trekker fasader blant de 619 som er «sett i dag» med fast frø. `sv_hent.mjs` henter bildet fra panoramaet kalkylen valgte, og fasadens omriss (0–6 m) tegnes inn før bildet leses. Bildene er gitignorert (`rapport/hus2/sv/stikk*/`). Dommen per fasade står i `stikkprove.csv`.

- **CEOs gruppe** (40–80 m og over 60°, 19 fasader): 10 trukket, **0 lesbare**. To av panoramaene gis ikke lenger: Isegran brygge juli 2019 er svart, og brukerbildet ved Hovedvakten (2019) blir erstattet av apr. 2010.
- **Resten** (600 fasader): 30 trukket, **15 lesbare, 7 delvis og 8 ikke**. Det som stopper, mangler i modellen: hekk og tujahekk, plankegjerde, annet hus (posisjonsfeilen), stillas og byggenett (2020 og 2024), varebil og container, frukttrær og løv.

**Fremskrevet:** ca. **300 av 927 gatefasader er lesbare i dag** (95 % ca. 200–400). Tar man med de delvis lesbare, er tallet ca. 440. Tallet 619 er altså et tak.

**Virkning på kategoriene** (forventet antall hus, når 50 % / 73 % per fasade er lesbar og CEO-gruppa er 0):
- «Dokumentert og kontrollert» faller fra 197 til ca. **134 / 167**. Resten flytter til «dokumentert, ikke sett i dag».
- «Bare sett» faller fra 72 til ca. **54 / 64**, og noen av dem blir usett.
- Minuttene endres lite, fordi gruppene ligger på 7–11 min per hus. Endringen gjelder kontrollen: flere hus tegnes etter dokumentasjonen uten fargekontroll i dag.

**Løv (pkt. 4):** i kalkylen er mai allerede «bak løv». «Lest gjennom birka i mai 2024» gjelder husarket for Ved Torvet, ikke kalkylen. Oktober regnes derimot som «løv av», og Kirkegt. 31 i okt. 2019 står i full løv. 62 fasader er «løv av» bare fordi bildet er fra oktober. Løv av bør gjelde bare nov.–apr. Kalkylen er ikke kjørt på nytt med det.
