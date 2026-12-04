# SOT HUS 1: husark-metoden, formene som manglet, Bullgården som prøve (PAG-1724)

Vegar 20.11: «kan vi lage en regel slik at vi får rettet mange hus». Leveransen er regelen og verktøyene. Bullgården (bnr-193918239) er beviset.
Gren `hus-2011` fra 3fadbdf (YTELSE 1). Studio, 21.11.2026.

## Regelen i fem trinn (verktøyene)

| Trinn | Hva | Verktøy |
|---|---|---|
| 1 BILDE | Per fasade mot gate eller plass velges det panoramaet som er nyest, står mest vinkelrett og får med hele høyden. Valget gjøres ut fra fotavtrykket, ikke gata. Ett lesebilde (blikket midt i høyden) og ett kontrollbilde (vannrett) per fasade. | `verktoy/husark_bilde.py <id>` → `kilder/husark/skudd/<id>.json`, så `node verktoy/sv_hent.mjs kilder/husark/skudd/<id>.json rapport/hus/sv` |
| 2 HUSARK | Én fil per bygg, `kilder/husark/<id>.json`, fasade for fasade fra åpen lesing av bildet. Mål i meter langs fasaden (u fra venstre hjørne sett utenfra) og over husfoten (z). | `verktoy/husark_maal.py <id> <del> x,y …` (piksel → u, z), pluss rutenett på lesebildet |
| 3 FORRANG | Et godkjent ark (`godkjent.ja`) legges oppå som eget lag, etter rettelser og høyde. | `datalag.legg_paa_husark` (kalles i `datalag.alle()`) |
| 4 FORMER | Generelle former med mål, ikke Bullgården-kode (se under). | `src/07`, `verktoy/tak_enkel.py` |
| 5 KONTROLL | Ark foto \| modell fra samme ståsted per fasade, og regel 52. | `verktoy/husark_kontroll.py <id>` → `rapport/hus/ark/` (lokalt), `regler/52_husark_tegnet.py` |

## Husark-formatet (`kilder/husark/bnr-193918239.json`)

```
id, navn, format: 1
godkjent: {ja, av (Vegar/Fable), dato, gjelder}      laget legger bare på ark med ja
lest_av, kilder: [{del, fasade, pano, dato, adresse}], maalt_mot (hva målene er lest mot)
hus: {vegg, listverk, tak, takfot, mone, takform: {form, ende, gavl_til, andre_ende, usikker},
      sokkel: {h, type, farge, skygge}, baand: {z, h, farge}}
fasader: [{navn, vender, venstre: [x,y], hoyre: [x,y] (hjørnene sett utenfra), bilde, elementer: [...]}]
  element: {form: vindu|dor|aapning|port|trapp|ark, type, u, z (underkant over husfoten), b, h, farge?, merknad?, usikker?}
ikke_uttrykt: [{hva, hvorfor}]                       det modellen ikke kan tegne, med grunn
```
Usikre felt har `usikker` med grunn: halvvalm, dørterskelen og den tredje halvetasjeruta til høyre.
En port som står i naboens vegg, men hører til huset, får egen fasade med `eier`. Laget tar da ut naboens dør- og portelementer på samme sted.

## Hvor laget ligger

`datalag.alle()` = `legg_paa_husark(hoyden_styrer(legg_paa_rettelser(grunndata, rettelser)))`.
Ingen linjer i `data/rettelser.json` er endret. Kjedeverktøyene (`bygg_kjede.py`, `tak_enkel.py` …) leser grunndata pluss rettelser selv, så husarket havner aldri i rettelsene, og kjeden gir det samme som før.
Arket eier for bygget: vegg-, tak- og karmfarge, takfot, takform (tak2/gavl2/th regnes med `tak_enkel.tak_hus`), sokkel, bånd, alle vinduer/dører/åpninger/porter (`vind`), frontispiser og trapper.
Merkelappene sier det etterpå: `fasade_kilde: husark`, og `vegg_kilde`/`tak_kilde`/`farge_kilde` peker på arket med bildedatoer og hvem som godkjente. `fasade_tegning` og `fasade_rett` (kvartaltegningen og Street View 2010) er fjernet, og `husark.ikke_uttrykt` følger med til kartet.
Bygg uten husark: ingen endring. Kontrollert ved at 3D-passet tegner samme antall kall pluss ett, og at reglene ellers står som før (se Regler).

## Formene (generelle, med mål), med eksempel fra Bullgården

| Form | Data | Tegnes i |
|---|---|---|
| Buet åpning i vegg/sokkel (dør, luke, port), teglomramming, blad i egen farge, jernbånd | `vind` typ 1 (2 = port), bue 1, ant 8 (7 = uten omramming), farge = bladet | instansnettet (shader), 0 nye kall |
| Ark/frontispis som bryter taklinja: bredde, frontvegg over takfoten, gavlens reis, dybde inn i taket, gavltrekant i egen farge, list | `frontispiser: [{a, b, n, z0, vegg_h, reis, dyp, gavl}]` | sammenslått nett (vegg-, tak- og hvitt materiale) |
| Halvetasje/kneveggsrekke: lave liggende vinduer over bånd | vanlige `vind` med lav h (ant 3 = tospeils) | instansnettet |
| Bånd/gesims mellom etasjer | `baand: [{z, h, farge, ut}]` | sammenslått nett |
| Utvendig trapp med rekkverk | `trapper: [{x, y, n, b, h, dyp, trinn, farge, stein, rekkverk}]` | sammenslått nett (sokkelens stein, svart jern) |
| Port mellom/gjennom hus: tofløyet planker, gangdør i høyre fløy, rett overkant; eier kan være et annet bygg | `vind` typ 2, ant 9, farge | instansnettet |
| Sokkel: materiale, og høyde som følger terrengfallet | `sokkel {h, type: naturstein}`; grunnmuren fyller ned til bakken der gata faller (fantes) | som før |
| Vindustyper: krysspost (2 høye ruter nede, 2 lave oppe), tredelt med småruter øverst, ovalt gittervindu | ant 6, ant 7, typ 3 med b ≠ h + rutenett ant 44 | instansnettet |
| Halvvalm med mål, og form per ende | `tak_enkel.plan_kropp`: `k['halv']` (andel av mønehøyden gavlen går til) og `k['ende_former']`; uten feltene som før | tak2/gavl2 |
| Tofløyet fyllingsdør med overlys i kryssprosser | `vind` typ 1, ant 9, farge | instansnettet |

Kodene 6–9 var ubrukt i dataene (sjekket: alle 5 063 elementer), så ingen andre hus endrer seg. Oksøyet tegnes som før (b = h gir sirkel).

## Bullgården: målene og hva de er målt mot

Bredde: veggenes lengde i fotavtrykket (langside 19,8 m, gavl 10,0 m). Strålen fra kameraet gjennom pikselen er skåret med veggplanet og skalert til hjørnene; i gavlbildet ga hjørnene 10,6 m, så alt er ganget med 0,943.
Høyde: over husfoten, lest i gavlbildet v0 (23 m unna, lite fortegnet).
Mønet er Kartverkets DOM: 9,4 m, som før.
Langsidebildet v9 er vidvinkel 4,9 m fra veggen. Det holder for fagdelingen nede (vindusavstand 2,6 m målt, 7 vinduer jevnt), men ikke for høyder over 5 m. Der er høydene lest relativt til vindusraden.

- Takfot 5,7 m (før 6,8 fra DOM-tilpasningen med takhelning 0,37; fotoet viser takfoten ved overkant av gavlvinduene). Takhelning 0,53, halvvalm mot Voldportgaten med gavlen til 7,0 m, gavl mot naboen i sørenden.
- Langside: 7 krysspostvinduer 1,2 × 2,0 m fra 1,9 m. Bånd 4,02–4,24 m. Halvetasje 2 + 3 liggende ruter 1,1 × 0,6 m. Ark 6,6 m bred midt på (u 9,9), frontvegg 1,7 m, reis 1,95 m, tredelt vindu 2,6 × 1,4 m og ovalt gittervindu 0,85 × 0,55 m. Brun tofløyet dør med overlys ytterst til høyre, steintrapp i 5 trinn med jernrekkverk. Sokkel 1,15 m naturstein med tre buede åpninger i teglomramming (stor jerndør u 10,6, luker u 5,9 og 15,3).
- Gavl: 3 krysspost 1,25 × 1,95 m, 2 mindre 1,0 × 1,0 m over båndet.
- Port: grå plankeport 2,2 × 3,0 m med gangdør i høyre fløy, i enden av nabofløyen bnr-193868525 (u 20,25 langs naboens vegg). Naboens gamle buede port på samme sted er tatt ut.
- Farger: vegg lyseblå 206/216/228 (fotoet i sol 222/227/232, «mer lyseblå enn grå»; før 178/196/206 = sterk blå). Listverk 244/244/244. Tak 104/104/102: byens eksisterende takfarge, nærmest fotoprøven 111/105/98, og den koster ikke et nytt tegnekall. Sokkel 180/166/160 (eksisterende natursteinstone).

## Ark foto | modell

Lages med `python3 verktoy/husark_kontroll.py bnr-193918239` til `rapport/hus/ark/` (gitignorert, fordi det inneholder Street View-bilder) og er lagt ved saken. Modellbildene alene ligger i `rapport/hus/modell/`.
- `v0k`: gavlen, langsida skrått og porten (Voldportgaten). Viser halvvalmen, båndet, arken med ovalt vindu, halvetasjen og de tre buene i sokkelen.
- `v9k`: langsida mot Glomma, nært. Krysspostene, buene i teglomramming og arkens tredelte vindu. Googles posisjon ligger trolig 1–2 m feil her (veggen står nærmere i modellen).
- `d-port`: porten med gangdør. `d-sydende`: døra med overlys og trappa med jernrekkverk.

Avvik jeg ser selv:
- Nabofløyen med porten er rødbrun i modellen (bnr-193868525, 244/123/106) og okergul i fotoet. Det er naboens farge og hører ikke til denne saken. Rettes med samme regel når det huset får husark.
- Veggen leser blåere i modellens skyggetone enn i fotoet. Det er dommen til Fable/Vegar.
- Sokkelen er lysere og jevnere i fotoet.

## Hva som ikke lot seg uttrykke (står også i arket, `ikke_uttrykt`)

- **Trappa ned til kjellerdøra:** bakken er ett terrengnett uten hull. Døra står ned til gatenivå.
- **Lyktearmen over porten:** mindre enn det kartet viser. Gatelykter finnes heller ikke ellers.
- **Hvit renne og nedløp:** finnes ikke på noe hus i modellen.
- **Fyllingene i dørbladet og profilene i gavltrekanten:** tegnes som flate (midtlinje og én list).

## Ytelse (minien, Intel UHD 630, `PW_GPU=1`, `verktoy/ytelse_maal.mjs`, 4096×1854, 3 runder vekselvis før/etter, VARIG=8)

| | før (3fadbdf) | etter | krav |
|---|---|---|---|
| bildetid i bevegelse (dra, median av rundemedianene) | 94,0 ms | 92,7 ms | ≤ 98,7 ms (×1,05) |
| 3D-pass + alt (pass, r) | 158,8 ms | 154,8 ms | |
| tegnekall i 3D-passet | 421 | 422 | ≤ +2 |

Første forsøk ga +6 kall, fordi hver ny farge er et nytt materiale (vegg, tak, sokkel, to hvite). Nå er det bare veggen som har egen farge, fordi lyseblå ikke finnes i byen. Hvitt (bånd, gavl, list) er ett materiale og svart jern er ett.
Felle for neste hus: velg en eksisterende farge når den ligger nær fotoet, ellers koster hver husark 1–2 kall per ny farge.

## Regler

- 52 (ny) er grønn: alle 26 elementer, farger, sokkel, bånd og takform er tegnet.
- 41 og 44 rettet for husark-tilfellene: porten i naboens vegg, og vinduer i frontispis eller gavlvegg under taket.
- 48 er grønn.
- 04 har 5 brudd mot 4 før. Det nye er gavlens venstre vindu, som står 0,57 m fra en knekk på 2° i fotavtrykket (FKB). Det ekte hjørnet er 1,4 m unna, slik bildet viser, så vinduet blir stående.
- 14 og 17 er røde som før.
- 39 kan ikke kjøres i kopien: ortofotoflisene mangler (lokale kilder).

## Hva ett hus til koster

Med verktøyene på plass: bilde og henting ca. 2 min, lesing og måling 20–30 min, ark 10 min, bygg, kontrollark og regel 52 ca. 5 min.
Ca. 45 min og 150–250 k tokens per hus, pluss Fables kontroll og Vegars dom.
Nye former (som denne saken) koster mer. Hus som bare trenger formene som finnes nå, koster det over.

Street View: Googles vilkår for denne bruken er ikke lest (åpent punkt hos Fable/Vegar). Bildene og arkene ligger bare lokalt og publiseres ikke.
