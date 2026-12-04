# SOT HUS 10: 15 husark, bare data (PAG-1746)

Gren `hus10` fra hus-2011 (cc39f8b), worktree `~/sot-maskin/hus10`. Studio, 22.11.2026. Ingen kode er endret og ingenting er pushet; PAG-1738 fletter. Alle ark har `godkjent.ja: false`.

## Dørene som er prøvd for hvert hus
1. **Street View, alle år.** Skuddene er hentet fra tidsmaskinen `kilder/gate/sv_tid.json` pluss lageret, til sammen 6 067 panoramaer fra 2010–2024. For hver fasade ble tre panoramaer valgt: det nyeste (rangeringen i `husark_bilde.py`), det mest vinkelrette fra alle år og det beste med løv av (nov.–apr.).
   - Der modellens hindre (tre, bil) stoppet alt, ble det valgt på nytt uten hindrene, så bildet avgjør.
   - I tillegg er kalkylens egne valg hentet (`rapport/hus2/kalkyle.json`, `idag` og `noen`).
   - 88 lesebilder er hentet, og ingen er tomme. Bildene ligger i `rapport/hus/sv/` (gitignorert), kameraene i `hent-0.json`.
2. **Ortofoto 2024** (kommunen, 0,125 m/px): utsnitt på 50 × 50 m med omrisset, og nærutsnitt for takformen.
3. **DOM/DTM** (`rapport/hoyder/hoyder.json`): står i arket under dokumentasjon.
4. **SEFRAK** (api.ra.no, 760 poster): én fil per hus i `kilder/arkiv/<bnr>/sefrak.json`. I tillegg er Askeladden (innen 25 m), lokalhistoriewiki og kvartaltegningens rader (modellens `fasade_tegning`) sjekket.
5. **Gamle foto:** api.nb.no på gatenavn og husnavn gav 19 postkort/foto av gatene. Ingen viser et av de 15 husene så sikkert at det er brukt. DigitaltMuseum (api.dimu.org) svarer 302 uten nøkkel.
6. **Vegars Dropbox:** 642 bilder i GamlebyenFolkefest, Visit Fredrikstad & Hvaler, Flytte til gamlebyen og Galleri Gamlebyen er sjekket.
   - Filene er «online only» (0 byte) og lar seg ikke lese fra maskinen.
   - Ingen av de lesbare har GPS.
   - Filnavnsøket fant bare logoen til Therese M.
7. **Skråfoto** finnes ikke i maskinen.

Dørene og hva de gav står per hus i `kilder/arkiv/<bnr>/dorer.json`. Panoramaene som er prøvd, med hva som ses i hvert, står i `kilder/arkiv/<bnr>/street-view.json` og i arkets `kilder`.

## Husene
Tidene er maskinklokka ved commit. Felles oppsett tok 02:46–02:54: skudd over alle år, henting, ortofoto, dossier, NB og Dropbox.

| # | bnr | hus | tid | kilder som ga fasadedata | ukjent / usett |
|---|---|---|---|---|---|
| 1 | bnr-193868312 | uthus i Rosinggården, Torvgt. 61 | 02:54–02:57 | ingen (**USETT**) | alle felt: plankegjerde, teglmur og nabohus i 4 panoramaer (2019–2024); SEFRAK pulttak 7,2 × 3,0 m mot modellens 15 × 9 m |
| 2 | bnr-193867936 | Rådhusgt. 16 (gult murhus på hjørnet) | 02:57–02:59 (+ retting 03:04) | SV v5 mai 2024 (gavl), v5b nov. 2020 (farge), v6k2 apr. 2010 (langside) | langsida u 20–29,5, døra; **omrisset tar med teglhuset ved siden av** |
| 3 | bnr-193868029 | Færgeportgt. 85 | 02:59–03:00 | SV v0c nov. 2020, v6b jul. 2017, v0 mai 2024 | tilbygget på gavlsida, porten |
| 4 | bnr-193971334 | uthus I, Rådhusgt. 18 | 03:00–03:02 | SV v8k nov. 2020, v8c nov. 2018 (mansardprofil) | gavlen mot SV (sett, ikke målt), møne |
| 5 | bnr-193867863 | Torvgt. 64 | 03:02–03:03 | SV v7 nov. 2020, v7k2 apr. 2010 | u 21–30 av langsida (ingen panorama i noe år), takform (helvalm/halvvalm i SEFRAK; ortofoto i slagskygge) |
| 6 | bnr-193867618 | Torvgt. 57 mot Toldbodgata | 03:03–03:05 | SV v3b apr. 2010 (rett forfra fra plassen ved Mellomporten), v3k nov. 2020, v2k nov. 2020 (halvvalm) | veggen mot gården (v1), gavlen ikke målt, arken på taket ikke målt |
| 7 | bnr-193868282 | Rosinggården, Kirkegt. 29 A | 03:05–03:07 | SV v7 og v8 mai 2024, v8c nov. 2020 | veggene mot gården: bak teglmuren i alle år |
| 8 | bnr-13414904 | Torvgt. 61 mot Torvet | 03:07–03:09 | SV v5b aug. 2010, v5 mai 2024 (farge), v4b aug. 2010 (gavl, mansard), v3b okt. 2019 | veggen mot gården bak plankegjerde; 3 arker sett, ikke målt; høydene på gavlen satt lik fronten |
| 9 | bnr-193868096 | Færgeportgt. 81 | 03:09–03:10 | SV v1b apr. 2010, v1 mai 2024 | gavlen mot gården (gjerde og tre), høyden på butikkvinduene (markiser), takform (helvalm i SEFRAK) |
| 10 | bnr-193867359 | Smedjegt. 86 / Kirkegt. 33 | 03:10–03:11 | SV v3 mai 2024, v2k okt. 2019, v1b nov. 2020 | veggene mot gården; **hovedhus og rødt uthus i samme omriss** |
| 11 | bnr-193868142 | Prestegården, Kirkegt. 32 | 03:11–03:12 | SV v2 mai 2024, v3b apr. 2010 | møne, veggene mot gården |
| 12 | bnr-193867901 | Voldgt. 9 | 03:12–03:13 | SV v1b okt. 2019 (Vegars farger 06.11 står) | takform (pulttak i SEFRAK), veggene mot NV |
| 13 | bnr-193868525 | Voldportgt. 69 A | 03:13–03:15 | SV v1k2 okt. 2018, v1b aug. 2010, v1k mai 2024 | seks vegger mot gården (ingen panorama), venstre ende bare skrått, takform |
| 14 | bnr-6251331 | Rådhusgt. 21 | 03:15 | SV v1 mai 2024, v1c nov. 2018 | bakgården (v5 bare 71° skrått), takform (pulttak i SEFRAK) |
| 15 | bnr-193867944 | Therese M, Voldportgt. 73 | 03:15–03:16 | PAG-1653 (rett-944-therese.json, godkjent), SV v7b sep. 2018 | langsida mot Rådhusgata: sett i 5 panoramaer, men bare skrått/nær; ikke målt |

Rettinger etter de 15: hus 3 (v6k-teksten) og hus 9 (takformen mot ortofotoet), 03:17.

## Takform (kilden, ikke modellen)
- **Stemmer med modellen:** Rosinggården (helvalm) og Smedjegt. 86 (saltak).
- **Kilden er en annen form enn modellens.** Bildet bekrefter SEFRAK på fem hus:
  - Rådhusgt. 18: mansard; gavlprofil i v8c.
  - Torvgt. 57: halvvalm; v2k.
  - Torvgt. 61: mansard; v4b.
  - Prestegården: helvalm; takfot mot begge gater.
  - Therese M: helvalm; valm på hjørnet.
- **Ikke avgjort:** Torvgt. 64, Færgeportgt. 81, Voldgt. 9, Voldportgt. 69 A og Rådhusgt. 21. Fra gata ses bare én takflate, og ortofotoet viser ikke endene.

`hus.takform` er ikke satt i noe ark; formatet eies av PAG-1738. Husene med annen form står i `ikke_uttrykt`, og de må få takformen satt før godkjenning.

## Funn som gjelder flere hus
1. **Et ark som leser én fasade, sletter modellens elementer på resten av den veggen.** `behold_ulest` beholder bare elementer som står mer enn 0,6 m fra en lest fasade, og fasaden er hele veggen. Der bare en del av veggen er sett (hus 2, 5), står modellens elementer for resten i arket, merket «modellens element, ikke lest».
2. **To omriss slår sammen flere hus:** bnr-193867936 (gult murhus og rødt teglhus, 30,5 m mot SEFRAKs 12,4) og bnr-193867359 (grått hovedhus og rødt uthus). Arket har én veggfarge, så omrisset må deles før godkjenning.
3. **Googles posisjon kan ligge 1–1,5 m feil langs veggen** (Therese M, Voldportgt. 69 A, Smedjegt. 86). Når et element står i to bilder, er u flyttet etter det.
4. **Usett ark uten fasader krasjer i `legg_paa_husark`** (`min()` på tom liste i `behold_ulest`). Gjelder bnr-193868312 her og de usette arkene i HUS 4. Arket er ikke godkjent, så det skader ingenting nå; kodesak for PAG-1738.
5. **Alle år gir mer enn nyeste år.** Torvgt. 57 er bare lesbar rett forfra fra plassen ved Mellomporten i april 2010. Torvgt. 61, Færgeportgt. 81 og Voldgt. 9 er best i 2010 og 2019. Rådhusgt. 21 var hvitgrå i 2010 og er gul i dag, så fargen er tatt fra 2024.

## Verktøy (utenfor repoet, `~/sot-maskin/hus10-verktoy/`)
- `skudd_alle.py`: skudd over alle år (nyeste, mest vinkelrett og løv av), med reserve uten modellens hindre.
- `kalk_skudd.py`: kalkylens panoramaer som ekstra skudd.
- `rut.py` og `boks.py`: hus4-verktøyene, rettet til hus10.
- `farge.py`.
- `orto.py` og `orto_naer.py`: ortofoto med omriss.
- `modell_el.py`: modellens elementer på en fasade i arkets u/z.
- `skriv.py`: spec → husark + arkiv.
- `felles-dorer.json`.
