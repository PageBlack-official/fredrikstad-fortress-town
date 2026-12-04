"""Fargene huset hadde i kartet før registeret (PAG-1738, Fable 22.11 09:29: «husarket arver ALLE verdier huset hadde før»).

  python3 verktoy/farge_arv.py <kart.html> <kilde-commit>   skriver kilder/husregister/farge-arv.json

En farge som er utfylling (nabohuset, fargeregelen uten avlesning), tegnes som den sto i dette bygget, ikke regnet på nytt:
nabohusregelen gir en annen farge når naboen endres (pb-23 etter delingen av bnr-193867936), og det er en endring uten kilde.
Fila skrives én gang fra /rask cf9571d (kilde 90467ee), det siste bygget før kartet ble tegnet fra arkene. Byttes bare ut av en
ny kilde med høyere rang i arket.
"""
import json, os, re, sys

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = re.compile(r'\{"id":"([^"]+)"[^{}]*?"tak":\[(\d+),(\d+),(\d+)\],"vegg":\[(\d+),(\d+),(\d+)\]')
UT = os.path.join(ROT, 'kilder', 'husregister', 'farge-arv.json')


def fra_html(sti):
    s = open(sti, encoding='utf8', errors='ignore').read()
    return {m.group(1): dict(tak=list(map(int, m.group(2, 3, 4))), vegg=list(map(int, m.group(5, 6, 7)))) for m in R.finditer(s)}


def les():
    return json.load(open(UT, encoding='utf8')) if os.path.exists(UT) else {'hus': {}}


if __name__ == '__main__':
    html, kilde = sys.argv[1], sys.argv[2]
    hus = fra_html(html)
    json.dump(dict(kilde=f'kartet før registeret: /rask, kilde {kilde} (det siste bygget før kartet ble tegnet fra arkene)',
                   hus=hus), open(UT, 'w', encoding='utf8'), ensure_ascii=False, indent=0, sort_keys=True)
    print(f'{len(hus)} hus skrevet til {os.path.relpath(UT, ROT)}')
