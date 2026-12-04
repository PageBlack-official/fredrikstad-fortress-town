#!/usr/bin/env python3
"""Tar Geminis svar på oppdrag 03 i bruk: ny omformer + RETTELSE i bygg_merknader.py. Skriver backup først."""
import os, py_compile, shutil, sys, time

HER = os.path.dirname(os.path.abspath(__file__))
ROT = os.path.dirname(HER)
SVAR = os.path.join(HER, '03-svar.md')
OMF = os.path.join(ROT, 'skjema-til-merknad.py')
BM = os.path.join(os.path.dirname(ROT), 'gemini-ligner', 'verktoy', 'bygg_merknader.py')
stempel = time.strftime('%Y%m%d-%H%M%S')

t = open(SVAR, encoding='utf-8').read()

# 1) omformeren
a, b = t.find('#!/usr'), t.find('Del 4')
if a < 0 or b < a:
    sys.exit('FANT IKKE OMFORMER')
kode = t[a:b].rstrip() + '\n'
shutil.copy(OMF, OMF + '.bak-' + stempel)
ny = OMF + '.ny'
open(ny, 'w', encoding='utf-8').write(kode)
py_compile.compile(ny, doraise=True)
os.replace(ny, OMF)
print('OMFORMER OK', len(kode.splitlines()), 'linjer')

# 2) rettelsen
f0, e0, s0 = t.find('finn-linje:'), t.find('erstatt-linje:'), t.find('Nytt skjema-til-merknad.py')
if min(f0, e0, s0) < 0:
    sys.exit('FANT IKKE RETTELSE')
finn = t[f0 + len('finn-linje:'):e0].strip('\n').rstrip()
erst = t[e0 + len('erstatt-linje:'):s0].strip('\n').rstrip()
src = open(BM, encoding='utf-8').read()
if erst in src:
    print('RETTELSE ALLEREDE INNE')
elif src.count(finn) == 1:
    shutil.copy(BM, BM + '.bak-' + stempel)
    open(BM, 'w', encoding='utf-8').write(src.replace(finn, erst))
    py_compile.compile(BM, doraise=True)
    print('RETTELSE OK')
else:
    print('RETTELSE TRAFF IKKE, antall treff:', src.count(finn))
    for linje in finn.splitlines():
        print('  ', 'JA ' if linje.strip() and linje.strip() in src else 'NEI', linje.strip()[:90])
