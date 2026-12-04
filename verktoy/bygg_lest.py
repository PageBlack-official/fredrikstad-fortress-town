#!/usr/bin/env python3
"""Bygger utgaven «lest» (ut/lest/index.html): kun målte grunndata + kilder/bygg-merknader.json.
Endrer ingen eksisterende filer i repoet; arver hele JS/HTML-bygget fra bygg.py enkel.
"""
import os, runpy, shutil, sys

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT)
import datalag
_ALLE = datalag.alle

MERKNAD_GRUNN = 'merknad på huset (kilder/bygg-merknader.json)'
GEOMETRI_FELT = {
    'p', 'ph', 'r', 'rf', 'tk', 'h', 'th', 'tak2', 'gavl2', 'sk',
    'takform', 'flatt', 'skjul', 'slaatt_sammen', 'floyer', 'navn',
    'matrikkel', 'gml', 'kirke', 'deler',
}


def alle_lest(raa=False):
    data = _ALLE(raa=True)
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
