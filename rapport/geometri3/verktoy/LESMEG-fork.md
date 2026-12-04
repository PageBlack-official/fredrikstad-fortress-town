# GEOMETRI 3 (PAG-1976): regler for hvert løp

Arbeidstre: `~/sot-maskin/vinduer-2411` (5e41a3ed = /rask). Byggetre: `~/sot-maskin/geometri3-bygg` (detached, felles, lås `/tmp/geometri3-bygg.lock`). Verktøy: `~/sot-maskin/geometri3-verktoy/`. Python: `export PATH=$HOME/sot-maskin/py/bin:$PATH`.

## DOM (Vegar 26.11 00:55)
Geometri er deterministisk: skript som måler, ikke agent som gjetter. Resultatet står som DATA i husarket med kilde per felt. Det som ikke kan avgjøres fra DOM/DTM/skråfoto/SEFRAK/kvartaltegning: skriv hvorfor (`ikke_uttrykt` som `{hva, hvorfor}`), ikke gjett.

## Verktøyet (hovedløpet har utvidet det, PAG-1976)
- `python3 verktoy/omriss_dom.py <id> [--skriv] [--bilde rapport/geometri3/ark]`: DOM-kropper, vegger, terreng (GEOMETRI 1).
- NYTT: `geometri_kutt` i arket (liste). Hver post kutter omrisset langs en linje fra DATA, og skriptet måler biten i DOM − DTM (takfot, møne, form):
  - `{navn, fasade, u, side: etter|foer, kilde}`: på tvers av en lest fasade ved u (m fra fasadens venstre).
  - `{navn, fasade, inn, side: fjern|naer, kilde}`: parallelt med en lest fasade, `inn` m fra veggen (f.eks. SEFRAK-bredden).
  - `{navn, linje: [[x,y],[x,y]], punkt: [x,y], kilde}`: linje og et punkt i delen (modellmeter). Kilden må si hvordan linja er MÅLT (skript, DOM-profil, ortofoto, SEFRAK-mål). Ingen linjer tegnet for øyet.
  - Valgfritt: `type: hus|mur|bort`; `takform` (+ `takform_kilde`, f.eks. skråfoto; `takform.mone_langs: <fasadenavn>` gir møneretningen); `takfot`/`mone` (+ `_kilde`) når et bilde målte bedre enn DOM; `vegg`, `tak`, `bunn` (+ `_kilde`); `vegger: "ikke sett: 32°, 125°"` (TEGN USETT på delens vegger).
  - Postene kjøres i rekkefølge på resten av omrisset. Delene erstatter DOMs egne kropper (type hus); bort-stripene langs veggene står.
- Etter `--skriv`: `python3 verktoy/husregister_ark.py --tegning <id>` skriver geometrien inn i arkets tegning (ugodkjent hus, CEO vei A). Kjør det to ganger: andre gang skal si «uendret».
- Eksempel (ferdig): `kilder/husark/bnr-193868053.json` `geometri_kutt` (Undervisningsbrakka, tilbygget fra u 15,0 på langside_so, sal etter skråfoto).
- Ingen kodeendring i løpene (verktoy/, datalag.py, src/, regler/). Trenger du en evne verktøyet mangler: skriv den under «VERKTØY MANGLER» i rapporten, med huset og hva som trengs. Egne måleskript i `geometri3-verktoy/<løp>/` er lov; tallene de gir, føres som data med kilde.

## Bygg og kontroll (alt under låsen, i byggetreet)
- ALLTID `GODKJ=...`: `GODKJ=ingen` (ingen godkjent i kopien) eller `GODKJ="<dine id-er>"`. Uten GODKJ godkjennes alle 15.
- `GODKJ=... sh fe.sh etter <id …>`: modellen fra N/E/S/W → `sm-etter/<id>/`; `python3 fe_ark.py <id> "<merknad>"` → `rapport/geometri3/ark/<id>-foer-etter.jpg` (skråfoto 2024 | FØR | ETTER). FØR-bildene finnes allerede (`sm-foer/`).
- `GODKJ=... sh arkC.sh <id>:<NR>:<del> …`: foto | modell for de leste fasadene → `rapport/geometri3/ark/<id>-<NR>-<del>.jpg`. Bildene ligger i `rapport/geometri3-sv/sv/` (= dorer6-sv: `<id>-<del>h.jpg` kontroll, `<id>-q0<x>.jpg`). Env `BAK`, `OYE`, `FOVH`, `SKJUL` som i GAMLEBYEN.
- `GODKJ=... sh r44.sh <id …>`: 44/48/52 i kopien + linjene for id-ene. Et hus kan bare få `ja: true` når 44/48/52 er grønne for det godkjent i kopi.
- Samle delene dine i ett kall; låsen deles av fem løp. Egne utfilnavn for zoom/rute/zz (`syn/<løp>-…`).
- Tidligere materiale per hus: `rapport/dorer6/dorer-<id>.json`, `~/sot-maskin/dorer6-verktoy/rapport-A..E.md`, `rapport/dorer6/ark/` (lokalt), skråfoto `skraa/<id>-2024-<R>.png` (urbex-retningen er kamerablikket: «mot S» ser N-veggene), `hoyde.py`/`dtm.py`, `kart.py`.

## Godkjenning (saken)
`godkjent.ja` true bare når geometrien er rettet etter verktøyet OG alt som er sett stemmer i ark foto | modell (prøvebygget godkjent i kopi), huset har minst én lest fasade, og 44/48/52 er grønne. Hus uten lest fasade: geometrien rettes likevel, usett etter TEGN USETT, ikke godkjent. Behold `gjelder`/`forslag` i `godkjent`; sett `forslag` = `ja`, `dato` 2026-11-27, `av` «Studio, PAG-1976», `grunn` kort.
Mål pikslene i foto og modell før `ja: true` (renderen metter; se GAMLEBYEN). Les selv ark 1 for hvert forslag true.

## Skriv
- Bare dine egne ark (`kilder/husark/<id>.json`) (+ pb-70/pb-71 for løp D). `json.dumps(d, ensure_ascii=False, indent=1)`, uten linjeskift til slutt. `felt_kilder`, aldri `felt_kilde`.
- Ikke commit, ikke `husdeling.json`, `rettelser.json`, `kilder/husark/skudd/`, ikke andres ark. Ikke stopp andres prosesser. Ikke generer bilder.
- `kilder/husregister/omriss_dom.json` skrives av alle løp; hovedløpet kjører verktøyet på nytt for alle til slutt, så ignorer konflikter der.

## Rapport
`~/sot-maskin/geometri3-verktoy/rapport-<løp>.md` HELT til slutt (hovedløpet venter på fila): per hus: hva verktøyet endret (deler, takform, omriss, med tallene og kilden), hva som ikke kunne avgjøres og hvorfor, godkjent ja/nei med grunn, arkene som ble laget, `date` start/slutt per hus. «VERKTØY MANGLER» til slutt.
