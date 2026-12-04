#!/usr/bin/env python3
"""114 Mormors: proevekrok i datalag.husark_ark(). HUSARK_PROEVE="id id ..." behandler arkene som godkjent i ETT bygg (ingen fil endres)."""
import os, shutil
G = os.path.expanduser('~/sot-maskin/gemini-ligner')
T = os.path.expanduser('~/sot-maskin/gemini-test')
f = os.path.join(G, 'datalag.py')
s = open(f, encoding='utf8').read()
if '_PROEVE' in s:
    print('alt lagt inn')
else:
    a = "def husark_ark():\n"
    b = "        if (a.get('godkjent') or {}).get('ja'):\n            if not a.get('fasader'):"
    assert s.count(a) == 1 and s.count(b) == 1, (s.count(a), s.count(b))
    shutil.copy2(f, os.path.join(T, 'runder', 'datalag-foer-oppdrag25.py'))
    s = s.replace(a, "_PROEVE = set(os.environ.get('HUSARK_PROEVE', '').split())   # 114 Mormors (02.12): proevebygg, ingen fil endres\n\n\n" + a)
    s = s.replace(b, "        if (a.get('godkjent') or {}).get('ja') or id_ in _PROEVE:\n            if not a.get('fasader'):")
    open(f, 'w', encoding='utf8').write(s)
    print('lagt inn')
import subprocess
print(subprocess.run("grep -n \"get('ja')\" datalag.py verktoy/bygg_maalt.py verktoy/*.py | cut -c1-150 | head -30", shell=True, cwd=G, capture_output=True, text=True).stdout)
