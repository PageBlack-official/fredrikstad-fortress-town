#!/usr/bin/env python3
# Gjor Geminis skjema (skjema/<id>-v<vegg>.json) om til merknader i formatet verktoy/bygg_merknader.py leser.
# Bruk: python3 skjema-til-merknad.py <skudd.json> > merknader-gemini.json
# Regel (Vegar 29.11): det skal ligne. Vinduer i jevn rytme etter antall per etasje, dora paa bakken, usikkert folger med som tekst.
import json, glob, os, re, sys, statistics
HER = os.path.dirname(os.path.abspath(__file__))
skudd = {(s['id'], int(s['vegg'])): s for s in json.load(open(sys.argv[1]))}
U = {'venstre': 0.2, 'midt': 0.5, 'hoyre': 0.8, 'høyre': 0.8}
hus = {}
for f in sorted(glob.glob(os.path.join(HER, 'skjema', '*.json'))):
    r = json.load(open(f)); s = r.get('skjema')
    m = re.match(r'(.+)-v(\d+)$', os.path.splitext(os.path.basename(f))[0])
    if not s or not m or (m.group(1), int(m.group(2))) not in skudd:
        continue
    hid, vegg = m.group(1), int(m.group(2)); sk = skudd[(hid, vegg)]
    h = hus.setdefault(hid, {'id': hid, 'kilde': 'Gemini-appen leste Street View-bilde (' + str(sk.get('dato')) + '), 29.11.2026', 'grunn': 'ligner: lest fra bilde, vinduer i jevn rytme', 'vegg': [], '_farger': [], '_usikkert': []})
    rader = [int(n) for n in (s.get('vinduer_per_etasje') or []) if isinstance(n, (int, float))]
    v = {'side': sk['vender'], 'rader': rader}
    if isinstance(sk.get('a'), list) and isinstance(sk.get('b'), list):
        v['ved'] = [round((sk['a'][0] + sk['b'][0]) / 2, 2), round((sk['a'][1] + sk['b'][1]) / 2, 2)]
    if (s.get('dorer') or 0) > 0:
        v['dorer'] = [{'u': U.get(str(s.get('dor_plassering')), 0.5), 'typ': 1, 'b': 1.0, 'h': 2.1}]
    if sum(rader) > 0 or v.get('dorer'):
        h['vegg'].append(v)
    fg = s.get('veggfarge_rgb')
    if isinstance(fg, list) and len(fg) == 3:
        h['_farger'].append(fg)
    if s.get('usikkert'):
        h['_usikkert'].append(sk['vender'] + ': ' + (s['usikkert'] if isinstance(s['usikkert'], str) else ', '.join(map(str, s['usikkert']))))
ut = []
for h in hus.values():
    if h['_farger']:
        h['sett'] = {'vegg': [int(statistics.median(c[i] for c in h['_farger'])) for i in range(3)], 'farge_kilde': 'Gemini fra Street View'}
    if h['_usikkert']:
        h['usikkert'] = h['_usikkert']
    del h['_farger'], h['_usikkert']
    if not h['vegg']:
        del h['vegg']
    ut.append(h)
json.dump(ut, sys.stdout, ensure_ascii=False, indent=1)
