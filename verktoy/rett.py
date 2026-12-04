#!/usr/bin/env python3
"""Vegars rettinger i vanlige ord (03.12). Én linje per hus; skrives til kilder/vegar.json, som står øverst i kartet.

    ~/sot-maskin/py/bin/python verktoy/rett.py "Artillerismien vegg=rød tegl tak=rød tegl"
    ~/sot-maskin/py/bin/python verktoy/rett.py "Toldbodgaten 39B takform=saltak trapp=bort" "Marketenteriet vegg=rød tegl"
    ~/sot-maskin/py/bin/python verktoy/rett.py vis [hus]          rettingene som gjelder
    ~/sot-maskin/py/bin/python verktoy/rett.py angre <hus> [felt]  fjerner rettingene (alle, eller ett felt)
    ~/sot-maskin/py/bin/python verktoy/rett.py palett             ordene du kan bruke

Hus: id (bnr-…/pb-…), navnet («Artillerismien») eller adressen («Toldbodgaten 39B»).
Felt: vegg=<palettord eller r,g,b>  tak=<palettord eller r,g,b>  takform=saltak|valm|halvvalm|knekk|flatt|pult  trapp=bort
Fargene og materialet (tegl, panel, puss) står i kilder/palett.json. Etter hver retting kjøres fasit.py sjekk, så du ser at bare
husene du rettet er endret (legg til --uten-sjekk for å hoppe over). Godtar du endringen: fasit.py lag og git commit.
"""
import datetime
import json
import os
import re
import subprocess
import sys

HER = os.path.dirname(os.path.abspath(__file__))
ROT = os.path.dirname(HER)
sys.path.insert(0, ROT)
import datalag  # noqa: E402

FELT = ('vegg', 'tak', 'takform', 'trapp')


def les():
    return datalag.vegar_linjer()


def skriv(L):
    with open(datalag.VEGAR_FIL, 'w', encoding='utf8') as f:
        json.dump(L, f, ensure_ascii=False, indent=1)
        f.write('\n')


def hus_oppslag():
    B = [x for x in datalag.les('bygg') if isinstance(x, dict) and x.get('id')]
    rett = datalag.les('rettelser')
    B += [r['verdi'] for r in rett if r.get('op') == 'ny' and r.get('emne') == 'bygg' and isinstance(r.get('verdi'), dict)]
    navn = {}
    for x in B:
        for n in (x.get('navn'), x.get('osm_navn'), x.get('adr')):
            if n:
                navn.setdefault(n.lower(), set()).add(x['id'])
    for a in datalag.les('adresser') if os.path.exists(os.path.join(ROT, 'data', 'adresser.json')) else []:
        if a.get('adresse') and a.get('bygg_id'):
            navn.setdefault(a['adresse'].lower(), set()).add(a['bygg_id'])
    return {x['id'] for x in B}, navn


def finn(hus, ider, navn):
    h = hus.strip()
    if h in ider:
        return h
    k = h.lower()
    if k in navn and len(navn[k]) == 1:
        return next(iter(navn[k]))
    treff = {i for n, s in navn.items() if k in n for i in s}
    if len(treff) == 1:
        return next(iter(treff))
    if not treff:
        raise SystemExit(f"fant ikke huset «{hus}» (bruk id, navn eller adresse)")
    vis = sorted({n for n, s in navn.items() if k in n})[:8]
    raise SystemExit(f"«{hus}» passer på flere hus: {', '.join(vis)}. Skriv mer av navnet eller bruk id.")


def tolk(linje):
    """«Artillerismien vegg=rød tegl tak=rød tegl» -> ('Artillerismien', [('vegg', 'rød tegl'), ('tak', 'rød tegl')])."""
    m = re.search(r'\b(' + '|'.join(FELT) + r')\s*=', linje)
    if not m:
        raise SystemExit(f"ingen felt i «{linje}» (felt: {', '.join(FELT)})")
    hus = linje[:m.start()].strip()
    biter = re.split(r'\b(' + '|'.join(FELT) + r')\s*=', linje[m.start():])[1:]
    par = [(biter[i], biter[i + 1].strip()) for i in range(0, len(biter), 2)]
    P = datalag.palett()
    for f, v in par:
        if f in ('vegg', 'tak'):
            try:
                datalag.vegar_farge(f, v, P)
            except SystemExit:
                raise SystemExit(f"ukjent {f}farge «{v}». Ord: {', '.join(P.get(f, {}))} (eller r,g,b)")
        elif f == 'takform' and v.lower() not in datalag.TAKFORM_ORD:
            raise SystemExit(f"ukjent takform «{v}». Ord: {', '.join(datalag.TAKFORM_ORD)}")
        elif f == 'trapp' and v.lower() not in ('bort', 'ingen'):
            raise SystemExit("trapp kan bare være «bort» foreløpig")
    return hus, par


def sjekk():
    print('\nfasit.py sjekk (endret mot sist lagrede fasit):')
    subprocess.run([sys.executable, os.path.join(HER, 'fasit.py'), 'sjekk'])


def main(argv):
    args = [a for a in argv[1:] if a != '--uten-sjekk']
    if not args:
        print(__doc__)
        return 2
    ider, navn = hus_oppslag()
    L = les()
    if args[0] == 'palett':
        P = datalag.palett()
        for f in ('vegg', 'tak'):
            print(f'{f}: ' + ', '.join(f"{k} {tuple(v['rgb'])}" for k, v in P.get(f, {}).items()))
        print('takform: saltak, valm, halvvalm, knekk (mansard), flatt, pult    trapp: bort')
        return 0
    if args[0] == 'vis':
        id_ = finn(' '.join(args[1:]), ider, navn) if len(args) > 1 else None
        for r in L:
            if id_ is None or r['id'] == id_:
                print(f"{r['dato']}  {r['id']}  {r['felt']}={r['verdi']}   «{r.get('tekst', '')}»")
        return 0
    if args[0] == 'angre':
        if len(args) < 2:
            raise SystemExit('angre <hus> [felt]')
        felt = args[-1] if args[-1] in FELT else None
        id_ = finn(' '.join(args[1:-1] if felt else args[1:]), ider, navn)
        ny = [r for r in L if not (r['id'] == id_ and (felt is None or r['felt'] == felt))]
        print(f'fjernet {len(L) - len(ny)} retting(er) på {id_}')
        skriv(ny)
    else:
        dato = datetime.date.today().isoformat()
        for linje in args:
            hus, par = tolk(linje)
            id_ = finn(hus, ider, navn)
            for f, v in par:
                L.append({'id': id_, 'felt': f, 'verdi': v, 'dato': dato, 'hvem': 'Vegar', 'tekst': linje.strip()})
                print(f'{id_}: {f} = {v}')
        skriv(L)
    if '--uten-sjekk' not in argv:
        sjekk()
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
