Filer mottatt: LESMEG.md.txt, bygg.py.txt, datalag.py.txt, rask.sh.txt, publiser.sh.txt, bygg_merknader.py.txt, rettelser-utdrag.json.txt.

1. Årsak

Hvorfor data/bygg.json var uendret [VERIFISERT]: data/bygg.json er de rå grunndataene og røres aldri av verktoy/bygg_merknader.py eller bygg.py. bygg_merknader.py skriver kun til data/rettelser.json (via datalag.skriv_rettelser), og bygg.py fletter grunndata og rettelser i minnet via datalag.alle() direkte inn i ut/enkel/index.html.   
LESMEG.md.txt
+ 3

Hvorfor rettelsene ikke vises i bygget [VERIFISERT]: I datalag.py -> alle() legges data/rettelser.json på først (legg_paa_rettelser), men blir deretter overskrevet lenger ned i samme funksjon av:

bygg_fra_arkene(data) (aktiv som standard fordi REGISTER_STRENG og FRA_ARK er 1): for alle hus i Gamlebyen-registeret uten godkjent husark erstattes hele bygget med den frosne tegning.bygg fra kilder/husark/<id>.json (data['bygg'][ind[id_]] = json.loads(json.dumps(T['bygg']))).

legg_paa_husark(data) for hus med godkjent husark (godkjent.ja).

legg_paa_dom(data) for hus fryst i verktoy/rett/del_a_frys.json.

datalag.py.txt

Mangler ingen filer for å slå fast årsaken [VERIFISERT]: Årsaken er entydig i datalag.py (alle, bygg_fra_arkene, legg_paa_husark, legg_paa_dom). (For å se hvilken av de tre som traff akkurat dine tre hus, måtte man sett kilder/husark/<id>.json og verktoy/rett/del_a_frys.json.)   
datalag.py.txt

2. Utgaven lest

Miljøvariabler alene (HUSREGISTER_FRA_ARK=0 osv.) holder ikke, fordi datalag.alle() fortsatt kjører legg_paa_husark, legg_paa_dom og alle eldre fasadelesinger i data/rettelser.json.   
datalag.py.txt

Den minste, framtidssikre løsningen uten å endre eksisterende filer er ett lite skript verktoy/bygg_lest.py som:

filtrerer ut alt unntatt målte grunndata/geometri + merknadene fra bygg_merknader.py,

hopper over husark, register, utfylling og dom,

kjører bygg.py enkel (så HTML-mal, esbuild, teksturer og versjon alltid arves automatisk) og kopierer resultatet til ut/lest/index.html.   
bygg.py.txt
+ 2

Kommandoer i riktig rekkefølge:

Bash
python3 verktoy/bygg_merknader.py
python3 verktoy/bygg_lest.py


Fullstendig kode for verktoy/bygg_lest.py:

Python
#!/usr/bin/env python3
"""Bygger utgaven «lest» (ut/lest/index.html): kun målte grunndata + kilder/bygg-merknader.json.
Endrer ingen eksisterende filer i repoet; arver hele JS/HTML-bygget fra bygg.py enkel.
"""
import os, runpy, shutil, sys

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT)
import datalag

MERKNAD_GRUNN = 'merknad på huset (kilder/bygg-merknader.json)'
GEOMETRI_FELT = {
    'p', 'ph', 'r', 'rf', 'tk', 'h', 'th', 'tak2', 'gavl2', 'sk',
    'takform', 'flatt', 'skjul', 'slaatt_sammen', 'floyer', 'navn',
    'matrikkel', 'gml', 'kirke', 'deler',
}


def alle_lest(raa=False):
    data = datalag.alle(raa=True)
    if raa:
        return data
    for b in data['bygg']:
        b['vind'] = []  # tøm gamle vinduer fra grunndataene; kun nye merknader teller
    grunn = [dict(x) for x in data['bygg']]
    ret = [
        r for r in datalag.les('rettelser')
        if r.get('emne') != 'bygg'
        or r.get('op') in ('ny', 'skjul')
        or r.get('felt') in GEOMETRI_FELT
        or r.get('grunn', '').startswith(MERKNAD_GRUNN)
    ]
    return datalag.hoyden_styrer(datalag.legg_paa_rettelser(data, ret), grunn)


if __name__ == '__main__':
    datalag.alle = alle_lest
    sys.argv = [os.path.join(ROT, 'bygg.py'), 'enkel']
    runpy.run_path(os.path.join(ROT, 'bygg.py'), run_name='__main__')
    ut_dir = os.path.join(ROT, 'ut', 'lest')
    os.makedirs(ut_dir, exist_ok=True)
    shutil.copy2(os.path.join(ROT, 'ut', 'enkel', 'index.html'), os.path.join(ut_dir, 'index.html'))
    print('lest klar ->', os.path.join(ut_dir, 'index.html'))


(Merk [GJETTET]: Hvis du vil ha med veiflater og bakkeflater som i hovedkartet, fungerer skriptet over rett ut av boksen fordi r.get('emne') != 'bygg' bevarer ikke-bygg-rettelser og bygg.py selv kaller datalag.veiflater(data).)   
bygg.py.txt

3. Publisering til lest/ på GitHub Pages

Følger samme trygge mønster som rask.sh (midlertidig worktree, vanlig commit oppå origin/gh-pages, ingen force-push, rører kun lest/):   
rask.sh.txt

Bash
unset GIT_SSH_COMMAND
git fetch -q origin gh-pages
HASH=$(git rev-parse --short=7 HEAD)
TMP=$(mktemp -d)
GREN="pages-lest-$(date +%s)"
PUSH=origin; git remote get-url pages >/dev/null 2>&1 && PUSH=pages

git worktree add --detach "$TMP"
(
  cd "$TMP"
  git checkout -q -B "$GREN" origin/gh-pages
  mkdir -p lest
  cp "$OLDPWD/ut/lest/index.html" lest/index.html
  touch .nojekyll
  git add -A lest .nojekyll
  git commit -qm "lest: kilde $HASH, $(date +%Y-%m-%d)"
  git push "$PUSH" "$GREN:gh-pages"
)
git worktree remove --force "$TMP"
git branch -q -D "$GREN" 2>/dev/null || true


Når GitHub Pages har oppdatert (1–2 min), ligger utgaven på [https://pageblack-official.github.io/fredrikstad-fortress-town/lest/](https://pageblack-official.github.io/fredrikstad-fortress-town/lest/), mens rask/, prove/, prove1/, backup/ og forsiden står urørt.   
rask.sh.txt
+ 1