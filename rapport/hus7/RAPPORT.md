# HUS 7 (PAG-1743): 15 husark, bare data

Gren `hus7` fra hus-2011 cc39f8b, worktree `~/sot-maskin/hus7`. Én commit per hus og to rettinger. Bare `kilder/husark/<id>.json`, `kilder/husark/skudd/<id>.json` og `kilder/arkiv/<id>/` er endret. Alle ark har `godkjent.ja: false`.

Kilderekkefølge per hus:
1. RA freda (api.ra.no)
2. SEFRAK og kulturminneplanen, og kvartaltegningen gjennom Vegars kontroller i registeret
3. Gamle foto: NB, Commons-bunken fra HUS 6 og Vegars Dropbox
4. Street View: lesebilder fra `verktoy/husark_bilde.py`, mål med `verktoy/husark_maal.py`, rutenett med `rut.py` før hvert mål

## Tørrkjøring mot husregister/datalag.legg_paa_husark (arkene satt godkjent i minnet)
- 6 av 15 legges på uten feil: Artillerigården, Undervisningsbrakka, Voldporten, Bingsgata 17, trafokiosken og Cicignongata 7 (med frontispis).
- 9 stopper på takformen. Kilden sier valm, halvvalm eller saltak, mens kartet tegner noe annet, og arket har ingen `hus.takform`. For valm trengs `mone` og en endefasade (`ende`), og ingen av de ni har begge deler målt.
- De ni: Kjørbogården, Brannstasjonen, Den gamle spisesal, Kommisjonsgården, Ravelinvakten, Marketenteriet, Sprøytehuset, Artillerismien og Ove Rams gate 12.
- Det må måles før godkjenning.

## Funn
- **Voldporten:** oppmålingstegning fra 1771 i Vegars Dropbox (Gamlebyen kart tegning). Den er kilde 1 for takformen.
- **Sprøytehuset (pb-2):** står i RA og SEFRAK under Provianthusets bygningsnummer. Koblet på sted og mål.
- **Takfoten i modellen er ofte mønet.** Brannstasjonen 7,4 → 3,1, Artillerismien 5,3 → 2,9, Sprøytehuset 6,0 → 2,9 og Ravelinvakten 4,2 → 2,6.
- **Teglmuren langs Rådhusgata** skjuler NØ-veggen til Brannstasjonen og mangler i modellen.
- **Marketenteriet:** Vegars dom 29.10 (ingen pipe) motsier SEFRAK og 2024-bildet (to piper). Ikke endret.
