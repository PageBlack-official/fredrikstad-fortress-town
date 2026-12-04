# Løp D (PAG-1976): Smedjegt. 86, Rådhusgt. 16, Kasernegt. 55, Kasernegt. 51 (+ pb-70, pb-71)

Start 21:46, slutt 22:12 (`date`). Husene ble lest om hverandre, så minutter per hus er omtrentlige (ca. 6 min hver).
Nytt skript: `geometri3-verktoy/D/flytt_fasade.py <hus> <pb> [--skriv]`. Det legger hver fasade på omrisskanten den ligger langs (0,1 m-prøver, nærmeste omriss i datalag.alle) og deler en fasade som går over to omriss der linja skifter omriss. `D/mone_prof.py` gir DOM − DTM langs en linje.

## bnr-193867359 Smedjegata 86 (+ pb-71): ikke godkjent
- **Verktøyet endret:** «langside uthus» (23,9 m) ligger 23,9 av 23,9 m på pb-71s omriss og er flyttet til pb-71-arket med alle fem elementene. Hovedhuset beholder «langside hovedbygning» og «gavl hovedbygning» (18,2 og 10,9 m, helt på eget omriss). Ingen andre referanser til fasadenavnet i arket.
- **Ark:** `bnr-193867359-1-v3h/2-v2h/3-v1h.jpg` (godkjent i kopi) og `-foer-etter.jpg`.
- **Ikke godkjent fordi:** døra tegnes svart med hvitt kryss mot fotoets brune tofløyede dør med overlys, og tak/listverk stemmer ikke i farge. NV 305° er usett. 44/48/52 OK godkjent i kopi.

## bnr-193867936 Rådhusgata 16 (+ pb-70): ikke godkjent
- **Verktøyet endret:** langsida er delt ved u 14,8 (skriptet; arket sa 14,75).
  - u 0–14,8 med 9 elementer er flyttet til pb-70 som «langside teglhuset».
  - Det gule huset beholder u 14,8–29,5 med 6 elementer, regnet om fra ny venstre.
  - `hus.takform` = halvvalm (ende SV `[96.3, 17.42]`) + sal (ende NØ mot pb-70), `gavl_til` 8,4.
    - Kilder: v5h mai 2024 (gavlens topp y 148, bakke y 420, takfot 6,3 ved y 216, 32 px/m → 8,4 ± 0,4) og DOM langs mønet (valmen ca. 1,7 m vannrett opp til mønet 10,3–10,5).
    - `felt.takform` foto. SEFRAK (saltak) er motsagt.
- **Ark:** `-1-v5h`, `-2-e5a` og `-foer-etter`. Halvvalmen tegnes.
- **Ikke godkjent fordi:** veggen er mettet oker mot fotoets bleke gul (253/249/192), og den grå pussede 1. etasjen er ikke uttrykt. SØ 125° er usett. 44/48/52 OK godkjent i kopi.

## bnr-193867715 Kasernegaten 55: ikke godkjent
- **Verktøyet endret:**
  - Fasadene har nye navn: «gatefasade Kasernegaten» og «gatefasade Voldgaten» (de het begge «gatefasade»).
  - `geometri_kutt` deler L-et langs diagonalen fra midten av den leste «avskåret hjørne» (123,1/−68,58) til innerhjørnet (116,35/−61,81).
    - Delen er fløya langs Kasernegaten: 69,4 m², sal med mønet langs Kasernegaten (tak_dom fløy 2 + skråfoto).
    - Takfot 7,6 er arkets (DOM-kantrutene ga 5,2 fordi de tok med gårdskanten). Mønet 10,4 er fra DOM.
  - Hovedkroppen (langs Voldgaten): `hus.takform` sal, `mone_langs` Voldgaten. Det gir gavl mot naboen i N, ikke valm.
  - Taket stikker ikke lenger opp i v2h (BAK-panelet). Tegningen er skrevet (andre kjøring: uendret).
  - `vegger_ikke_sett` 297/288/317/25/22°.
- **Ikke rettet:**
  - Det avskårne hjørnet: DOM-kanten stemmer (d −0,15), og 2,3 m i v3b er et skrått bilde. Står i `ikke_uttrykt`.
  - 4 + 4 takvinduer: står i `ikke_uttrykt`, se VERKTØY MANGLER.
- **Ark:** `-1-v4h`, `-2-v2h`, `-3-v3h`, `-4-q0c` (godkjent i kopi) og `-foer-etter` (tegningen; to saltak med grat).
- **Ikke godkjent fordi:** takvinduene mangler, og veggen er laks mot fotoets brunoransje. 44 OK med ikke-sett-gradene.

## bnr-193867847 Kasernegaten 51: ikke godkjent
- **omriss_dom-delen «takfot −3,4»** var en kantkropp (0,75 inne), ikke en fløy. Den er erstattet av kuttet.
- **Verktøyet endret:**
  - `geometri_kutt` er en linje parallelt med gatefasaden, 10,4 m inn. Kilden er SEFRAK -016 (16,4 × 10,4) og DOM tvers: mønet 11,6 ved 5 m, renne ca. 9,1 ved 10 m.
  - Delen «fløya mot S» er 41,1 m², DOM pult 7,9 → 10,7 (rms 0,17), med høy side mot nabobygget i Ø. Delens vegger: «ikke sett: 110°, 200°, 290°».
  - Hovedkroppen: `hus.takform` sal, `mone_langs` gatefasaden. `vegger_ikke_sett` 200° og 294° (delvis).
  - Tegningen er skrevet (andre kjøring: uendret).
  - Merk: `fasade+inn`-formen i geometri_kutt la punktet midt på fasaden, der fløya ikke er. Jeg brukte derfor `linje+punkt`, regnet fra fasadens venstre/hoyre.
- **Ark:** `-1-e7a` og `-2-e6i` (tegningen) og `-foer-etter` (fløya har eget, lavere pulttak).
- **Ikke godkjent fordi:** gatefasaden kan ikke kontrolleres (e7a på 5 m treffer ikke utsnittet, og BAK-panelet ser skrått langs gata). NV-gavlen er bare delvis sett.

## Regler (r44, de fire godkjent i kopi)
- Med 359, 936 og 715 godkjent i kopi: 44 har bare «ikke sett»-linjer for 715. 48 OK, 52 OK.
- 847 godkjent i kopi gir 44 FEIL på 200° og 294°. Gradene er nå ført som ikke sett, men huset er uansett ikke godkjent.

## VERKTØY MANGLER
- `omriss_dom.maal_kutt` fører ikke `takvinduer`/`takarker` inn i deler[] (Kasernegt. 55: fire takvinduer mot Kasernegaten står på delen).
- `_kutt_geom` med `fasade+inn` legger punktet midt på fasaden. Det bommer når delen bare ligger bak en del av fasaden (Kasernegt. 51). Et valgfritt `u_punkt` trengs.
- husregister_ark.py IndexError i `_kilde` (deler med vinduer). Rettet av løp B (el0) før jeg kjørte på nytt.
