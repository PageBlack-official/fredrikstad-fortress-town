# SOT HUS 4: 14 husark, bare data (PAG-1740)

Gren `hus4` fra hus-2011 (bf1a5c4), worktree `~/sot-maskin/hus4`. Studio, 22.11.2026. Ingen kode er endret, og ingenting er pushet. PAG-1738 fletter.

**Utvalget.** Hus nr. 16–30 der alle gatefasader er brukbare i `rapport/hus2/kalkyle.csv`, minus Arnesgården (bnr-193867545), som har husark i hus-2011. Det blir 14 hus. Nr. 1–15 er PAG-1739 (hus3).

**Kildene.** Kilderekkefølgen er Fables fra PAG-1737 (22:50):
1. Fredning: ingen av de 14 er blant de militære objektene.
2. SEFRAK: alle 760 postene for Gamlebyen er hentet fra api.ra.no (`kilder/arkiv/sefrak-gamlebyen-22112026.json`). Hvert hus har sin post i `kilder/arkiv/<bnr>/sefrak.json`, og den er sitert i arket.
3. Gamle foto: ikke brukt i denne kjøringen.
4. Street View mai 2024 (apr. 2024, aug. 2010).

Kilde per felt står i `felt_kilder`. Det som ikke er lest, står i `ukjent`.

**Godkjenning.** Alle arkene har `godkjent.ja: false`. Denne saken lager ikke ark foto | modell, så laget tegner ingenting før mottakskontrollen har godkjent arkene.

## Husene

Tidene er fra maskinklokka (commit-tid). Hus som ble skrevet sammen, har samme tid.

| # | bnr | hus | commit | tid | lest | ukjent |
|---|---|---|---|---|---|---|
| 1 | bnr-193868207 | Gamlebyen Hotell, Voldportgt. 72 | 9558fc5 | 00:02–00:10 (8 min, inkl. oppsett) | langside 10 åpninger, gavl 2, takfot 6,0 / 3,3 (mansard), sokkel | møne, takfarge i sol, SV-veggen (bak gjerde), mansarden og takvinduet uttrykkes ikke |
| 2 | bnr-193972314 | Feiergården, uthus mot Smedjegata | 228c490 | 2 min | rød plankevegg (før hvit, dømt kilde), port, takfot 2,4 | møne, takform |
| 3 | bnr-193972187 | Voldportgt. 72A | 4a37fca | med hus 2 | hvit pussgavl, 2 dører, 2 rundbuede vinduer | takfot, møne |
| 4 | bnr-193868002 | Færgeportgt. 83 | 4b93551, 7d1c25f | 1 min | okergul (før oransje), takfot 3,5 (før 4,5), 6 + 4 åpninger | møne, takform (SEFRAK: mansard), u 0–4 mot Rådhusgata |
| 5 | bnr-193972136 | uthus, Kirkegt. 29A | b990cf2, 1fc7d9f | 1 min | **USETT**: en teglmur som mangler i modellen står foran | alle felt |
| 6 | bnr-193867928 | Voldportgt. 75 mot Torsnesveien | ffb40ce | 1,5 min | 8 vinduer oppe, 5 butikkvinduer, 2 dører, bånd, takfot 8,4 (før 7,9); Vegars veggfarge står | møne, langsida mot Voldportgata (2019-panoramaet er borte) |
| 7 | bnr-193870236 | Voldgt. 3 | dcdf437 | 1 min | grågrønn, 9 vinduer og dør, takfot 7,0 (før 6,5) | møne, u 0–3, frontispisen |
| 8 | bnr-193870252 | Tøyhusgt. 45 | 577a9ee | 1 min | 11 åpninger på tre vegger, sokkel 1,9, takfot 5,6 | møne, takform (SEFRAK: helvalm), dører, frontispisen |
| 9 | bnr-193972438 | uthus, Kasernegt. 50 | 0c1298b | 0,5 min | grå panel (før hvit, dømt kilde), ingen åpninger, takfot 6,7 (før 5,5) | møne/takform (pult, høy side 8,5–9,1) |
| 10 | bnr-193971873 | uthus, Toldbodgt. 36B | b48cd62 | med hus 9 | **USETT**: gjerde og tre foran | alle felt |
| 11 | bnr-23730278 | garasje, General Ohmes vei 28 | e570d4d | 0,5 min | leddport, takfot 2,43, møne 3,17, valmtak (før saltak) | fotavtrykkets bredde (3,4 mot 4,2 m) |
| 12 | pb-40 | lite hus ved Provianthuset | 8682584 | med hus 11 | **USETT**: stedet er tomt i 2010-bildet | alle felt |
| 13 | bnr-13418268 | garasjerekka bak Ferjestedsveien | cc89627 | 1 min | bare midtpartiet: 2 åpne garasjer, vindu, vegg 5,5–5,8 (før 3,7) | resten av rekka, tak |
| 14 | bnr-193820387 | garasje ved Strandpromenaden | 7cdec80 | med hus 13 | **USETT**: hekk og gjerde i alle tre bildene | alle felt |

## Funn som gjelder flere enn ett hus

1. **Kalkylen er optimistisk for hus utenfor kvartalene.** 4 av 14 er usette, og 1 er bare delvis sett. Hindrene er ikke i modellen:
   - en teglmur ved Kirkegt. 28–29;
   - gjerder og hekker ved Toldbodgt. 36 og Strandpromenaden;
   - gatehusene i Ferjestedsveien 13–18 og Ridehusgt. 7.

   Kontrollert: ingen bygg og ingen gjerder i modellen ligger i siktlinjene. `husark_bilde.py` kan bare se hindre som finnes i modellen.
2. **Et panorama kan forsvinne.** v4 for bnr-193867928 (apr. 2019, CIHM0ogKEICAgIDqve3pjAE) gir nå «Ingen Street View-bilder er tilgjengelige her». Skuddet hadde ingen alternativer.
3. **`legg_paa_husark` setter `arker = []`.** bnr-193870252 og bnr-193868002 har tre takarker hver i modellen, og de forsvinner når arket godkjennes. Frontispiser og arker må måles inn før de arkene godkjennes. Det er en kodesak for PAG-1738, ikke for denne saken.
4. **Vindusbreddene vokser med avstanden** i skrå bilder (Voldgt. 3, Tøyhusgt. 45, Færgeportgt. 83). Veggplanet i modellen ligger da litt feil i forhold til Googles posisjon. Breddene er satt fra de nærmeste vinduene og merket. Plassering (u) og underkant (z) er målt per vindu.
5. **SEFRAK og fotoet er uenige** om kledningen på Feiergården: SEFRAK sier puss, fotoet viser tre. Etter regelen vinner fotoet på farge og overflate. Takformen (mansard, helvalm, pult) står urørt der fotoet ikke avgjør den.

## Verktøy

Hjelpeskriptene ligger utenfor repoet, i `~/sot-maskin/hus4-verktoy/`:
- `rut.py` tegner fasadens hjørner og et meterrutenett inn i lesebildet. Med det ser man om skuddet treffer riktig vegg før man måler.
- `boks.py` gir u, b, z og h for en pikselboks.
- `skriv.py` fyller kilder, hjørner og SEFRAK-teksten fra skudd- og arkivfilene.

Lesebildene ligger i `rapport/hus/sv/` (gitignorert), med kameraene i `hent-hus4.json`.
