# PAG-1758 Provianthuset og kanonplattformen etter Vegars foto 22.11 (bnr-193870317)

Fasit: Vegars fire foto (`kilder/arkiv/bnr-193870317/`). Mål og høyder fra Kartverkets DOM/DTM og ortofoto 2024.

## Hva som var feil
- **Omrisset sluttet ikke i gavlen.** Kommunekartets omriss (rettelse 29.10) tok med plattformen som et hull i huset. Veggene ble tegnet rundt plattformen og taket over den, og huset så 18 m for langt ut. I tillegg sto pb-1 («Brannbatteriet») som et eget hus med tak og vinduer oppå plattformen.
- **Huset sto ca. 1 m for høyt** på denne enden. Gatefoten var 1,65, gårdsplassen ligger på 0,6. Mønet var ca. 15 (DOM 13,0).

## Rettet
- Huset slutter i gavlen (rettelse `p`/`ph`, FKB-omrisset minus hullet). pb-1 er skjult, men id-en står (regel 14/20).
- Husark: husfot 0,6, takfot 5,9, saltak med møne 12,4 over foten (DOM). Åpningene på langsida er flyttet +1,05 m, så de står som før mot gårdsplassen.
- **Gavlen** (ny fasade i arket): gul tegl med murstein over hele gavlen, bredt rødt teglbånd over natursteinssokkelen, to gjenmurte vinduer, 1674 og kronet monogram i jernankre, tre sprossevinduer (det største øverst), mørk vindskie og en liten buet luke i sokkelen. Lest i fotoet med homografi; høydene over takfoten er skalert til mønet fra DOM. Plassene er usikre ±0,5 m.
- **Plattformen** (`hus.plattform`): dekket ligger på 1,95, løftet over terrengnettet (2,1). Langs sørvestkanten er det en senket stripe med tre kanoner på planker. Plassen er fra ortofoto 2024, og løpene peker mot elva (318,5°). Brystningen er grå naturstein med pilarer hver ca. 2,6 m og kjetting mellom, med åpning mot stien. Rød benk ved gavlen.
- **Kanonen** (ny form `bygKanon`): svart, avsmalnende løp med kule bak, rødmalt lavett med to vanger ned til bakken og tverrstykker, massive hjul med gule kanter og nav, og planker under.
- Muren langs elva (`murer[5]`) er delt rundt plattformen. Den gikk som en lys mur oppå plattformkanten.

## Nye former (i husets sammenslåtte nett)
- `fasadefelt`/`tegn` (datalag.husark_veggfelt): flater i fasadens plan uten overlapp, 3,5 cm ut. De har murstein fra PAG-1756 der arket sier `monster: tegl`. Tøihusets pussede felt (`felt` med `u`/`b`) går sin egen vei (`datalag.er_fasadefelt`).
- `bygPlattform`, `bygKanon` (src/07).
- Regel 52 kontrollerer felt, tegn, plattform og kanoner.

## Kontroll
- Regel 52 er grønn (9 ark) og regel 48 er grønn. Kartet laster uten JS-feil.
- Bildetid ved dra (3 runder, 4096×1854) mot /rask cfeb86a: før 20,4 / 20,2 / 20,4 ms, etter 20,6 / 20,7 / 20,5 ms, ×1,01. Tegnekall 419 → 420. Se `ytelse-dra.json` og `ytelse-pass.json`.
- fargediff mot /rask cfeb86a: 0 endret, 0 grå. Bare nye flater på Provianthuset og plattformen.
- Flettet med Tøihuset (cfeb86a, PAG-1756), så /rask får begge.

## Ark
- `ark-1-gavl-fra-vollen.jpg`: Vegars foto | modellen fra samme ståsted | samme bilde med trærne.
  - Ståstedet er regnet ut av gavlhjørnene og mønet i fotoet: (-201,1; -164,5), øye 4,8 m, retning 352°.
  - Modellens trær 775, 1153, 1169, 1196, 1226 og 1390 står ikke i fotoet og skjuler plattformen. De er tatt ut av det midterste bildet, ikke av kartet.
- `ark-2-kanonene.jpg`: Vegars to kanonfoto | kanon 2 på plattformen.
- `ark-4-ovenfra.jpg`: plattformen og gavlen ovenfra.
- SV-standpunktet fra 21.11 (c8, aug. 2010) ligger lokalt i `rapport/hus2/ark/bnr-193870317-ark-3-sv-c8.jpg` (Street View, committes ikke):
  - naturstein og svarte buede dører i rød teglbue;
  - vann over gårdsplassen: ikke i kontrollbildet med blikket 8,5° ned;
  - vannrett står kontrollkameraet under gårdsplassen (kjent feil i gatekameraet).

## Ikke uttrykt / åpne funn
- Monogrammet er tegnet slik fotoet viser det (C rundt en 5). At det er Christian 5., er gjettet og ikke sjekket i RA-dokumentet.
- Trærne mellom vollen og plattformen (se over) må vurderes mot fotoet, og det samme gjelder den svarte boden til høyre i fotoet (oransje i modellen). Begge er utenfor denne saken.
- Gavlen mot nordøst, de små ankerjernene, lyktestolpen.

## Retting etter Fables mottakskontroll 22.11 15:35 (punkt 1 og 2)
- **Brystningen** var en sammenhengende mur 0,7 m over dekket med pilarer til 1,1 m. Fra vollen så den ut som en mur på ca. 2 m. Målt i Vegars foto mot kanonhjulet (1,0 m) ved den nærmeste pilaren:
  - muren mot vollen (sørøst) ligger i dekkets høyde (0,08 over);
  - pilarene står 0,65 m over muren og er 0,45 m brede;
  - kjettingen henger ca. 0,12 m mellom pilarene;
  - muren mot vannet står 0,55 m over dekket, og muren langs kanonene 0,3 m (0,65 over den senkede stripa).
  Fargen er gråbrun naturstein (138/130/116), ikke lys grå. Pilarene står nå på muren (`kanter[].h`, `pilar.h` over murtoppen, `heng`).
- **Gavlfargene** er målt i fotoet (median i solsida), hvitbalansert mot natursteinsveggen i skygge (R ×0,92, B ×1,16):
  - tegl 230/200/148 → 208/188/154 (rå 219/182/130);
  - båndet 180/106/86 → 208/176/144 (rå 227/178/125), bare litt rødere;
  - de gjenmurte vinduene 200/132/104 → 206/180/150.
  I modellbildet fra samme ståsted leses gavlen 213/186/137 og båndet 215/172/127, altså innenfor ca. 10 av fotoets piksler.
- Kanonene står som før.

### Kontroll (retting)
- Regel 52 og 48 er grønne. Lastetesten (vakt a) gir `lastet: true` uten feil.
- fargediff mot live /rask 3696e77: 0 endret, 0 grå (348 hus).
- Ytelse ved dra mot /rask 3696e77 (3 runder): 20,3/20,7/20,4 → 20,6/20,6/20,6 ms (×1,005). Tegnekall 419 → 419. Se `ytelse-dra-retting.json`.
- Arkene 1, 2 og 4 er laget på nytt fra samme ståsted.
