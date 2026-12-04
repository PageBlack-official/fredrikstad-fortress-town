# GEOMETRI 3, løp B (Cicignongata 7, uthuset, Cicignongata 8-garasjen)

`date`: start 21:46, slutt 22:29. Husene ble lest om hverandre, så det finnes ikke minutter per hus. Omtrent: Cicignongata 7 21:46–22:00, uthuset 22:00–22:12, garasjen 22:12–22:28.

## bnr-13415897 Cicignongata 7: geometri rettet, ikke godkjent
- **DOM 2015 (B/domkart.py, profiler):** taket er et kryss.
  - Tverrgavlen har møne N–S ved x ≈ −416 (8,0–8,2), med gavl mot S over glassverandaen og mot N (frontispisen på langside_n, gavlspiss 8,13 i v2).
  - Østfløya har møne Ø–V ved y ≈ 401,5 (7,8–7,9) og gavl mot Ø (gavl_o).
  - V-fløya har et flatt toppbånd 6,3–6,5. Takfoten mot S-trinnet er 3,0, mot N ca. 4,8.
  - SV-delen er et jevnt pulttak mot V (planfit rms 0,09).
- **geometri_kutt (fire poster, data i arket):**
  1. Østfløya: linja er tverrgavlens Ø-vegg, fra frontispisens østkant (u 3,0 = 5,85 − 5,7/2 på langside_n) til verandaens Ø-hjørne i omrisset. Sal Ø–V, takfot 4,8 (Street View v2/v4), møne 7,9 (DOM). 49,9 m².
  2. Tverrgavlen: linja går fra frontispisens vestkant (u 8,7) til verandaens V-hjørne. Sal N–S (skråfoto mot N/S), takfot 6,6 (frontispisveggen 6,6–6,75 i v2), møne 8,2 (DOM). 75,9 m².
  3. V-fløya, nordre flate: linja er mønet 3,75 m inn fra S-trinnet (midt i toppbåndet). Pult, takfot 4,8, møne 6,4. 11,1 m².
  4. V-fløya, søndre flate over S-trinnet: pult, takfot 3,0 (DOM forlenget til veggen − 0,4), møne 6,4. 20,2 m².
  - Hovedkroppen er rest-biten, den lave SV-delen (15,3 m²): `hus.takform` pult med høy side mot tverrgavlen, takfot 4,4, møne 6,3 (DOM-planet). Hovedkroppen ble den minste biten fordi postene bare kan kutte resten (se VERKTØY MANGLER). hus.* beskriver derfor SV-delen, og det står i merknadene.
- **Tegningen:** `husregister_ark.py --tegning` er kjørt to ganger, og andre gang sa «uendret». Kartet tegner nå 1 + 4 bygg.
- **NB for hovedløpet:** de 26 utfylling-v39-vinduene på veggene som nå er deler, tegnes ikke lenger («utfylling legges ikke på deler»). Den leste N-veggen og Ø-gavlen står derfor blanke i kartet, fordi arket ikke er godkjent (se ETTER fra S i `bnr-13415897-foer-etter.jpg`). Det er bevisst etter verktøyet, men synlig. Avgjør om det kan stå.
- **Ikke godkjent:** glassverandaene (S, og NØ med åpen sval) er sett, men kan ikke uttrykkes (står i `ikke_uttrykt`). V-sida er usett.
- **Ark:** `bnr-13415897-foer-etter.jpg` og `bnr-13415897-dom.jpg`.

## bnr-193820832 uthuset i Cicignongata 7: fargesak, forslag ja: true
- **Fotoet (v0h mai 2024, sol):** veggen måler 248/237/211 og 252/225/194, de hvite skoddene 254/254/253 (overeksponert). Skyggestripa under takfoten i samme bilde er 117/68/38. Panelet har altså samme maling som i sep. 2022 (113/77/45 i skygge), og nyeste foto i sol gjelder.
- **Veggfargen, fem runder (B/farge_u.sh):**

  | arket | tegnes |
  |---|---|
  | 232/193/170 | 230/164/111 (laks) |
  | 250/238/220 | 226/216/181 |
  | 250/232/220 | 231/208/188 (rosa) |
  | 250/234/206 | 232/212/151 (gul) |
  | **250/234/218** | **231/212/182** |

  Den siste har samme kulørforhold som fotoet (R−G 19, G−B 30).
- **Taket:** 124/120/113 står og tegnes mørkt grått (117/110/90). Skråfoto | modell viser grått tak og lyse vegger, som skråfoto 2024.
- **Regler:** 44/48/52 er OK med arket godkjent i kopi (52: alle 7 elementer).
- **ja: true.** Ø-langsida stemmer over gjerdet, S- og N-gavlen er lest i skråfoto, og V-langsida er usett etter TEGN USETT. Forbehold: den nedre halvdelen av Ø-langsida står bak plankegjerdet i alle år, og N-gavlen er lest ovenfra i skygge (± 0,5 m), som DØRER 6 skrev. Hovedløpet avgjør.
- **Ark:** `bnr-193820832-15-v0h.jpg`, `-17-v0h.jpg`, `-16-k0h.jpg` (skygge 2022: fotoet er oker, modellen lys; forskjellen er lyset, ikke malingen) og `bnr-193820832-foer-etter.jpg`.

## bnr-193820557 Cicignongata 8, garasjen: omrisset rettet, ikke godkjent
- **B/vestkant.py, V-veggen:**
  - DOM-kanten ved halve takhøyden, kalibrert, står 0,36–1,01 m inn (median 0,73, N-halvdelen 0,90–1,01).
  - Ortofoto 2024: kantstyrken med veggen flyttet d inn er størst ved d = 1,00 (338, mot 103 i omrisset og ≤ 197 ellers).
  - Lyst tak fra 1,0 m inn; stripa utenfor er mørk.
- **geometri_kutt:** en bort-del på 6,6 m² (linja er V-veggen flyttet 1,0 m inn). Bygget blir 6,6 × 4,4 m, som taket i ortofotoet (ca. 4,5 × 6,3). SEFRAKs 3,5 m passer ikke med noen kilde.
  - Fasaden (den åpne fronten) er flyttet 1,0 m inn. De gamle punktene står i `venstre_omriss`/`hoyre_omriss`.
- **S-veggen står.** DOM går ca. 1,5 m utenfor, men ortofotoet har ingen kant (23–58 for −0,5 … +1,75 m), og taket slutter ved omrisset. DOM-høyden sør for veggen er trolig vegetasjon (står i `ikke_uttrykt`).
- **Regler:** 44/48/52 er OK med arket godkjent i kopi.
- **Ikke godkjent:**
  - Fronten ses 16 m unna bak stakitt og hekk (ark 11-v5h).
  - Den åpne fronten tegnes som en rundbue (`aapning`/port), mens fotoet viser en rett vindskie.
  - N-, S- og Ø-veggen er usett.
  - Tegningen kaller den nye V-veggen «ikke sett» (ny vegg fra omriss_dom), selv om fronten er lest i v5. Det gjelder bare et ugodkjent ark.
- **Ark:** `bnr-193820557-foer-etter.jpg`, `-11-v5h.jpg` og `-dom.jpg`.

## Kodeendringer (to feil som stoppet løpet; hovedløpet bør se på dem)
- **`verktoy/omriss_dom.py` maal_kutt:** `rest = unary_union([g for g in biter.geoms if g is not bit])` tok aldri bort biten, fordi shapely 2 lager nye objekter per `.geoms`. Post nr. 2 og senere kuttet derfor hele omrisset (Cicignongata 7: bit 2 ble 136 m²). Linja er byttet med `rest = rest.difference(bit.buffer(0.001)).buffer(0)`.
- **`verktoy/husregister_ark.py` (tegning, glogg-grenen):** `_kilde` slo opp i `elementer` etter at lista var skrevet om, og ga IndexError når et hus fikk deler. Den gamle lista tas nå vare på som `el0`.

## VERKTØY MANGLER
- **geometri_kutt kan bare kutte resten av omrisset.** En post kan ikke dele en tidligere del (`fra: <navn>`). Hovedkroppen blir dermed alltid den siste resten, her den minste biten (Cicignongata 7).
- **Saltak med to takfothøyder** finnes ikke. V-fløya er ført som to pulttak.
- **En `aapning` med rett overkant** (åpen garasjefront) mangler.
- **Utfylling-v39 på delenes vegger:** se NB under Cicignongata 7.
- **`_kutt_geom` med `fasade` + `inn`** snur normalen hvis fasaden ikke ligger på omrisset (her etter at fasaden var flyttet). Bruk `linje` + `punkt` da.
