#!/usr/bin/env python3
"""Tar et Gemini-svar i bruk: komplette filer mellom '# FIL: <navn>' og '# SLUTT FIL'.
Bruk: 04-bruk.py <svar.md>   -> 0 tatt i bruk, 2 feil (ingenting endret), 3 dom LIGNER, 4 ingen filer
      04-bruk.py --tilbake    -> legger forrige versjon tilbake
"""
import json, os, py_compile, re, shutil, sys

HER = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(HER)
G = os.path.join(os.path.dirname(T), 'gemini-ligner')
STI = {
    'skjema-til-merknad.py': os.path.join(T, 'skjema-til-merknad.py'),
    'verktoy/bygg_merknader.py': os.path.join(G, 'verktoy', 'bygg_merknader.py'),
    'verktoy/streetview_fasader.py': os.path.join(G, 'verktoy', 'streetview_fasader.py'),
}
STI['verktoy/bygg_maalt.py'] = os.path.join(G, 'verktoy', 'bygg_maalt.py')
STI['maal.py'] = os.path.join(T, 'maal.py')
STI['oppdrag/17-legg-inn.py'] = os.path.join(T, 'oppdrag', '17-legg-inn.py')
STI['oppdrag/18-rettelser.py'] = os.path.join(T, 'oppdrag', '18-rettelser.py')
STI['oppdrag/21-striper.py'] = os.path.join(T, 'oppdrag', '21-striper.py')
STI['oppdrag/22-krok.py'] = os.path.join(T, 'oppdrag', '22-krok.py')
STI['oppdrag/23-legg-inn.py'] = os.path.join(T, 'oppdrag', '23-legg-inn.py')
STI['oppdrag/24-benker.py'] = os.path.join(T, 'oppdrag', '24-benker.py')
STI['oppdrag/29-tekstur.py'] = os.path.join(T, 'oppdrag', '29-tekstur.py')
HUSK = os.path.join(HER, '04-forrige.json')

if sys.argv[1] == '--tilbake':
    for sti in (json.load(open(HUSK)) if os.path.exists(HUSK) else []):
        if os.path.exists(sti + '.forrige'):
            shutil.copy(sti + '.forrige', sti)
            print('TILBAKE', os.path.basename(sti))
    sys.exit(0)

t = open(sys.argv[1], encoding='utf-8').read()
m = re.search(r'DOM:\s*([A-ZÆØÅ ]+)', t)
dom = m.group(1).strip() if m else '?'
kort = t[m.end():m.end() + 900] if m else t[:900]
kort = kort.split('# FIL:')[0].strip().replace('\n', ' / ')
print('DOM', dom, '|', kort[:700])
if dom.startswith('LIGNER') and 'IKKE' not in dom:
    sys.exit(3)

filer = re.findall(r'# FIL:[ \t]*(\S+)[ \t]*\n(.*?)\n[ \t]*# SLUTT FIL', t, flags=re.S)
if not filer:
    print('INGEN FILER I SVARET')
    sys.exit(4)

klare = []
for navn, kode in filer:
    if navn not in STI:
        print('UKJENT FIL', navn)
        sys.exit(2)
    sti = STI[navn]
    kode = kode.rstrip() + '\n'
    gammel = open(sti, encoding='utf-8').read() if os.path.exists(sti) else ''
    if len(kode) < float(os.environ.get('MINANDEL', '0.6')) * len(gammel):
        print('FOR KORT', navn, len(kode), 'mot', len(gammel))
        sys.exit(2)
    ny = sti + '.ny'
    open(ny, 'w', encoding='utf-8').write(kode)
    try:
        py_compile.compile(ny, doraise=True)
    except Exception as e:
        print('KOMPILERER IKKE', navn, str(e)[:300])
        sys.exit(2)
    klare.append((navn, sti, ny, len(kode.splitlines())))

for navn, sti, ny, n in klare:
    os.path.exists(sti) and shutil.copy(sti, sti + '.forrige')
    os.replace(ny, sti)
    print('I BRUK', navn, n, 'linjer')
json.dump([k[1] for k in klare], open(HUSK, 'w'))
