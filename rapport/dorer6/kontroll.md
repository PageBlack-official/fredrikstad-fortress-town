# DØRER 6 (PAG-1975): 15 hus med én gatefasade usett i dag

Grunnlag: vinduer-2411 = rask-samlet dd97cbbc. Utvalg: `utvalg.csv` (75 hus, nr. 1–15 i denne runden, nr. 16–30 i neste).

**Utvalgsregelen:** `rapport/hus2/kalkyle.csv` kol. 8 = n−1/n, `godkjent.ja` ikke true, og id-en ikke nevnt i filnavn eller .md under rapport/{tegnusett3, godkjenn-g1, geometri1, geometri2, kontroll2010, dorer3, dorer4, dorer5}. Det gir 75 hus. Sortering: «dokumentert og kontrollert» først, deretter flest gatefasader, deretter id. Infanterikasernen er satt sist (særhus).

**Metode:** fem løp med tre hus hver, 19:36–19:58 (`date`).
- Per ulest vegg ble alle panoramaene innen 60 m og ≤ 80° listet, for alle år (`dorer6.py`).
- Der det var 0 panoramaer, ble søket utvidet til 200 m og 88° (`dorer6-vid.json`).
- 62 skudd mot de uleste veggene og 32 vannrette kontrollbilder av de leste fasadene ble hentet.
- Skråfoto 2024 N/E/S/W finnes for alle 15 husene (44 nye).
- I tillegg: ortofoto, DOM/DTM, SEFRAK, Askeladden (0 treff), Matrikkel, kvartaltegning, Vegars 22 bilder og Dropbox-indeksen.

Detaljer per vegg står i `dorer-<id>.json`, og løpenes rapporter i `lop-A..E.md`. Arkene foto | modell ligger lokalt i `ark/` (40 ark, ikke committet).

## Resultat: 0 av 15 godkjent

| nr | hus | ulest vegg | utfall | godkjent | grunn |
|---|---|---|---|---|---|
| 1 | bnr-13415897 Cicignongata 7 | S 188° 3,9 m | **lest** (skråfoto 2024 mot N: okerpanel, hvit dør med glassfelt, ± 0,4 m) | nei | geometri: glassverandaene (S og NØ) og en lav SV-del med takfot ca. 3,0 mot arkets 4,8 trenger deler[] |
| 2 | bnr-193867952 Voldgt. 11 | NØ 29° 5,9 m | usett (gårdsvegg i slagskygge i skråfoto, ingen panorama ser den) | nei | geometri: SV-fasaden står i pb-59, vinkelhus med valmet ytterhjørne, takformen mangler |
| 3 | bnr-193868037 Marketenteriet | NØ 47° 8,5 m | usett (0 panoramaer innen 200 m, gavlen i skygge i skråfotoet) | nei | geometri: tverrgavl midt på begge langsidene i et halvvalmet tak. De sette fasadene stemmer i rekkefølge, men tak og vegg tegnes mettet oransje |
| 4 | bnr-193868053 Undervisningsbrakka | SØ 125° 19,1 m | **lest** u 0–15,0 (aug. 2010 fra plassen, 41,5 m, rett på; skråfoto 2024 W/N: samme rekke). Fem vinduer, to dører, høyder ± 0,3 m | nei | geometri: det lavere tilbygget i NØ (u 15,0–19,1) ligger i samme omriss |
| 5 | bnr-193869580 Ravelinvakten | NØ 38° 5,6 m | usett (nærmeste panorama 128 m over vollgraven viser bare vollen, veggen i slagskygge i skråfotoet) | nei | geometri: sammensatt omriss (hovedkropp med helvalm + to lave tilbygg). Arket stopper byggingen uten hus.takform |
| 6 | bnr-193870198 Laboratoriet | S 164° 25,6 m | **lest** (skråfoto 2024 mot N i sol: seks vinduer, u ± 0,3, høyder ± 0,5) | nei | vegg- og takfarge stemmer ikke med fotoet, halvvalm mot gavl i kartet, V-gavlen 254° er ikke lest. Godkjent i kopi blir 44 og 52 røde |
| 7 | bnr-193870333 Kruttårnet | V 289° 11,1 m | usett (brukerbildet viser bare kanten, slagskygge under trær i skråfoto mot E) | nei | ingen lest fasade i arket. N-veggen ses rett på i aug. 2010 og kan måles senere. Pyramidetaket er bekreftet |
| 8 | bnr-193820557 Cicignongata 8, garasjen | N 2° 4,1 m | usett (bak den hvite veggen til bnr-13415900 i alle år, dyp skygge i skråfoto mot S) | nei | geometri: omrisset er 6,6 × 5,4 m mot SEFRAKs 6,5 × 3,5, og DOM viser bakkehøyde i den vestligste ca. 1 m |
| 9 | bnr-193820832 uthuset i Cicignongata 7 | N 6° 4,9 m | delvis (skråfoto mot S, ovenfra i skygge: hvit glassdør i to fløyer, ± 0,5 m) | nei | nærmest godkjenning: S-gavlen er lest i skråfoto mot N, V-langsida er usett, og 44/48/52 er OK godkjent i kopi. Men veggen leses lys beige i sol mot laks i modellen, og nedre halvdel av Ø-langsida står bak plankegjerdet i alle år |
| 10 | bnr-193867359 Smedjegata 86 | NV 305° 12,0 m | usett (pb-71 sperrer 48 av 50 panoramaer, veggen i skygge bak et tre i skråfotoet) | nei | geometri: fasaden «langside uthus» står på pb-71 etter delingen og må flyttes |
| 11 | bnr-193867715 Kasernegaten 55 | S 199° 15,2 m | **kalkylen tok feil:** fri i 16 panoramaer 2010–2024 og allerede lest som v4 | nei | geometri: taket over L-omrisset stikker opp mot Voldgaten, 4 + 4 takvinduer mangler, og det avskårne hjørnet er 2,3 m mot 3,6 i omrisset. Veggen tegnes 198/146/121 mot fotoets 161/140/119 |
| 12 | bnr-193867847 Kasernegaten 51 | NV 294° 10,8 m | delvis (øvre del over plankeveggen pb-67~1, to vinduer høyt i gavlen, mai 2024 + skråfoto mot E). Ikke målt | nei | geometri: fløya mot S med eget tak. Gatefasaden kan ikke kontrolleres, fordi kameraet på 5 m ikke treffer utsnittet |
| 13 | bnr-193867936 Rådhusgata 16 | SØ 125° 5,7 m | usett (Torvgata 64 står foran i alle år, skygge i skråfoto mot W) | nei | geometri: teglhusets fasade (u 0–14,75) skal til pb-70. Halvvalm på SV-gavlen (foto, skråfoto og DOM mot SEFRAKs saltak) trenger gavl_til |
| 14 | bnr-193867987 Raadhusgaten 18 | N 12° 3,4 m | usett (alle 108 panoramaer sperret av nabohus, skråfoto mot S viser bare toppen) | nei | geometri: åpent hjørne under 2. etg., takarken med tre vinduer mangler. Veggen tegnes 225/176/88 mot fotoets 230/209/175 |
| 15 | bnr-193868029 Færgeportgata 85 | NØ 24° 3,6 m | **sett rett på i fem år (2010–2024, 9–10 m), men det er gavlen til nabouthuset bnr-193868665** (SEFRAK -223) | nei | geometri: omrisset stikker 1,4–2 m inn i uthusgavlen, og porten «85» står utenfor hjørnet. Taket tegnes oransjerødt mot gråbrunt |

## Dører som ga noe nytt
- **Skråfoto 2024:**
  - Laboratoriets S-vegg (mot N)
  - S-trinnet i Cicignongata 7 og begge gavlene på uthuset (mot N og S)
  - Gavlvinduene på Kasernegaten 51 (mot E)
  - Halvvalmen på Rådhusgata 16
  - Takkroppene på Ravelinvakten
- **Street View aug. 2010** fra plassen ved Artillerigården: Undervisningsbrakkas SØ-langside rett på.
- **Brukerbildet CIHM0ogKEICAgICMirChXg** (nå aug. 2010): Kruttårnets N-vegg rett på.
- **Kontrollen av kalkylen:**
  - Kasernegaten 55 S er ikke usett.
  - Færgeportgata 85 NØ er nabouthuset.
- **Ga ingenting:** Askeladden (0), Vegars bilder (ingen av de 15) og Dropbox-indeksen (ingen treff).

## GEOMETRI (samlet til en senere runde)
- bnr-13415897: glassverandaer S/NØ, lav SV-del (takfot ca. 3,0)
- bnr-193867952: pb-59-fasaden, valmet ytterhjørne (deler[]), takform
- bnr-193868037: tverrgavler i halvvalmet tak
- bnr-193868053: lavere tilbygg i NØ (u 15,0–19,1)
- bnr-193869580: sammensatt omriss, hus.takform
- bnr-193820557: omrisset mot SEFRAK, DOM bakkehøyde i vest
- bnr-193867359: fasaden «langside uthus» til pb-71
- bnr-193867715: taket over L-en, nordenden mot nabotaket, avskåret hjørne
- bnr-193867847: S-fløya
- bnr-193867936: teglhusets fasade til pb-70, halvvalm med gavl_til
- bnr-193867987: åpent hjørne, takark
- bnr-193868029: grensa mot bnr-193868665, porten «85»

## Funn i verktøyet
- `dorer6.py` (og dorer3–5.py) teller ikke husets eget omriss som hinder i `fri_n`. Panoramaer kalt «frie» kan se gjennom huset selv: alle 23 for Voldgt. 11 NØ, og S-trinnet i Cicignongata 7.
- CIABIhCRKg9_GonMFFqvhYpb6sPK (jul. 2025) er fortsatt svart, og CIHM0ogKEICAgICMirChugE er fortsatt borte. Ingen av dem står i sv_borte.json (ikke lagt inn i denne saken).
