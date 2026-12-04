"""Vakt c i rask.sh (PAG-1738, Fable 22.11 09:29): ingen tak- eller veggfarge endres uten ny kilde i arket.

  python3 verktoy/fargevakt.py <forrige /rask index.html> <ny ut/enkel/index.html>

Sammenligner fargene hus for hus (samme mønster som teknisk-veikart/drift/fargediff.py). Et hus som finnes i begge byggene og
har endret tak- eller veggfarge, er godtatt bare når
  1) arket (kilder/husark/<id>.json), bygg-merknadene eller Vegars dom er endret siden kilden det forrige bygget viser
     (hjørnestemplet «rask · kilde <hash>», ellers meta kilde), og
  2) feltet har en kilde i arket med klasse dokument/husark/maalt/tegning/foto/dom (godkjent ark: felt_kilder.<felt>;
     ellers tegning.kilder.<felt>; Vegars dom: alltid kildet).
Ellers STOPP (utgang 1) med hus, felt, før -> etter og grunnen. Nye og fjernede hus telles, men stopper ikke.
"""
import json, os, re, subprocess, sys

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT)
R = re.compile(r'\{"id":"([^"]+)"[^{}]*?"tak":\[(\d+),(\d+),(\d+)\],"vegg":\[(\d+),(\d+),(\d+)\]')
KILDET = ('dokument', 'husark', 'maalt', 'tegning', 'foto', 'dom')


def farger(sti):
    s = open(sti, encoding='utf8', errors='ignore').read()
    d = {m.group(1): dict(tak=tuple(map(int, m.group(2, 3, 4))), vegg=tuple(map(int, m.group(5, 6, 7)))) for m in R.finditer(s)}
    m = re.search(r'rask · kilde ([0-9a-f]{7,40})', s) or re.search(r'name="kilde" content="([0-9a-f]{7,40})"', s)
    return d, (m.group(1) if m else None)


def git(*a):
    p = subprocess.run(['git', '-C', ROT, *a], capture_output=True, text=True)
    return p.returncode, p.stdout


def main(gml, ny):
    a, sist = farger(gml)
    b, _ = farger(ny)
    endret = [(k, f) for k in a if k in b for f in ('tak', 'vegg') if a[k][f] != b[k][f]]
    kode, ut = git('cat-file', '-t', sist or 'x')
    if not sist or kode != 0:
        print(f'vakt c: STOPP: forrige bygg har ingen kilde-commit jeg finner i repoet ({sist}); kan ikke se om arkene er endret')
        return 1
    _, filer = git('diff', '--name-only', f'{sist}..HEAD', '--', 'kilder/husark', 'kilder/bygg-merknader.json', 'verktoy/rett/del_a_frys.json')
    filer = set(filer.split())
    import datalag
    dom = datalag.dom_hus()
    stopp, godtatt = [], []
    for k, f in endret:
        sti = f'kilder/husark/{k}.json'
        ark = json.load(open(os.path.join(ROT, sti), encoding='utf8')) if os.path.exists(os.path.join(ROT, sti)) else {}
        if k in dom:
            kl, endr = 'dom', 'verktoy/rett/del_a_frys.json' in filer or sti in filer
        elif (ark.get('godkjent') or {}).get('ja'):
            fk = (ark.get('felt_kilder') or {}).get(f)
            kl, endr = ('husark' if fk else 'ukjent'), sti in filer
        else:
            kl = ((ark.get('tegning') or {}).get('kilder') or {}).get(f, {}).get('klasse', 'ukjent')
            T = ark.get('tillegg') or {}
            if T.get(f):                      # farge lagt oppå tegningen i arkets tillegg (PAG-1789, pb-30): tilleggets egen klasse
                kl = T.get(f + '_klasse', 'ukjent')
            endr = sti in filer
        linje = f"{k} {ark.get('navn') or ''} {f} {a[k][f]} -> {b[k][f]} (klasse {kl}, arket {'endret' if endr else 'uendret'} siden {sist})"
        (godtatt if (endr and kl in KILDET) else stopp).append(linje)
    nye, borte = len(set(b) - set(a)), len(set(a) - set(b))
    print(f'vakt c: {len(a)}/{len(b)} hus, {len({k for k, _ in endret})} med endret farge: {len(godtatt)} felt med ny kilde i arket, '
          f'{len(stopp)} uten; {nye} nye, {borte} borte (mot kilde {sist})')
    for l in godtatt:
        print('  godtatt', l)
    for l in stopp:
        print('  STOPP  ', l)
    return 1 if stopp else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2]))
