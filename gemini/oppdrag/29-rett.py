#!/usr/bin/env python3
"""Tre rettelser i Geminis oppdrag/29-tekstur.py, funnet ved gjennomlesing foer kjoring (03.12):
1) stien til vegg-materiale.json pekte utenfor repoet (ROT/../../gemini-ligner); 2) TEKSTUR ble ikke eksportert fra 00_oppsett.js;
3) userData.opt i mat() manglet panel/puss, saa husark-hus (fargeattributt) fikk aldri flagget."""
import os
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '29-tekstur.py')
s = open(f, encoding='utf8').read()
if 'RETTET 03.12' in s:
    print('29-tekstur.py: allerede rettet'); raise SystemExit(0)
a1 = "os.path.join(os.path.abspath(os.path.join(ROT, '..', '..', 'gemini-ligner')), 'kilder', 'vegg-materiale.json')"
assert s.count(a1) == 1, 'sti'
s = s.replace(a1, "os.path.join(ROT, 'kilder', 'vegg-materiale.json')")
a2 = '''    out = assert_replace(src, anchor, replacement, 1, "00_oppsett.js")
    return out, 1'''
assert s.count(a2) == 1, 'eksport'
s = s.replace(a2, '''    out = assert_replace(src, anchor, replacement, 1, "00_oppsett.js")
    out = assert_replace(out, "STIL, TEX_VANN,", "STIL, TEKSTUR, TEX_VANN,", 1, "00 eksport")   # RETTET 03.12
    return out, 2''')
a3 = '''    out = assert_replace(out, a6, r6, 1, "05 frag panel/puss")
    changes += 1'''
assert s.count(a3) == 1, 'opt'
s = s.replace(a3, a3 + '''
    out = assert_replace(out, "tegl:!!opt.tegl, forv:!!opt.forv};", "tegl:!!opt.tegl, forv:!!opt.forv, panel:!!(TEKSTUR&&opt.panel), puss:!!(TEKSTUR&&opt.puss)};", 1, "05 userData.opt")   # RETTET 03.12
    changes += 1''')
open(f, 'w', encoding='utf8').write(s)
print('29-tekstur.py: 3 rettelser lagt inn')
