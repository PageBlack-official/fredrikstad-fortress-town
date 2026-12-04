#!/usr/bin/env python3
"""Teksturproeven (Vegar 03.12 09:19): veggmateriale per hus fra Geminis lesing av Street View-bildene (gemini-test/skjema/).
Flertallet per hus vinner; uavgjort og «ukjent» gir ingen linje. -> gemini-ligner/kilder/vegg-materiale.json"""
import collections, glob, json, os
T = os.path.expanduser('~/sot-maskin/gemini-test'); G = os.path.expanduser('~/sot-maskin/gemini-ligner')
NAVN = {'panel': 'panel', 'pusset mur': 'puss', 'tegl': 'tegl'}
per = collections.defaultdict(collections.Counter)
for f in glob.glob(os.path.join(T, 'skjema', '*.json')):
    try:
        d = json.load(open(f, encoding='utf8'))
    except Exception:
        continue
    s = d.get('skjema') if isinstance(d.get('skjema'), dict) else {}
    m = NAVN.get(str(s.get('materiale') or '').lower().strip())
    if m:
        per[os.path.basename(f)[:-5].rsplit('-', 1)[0]][m] += 1
hus = {}
for i, c in sorted(per.items()):
    t = c.most_common(2)
    if len(t) == 1 or t[0][1] > t[1][1]:
        hus[i] = t[0][0]
json.dump(dict(kilde='Gemini-lesing av Street View-bildene (gemini-test/skjema/, feltet materiale), flertall per hus. Lest, ikke kontrollert.',
               laget='2026-12-03', hus=hus), open(os.path.join(G, 'kilder', 'vegg-materiale.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('VEGG-MATERIALE', len(hus), 'hus', collections.Counter(hus.values()).most_common(), 'uavgjort', len(per) - len(hus))
