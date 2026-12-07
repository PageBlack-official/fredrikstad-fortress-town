"""Deler eldre historietekster (streng) i {kort ≤ 280, lang} uten å endre innholdet (PAG-2116 del F, 07.12.2026).

    python3 verktoy/del_historie.py [--tørr]

kort = de første hele setningene som får plass i 280 tegn, ordrett. lang = hele teksten, ordrett. Tekster på 280 tegn eller
mindre får bare kort. Setningsgrense: punktum, spørsmålstegn eller utropstegn fulgt av mellomrom og stor bokstav/siffer, men
ikke etter forkortelser (St., ca., nr. …) eller et ordenstall.
"""
import json, os, re, sys

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INNHOLD = os.path.join(ROT, 'kilder', 'bygg-innhold.json')
FORK = {'st', 'ca', 'nr', 'f.eks', 'bl.a', 'dvs', 'ev', 'mfl', 'osv', 'jf', 'kap', 'pr', 'dr', 'sr', 'kr', 'mr', 'gnr', 'bnr', 'ca', 'o.l', 'd.v.s', 'e.l', 'm.m', 'evt', 'iflg', 'gt', 'adm', 'ltn', 'kapt', 'oblt', 'gen'}
MAKS = 280


def setninger(t):
    ut, start = [], 0
    for m in re.finditer(r'[.!?]["»”)]?\s+(?=[A-ZÆØÅ0-9«"])', t):
        forut = re.search(r'(\S+)$', t[start:m.start() + 1])
        ord_ = forut.group(1).rstrip('.').lower() if forut else ''
        if ord_ in FORK or re.fullmatch(r'\d{1,2}', ord_) or re.fullmatch(r'[a-zæøå]', ord_):
            continue
        ut.append(t[start:m.end()])
        start = m.end()
    ut.append(t[start:])
    return ut


def kort_av(t):
    s, kort = setninger(t), ''
    for x in s:
        if len((kort + x).rstrip()) > MAKS:
            break
        kort += x
    return kort.rstrip()


def main():
    doc = json.load(open(INNHOLD, encoding='utf8'))
    n, uten = 0, []
    for id_, h in doc['hus'].items():
        v = (h.get('historie') or {}).get('verdi')
        if not isinstance(v, str):
            continue
        if len(v) <= MAKS:
            h['historie']['verdi'] = {'kort': v}
        else:
            k = kort_av(v)
            if not k:
                uten.append(id_)
                continue
            assert v.startswith(k)
            h['historie']['verdi'] = {'kort': k, 'lang': v}
        n += 1
        print(f'{id_} {len(v)} -> kort {len(h["historie"]["verdi"]["kort"])}: {h["historie"]["verdi"]["kort"]}')
    print(f'delt {n}; første setning over {MAKS} tegn (ikke delt): {uten}')
    if '--tørr' not in sys.argv:
        with open(INNHOLD, 'w', encoding='utf8') as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
