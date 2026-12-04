#!/usr/bin/env python3
# Sammenligner Geminis skjema (skjema/*.json) med fasiten i husarkene. Skriver en kort tabell.
import json, glob, os, re
ARK = os.path.expanduser('~/sot-maskin/rask-samlet/kilder/husark')
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skjema', '*.json'))):
    r = json.load(open(f)); s = r.get('skjema') or {}
    navn = os.path.splitext(os.path.basename(f))[0]
    m = re.match(r'(bnr-\d+(?:-\d+)?)-(.+)$', navn)
    hid, merke = (m.group(1), m.group(2)) if m else (navn, '')
    ark = os.path.join(ARK, hid + '.json')
    if not os.path.exists(ark):
        print(navn, '| ingen husark'); continue
    d = json.load(open(ark)); hus = d.get('hus', {})
    kjerne = re.sub(r'[hk]$', '', merke)
    fas = [x for x in d.get('fasader', []) if re.search(r'\b' + re.escape(kjerne) + r'[hk]?\b', x.get('bilde') or '')]
    el = [e for x in fas for e in x.get('elementer', [])]
    fv = sum(1 for e in el if e.get('form') == 'vindu'); fd = sum(1 for e in el if e.get('form') == 'dor')
    gv = sum(s.get('vinduer_per_etasje') or []) + (s.get('vinduer_i_taket') or 0)
    vg, vf = s.get('veggfarge_rgb'), hus.get('vegg')
    avst = round(sum((a - b) ** 2 for a, b in zip(vg, vf)) ** 0.5) if vg and vf and len(vg) == 3 else None
    print(navn, '|', (d.get('navn') or '')[:28], '| godkjent', (d.get('godkjent') or {}).get('ja'), '| fasader', len(fas),
          '| vinduer G', gv, 'F', fv, '| dorer G', s.get('dorer'), 'F', fd,
          '| tak G', s.get('takform'), 'F', (hus.get('takform') or {}).get('form'), '| fargeavstand', avst, '|', r.get('sek'), 's')
