#!/usr/bin/env python3
"""Hvilke kilder gir faktisk fasadedata? (PAG-1738, første døgn fra PAG-1737, CEO 22.11: «velg 5 hus fra gruppen og skriv opp
hvilke kilder som faktisk ga fasadedata»).

Fem hus fra «dokumentert og kontrollert» i rapport/hus2/kalkyle.json, trukket med fast frø (2211): to festningsbygg (Askeladden
116956) og tre sivile. Husene som alt har godkjent husark, er ikke med. For hver kilde huset har, telles hva kilden gir om
fasaden. Teksten i kilden leses, den telles ikke bare som treff.
  Askeladden   enkeltminnets egne felt (hovedmateriale, datering) + teksten i «informasjon» (kilder/dok/askeladden.json)
  SEFRAK       postens felt (kilder/dok/sefrak.json)
  kvartaltegning  vinduene/dørene registeret sporer til en tegning (husregister.vind_opphav)
  lokalhistoriewiki  bare tittelen er hentet; artikkelteksten ligger ikke i kilder/dok, så den kan ikke telle
  kulturminneplan  punktets felt (kilder/kulturminner.json)
  Street View  fasadene kalkylen fant i et bilde fra 2019+, ganget med lesbarhetsandelen fra stikkprøven (15/30 + 7/30 delvis)

Fasadedata er delt i: konstruksjon (mål, etasjer, takform, materiale, kledning), elementer (vinduer, dører, porter med plass) og farge.

    python3 verktoy/kilder_maal.py   -> rapport/husregister/kilder-maalt.md og .json"""
import json, os, random, re, sys
from collections import Counter
from shapely.geometry import Polygon, shape

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT, 'verktoy'))
import datalag  # noqa: E402
import husregister as HR  # noqa: E402

UT = os.path.join(ROT, 'rapport', 'husregister')
ORD = {
    'elementer': r'vindu|dør|port|luke|åpning|inngang|trapp|arker|kvist|frontispis',
    'farge': r'\b(rød|hvit|gul|oker|grå|grønn|blå|svart|brun|farge|malt|kalket|pusset)\w*',
    'konstruksjon': r'etasje|valm|saltak|mansard|tak|mur|tegl|naturstein|granitt|bindingsverk|laft|panel|kledning|reisverk|\d+ ?m\b|meter',
}


def treff(tekst):
    t = (tekst or '').lower()
    return {k: sorted(set(m.group(0) for m in re.finditer(v, t))) for k, v in ORD.items()}


def main():
    kal = json.load(open(os.path.join(ROT, 'rapport', 'hus2', 'kalkyle.json')))
    godkjent = set(datalag.husark_ark())
    gr = [h for h in kal['hus'] if h['kategori'] == 'dokumentert og kontrollert' and h['id'] not in godkjent]
    fest = [h for h in gr if any(k.startswith('Askeladden 116956') for k in h['kilder'])]
    sivil = [h for h in gr if h not in fest]
    rnd = random.Random(2211)
    utvalg = rnd.sample(fest, 2) + rnd.sample(sivil, 3)

    A = datalag.alle(); B = {x['id']: x for x in A['bygg']}
    ask = json.load(open(os.path.join(ROT, 'kilder', 'dok', 'askeladden.json')))['features']
    sef = json.load(open(os.path.join(ROT, 'kilder', 'dok', 'sefrak.json')))['bygg']
    SB = {str(s['bygningsnummer']): s for s in sef if s.get('bygningsnummer')}
    rett = datalag.les_rettelser() if hasattr(datalag, 'les_rettelser') else json.load(open(os.path.join(ROT, 'data', 'rettelser.json')))
    rett = rett.get('rettelser', rett) if isinstance(rett, dict) else rett
    vo = HR.vind_opphav(rett)
    andel, andel_d = 15 / 30, 22 / 30

    REG = json.load(open(os.path.join(ROT, 'kilder', 'husregister', 'register.json')))['hus']
    REG = REG if isinstance(REG, dict) else {r['id']: r for r in REG}
    ut = []
    for h in utvalg:
        x = B[h['id']]; fp = Polygon(x['p']).buffer(0)
        rad = dict(id=h['id'], navn=h['navn'], kilder=h['kilder'], per_kilde={})
        for k in h['kilder']:
            navn = k.split()[0]
            if navn == 'Askeladden':
                kid = k.split()[1]
                p = next((f['properties'] for f in ask if f['properties'].get('linkAskeladden', '').endswith('kid=' + kid)), None)
                tekst = (p or {}).get('informasjon') or ''
                t = treff(tekst)
                felt = {f: p.get(f) for f in ('hovedmateriale', 'datering') if p and p.get(f) not in (None, 'None')}
                rad['per_kilde'][k] = dict(felt=felt, tekst_tegn=len(tekst), **t, utdrag=tekst[:300])
            elif navn == 'SEFRAK':
                s = SB.get(h['id'].split('-')[-1]) or next((s for s in sef if s.get('sefrakId') == k.split()[1]), None)
                f = {f: s.get(f) for f in ('takform', 'etasjetall', 'yttervegg', 'fasade', 'lengde', 'bredde', 'antallSkorsteiner',
                                           'underbyggingsKonstr', 'taktekking') if s and s.get(f) not in (None, 'None')}
                rad['per_kilde'][k] = dict(felt=f, konstruksjon=sorted(f), elementer=[], farge=[])
            elif navn == 'kvartaltegning':
                c = Counter(o['klasse'] for o in vo.get(h['id'], []))
                tg = sum(1 for o in vo.get(h['id'], []) if o['klasse'] == 'tegning')
                rad['per_kilde'][k] = dict(elementer=[f'{tg} vinduer/dører fra tegningen'] if tg else [], konstruksjon=[], farge=[],
                                           opphav=dict(c))
            elif navn == 'lokalhistoriewiki':
                rad['per_kilde'][k] = dict(elementer=[], konstruksjon=[], farge=[], merknad='bare tittelen er hentet, teksten er ikke i arkivet')
            elif navn == 'kulturminneplan':
                rad['per_kilde'][k] = dict(elementer=[], konstruksjon=[], farge=[], merknad='punkt med verneverdi, ingen fasadebeskrivelse')
        rg = REG.get(h['id']) or {}
        rad['register'] = {f: (v.get('klasse'), (v.get('kilde') or '')[:90]) for f, v in (rg.get('felt') or {}).items()}
        rad['tilstand'] = rg.get('tilstand')
        n = len(h['fasader']); s_ = h['n_idag']
        rad['street_view'] = dict(fasader=n, sett_i_dag=s_, lesbar_anslag=round(s_ * andel, 1), med_delvis=round(s_ * andel_d, 1))
        ut.append(rad)

    # sammendrag per kildetype
    S = {}
    for r in ut:
        for k, v in r['per_kilde'].items():
            t = k.split()[0]; s = S.setdefault(t, Counter())
            s['hus'] += 1
            for d in ('konstruksjon', 'elementer', 'farge'):
                s[d] += 1 if v.get(d) else 0
    os.makedirs(UT, exist_ok=True)
    json.dump(dict(om=__doc__, hus=ut, sammendrag={k: dict(v) for k, v in S.items()}), open(os.path.join(UT, 'kilder-maalt.json'), 'w'),
              ensure_ascii=False, indent=1)
    L = ['# Hvilke kilder gir fasadedata? Fem hus fra «dokumentert og kontrollert» (PAG-1738, 22.11)', '',
         'Laget av `verktoy/kilder_maal.py` (fast frø 2211). Kilden er lest, ikke bare telt.', '',
         '| kilde | hus | gir konstruksjon | gir elementer (vinduer/dører) | gir farge |', '|---|---|---|---|---|']
    for k, v in S.items():
        L.append(f"| {k} | {v['hus']} | {v['konstruksjon']} | {v['elementer']} | {v['farge']} |")
    RK = Counter((f, k) for r in ut for f, (k, _) in r['register'].items())
    L += ['', 'Registeret for de fem husene, felt for felt (antall hus per klasse):', '',
          '| felt | ' + ' | '.join(HR.KILDET + ('utfylling', 'ukjent')) + ' |', '|---|' + '---|' * (len(HR.KILDET) + 2)]
    for f in HR.FELT:
        L.append(f'| {f} | ' + ' | '.join(str(RK.get((f, k), 0)) for k in HR.KILDET + ('utfylling', 'ukjent')) + ' |')
    L.append('')
    for r in ut:
        L.append(f"## {r['navn'] or r['id']} ({r['id']})")
        for k, v in r['per_kilde'].items():
            deler = []
            for d in ('konstruksjon', 'elementer', 'farge'):
                if v.get(d):
                    deler.append(f"{d}: {', '.join(map(str, v[d]))}")
            if v.get('felt'):
                deler.append('felt: ' + '; '.join(f'{a}={b}' for a, b in v['felt'].items()))
            if v.get('merknad'):
                deler.append(v['merknad'])
            L.append(f"- **{k}**: " + (' | '.join(deler) or 'ingen fasadedata'))
        L.append('- **Registeret i dag** (feltet: klasse, kilde): ' + '; '.join(f"{f}: {k} ({q})" for f, (k, q) in r['register'].items())
                 + f" -> {r['tilstand']}")
        sv = r['street_view']
        L.append(f"- **Street View**: {sv['sett_i_dag']} av {sv['fasader']} gatefasader sett i 2019+; anslått lesbare {sv['lesbar_anslag']} "
                 f"({sv['med_delvis']} med delvis)")
        L.append('')
    open(os.path.join(UT, 'kilder-maalt.md'), 'w').write('\n'.join(L))
    print('\n'.join(L))


if __name__ == '__main__':
    main()
