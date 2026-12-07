"""Byggeår fra SEFRAK på alle hus som har tidfesting (PAG-2116 del E, 07.12.2026).

    python3 verktoy/sefrak_aar.py          skriver kilder/bygg-innhold.json, skriver tall og hoppede hus
    python3 verktoy/sefrak_aar.py --tørr   bare tall

Kilde: SEFRAK-postene for Gamlebyen (api.ra.no, hentet 22.11.2026, kilder/arkiv/sefrak-gamlebyen-22112026.json), feltet
`tidsangivelse` (25-årsperiode, noen ganger et århundre). Vises som periode, «1775–1799».
- Hus som alt har byggeår (fra en kilde med eksakt år eller en annen kilde), beholder det. Verktøyet rører bare tomme felt og
  sine egne (note starter med «SEFRAK tidsangivelse»), så det kan kjøres om igjen.
- Et bygg kan ha flere SEFRAK-poster (hoved- og sidebygning, uthus). Er de enige, brukes perioden. Er de uenige, brukes
  hovedbygningens (objektnavn «HOVEDBYGNING …», eller den eneste posten som ikke er side- eller uthus). Ellers står feltet tomt,
  og huset står i lista over hoppede.
"""
import json, os, sys, collections

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEFRAK = os.path.join(ROT, 'kilder', 'arkiv', 'sefrak-gamlebyen-22112026.json')
INNHOLD = os.path.join(ROT, 'kilder', 'bygg-innhold.json')
URL = 'https://api.ra.no/sefrak_kartverket/collections/sefrakbygninger/items?f=json&limit=1000&bbox=10.940,59.196,10.966,59.212'
DATO = '2026-11-22'
EGEN = 'SEFRAK tidsangivelse'
SIDE = ('SIDEBYGNING', 'UTHUS', 'STABBUR', 'GARASJE', 'VEDSKJUL', 'BRYGGERHUS', 'LØE', 'SKUR', 'DO ', 'DASS')


def periode(t):
    return t.replace('-', '–')


def velg(poster):
    """(post, grunn) eller (None, grunn)."""
    med = [p for p in poster if p.get('tidsangivelse')]
    if not med:
        return None, 'ingen tidsangivelse'
    if len({p['tidsangivelse'] for p in med}) == 1:
        return med[0], 'én periode'
    hoved = [p for p in med if (p.get('objektnavn') or '').upper().startswith('HOVEDBYGNING')]
    if len(hoved) == 1:
        return hoved[0], 'hovedbygningen'
    ikke_side = [p for p in med if not (p.get('objektnavn') or '').upper().startswith(SIDE)]
    if len(ikke_side) == 1:
        return ikke_side[0], 'eneste post som ikke er side- eller uthus'
    return None, 'uenige poster uten én hovedbygning: ' + '; '.join(f"{p.get('objektnavn')} {p['tidsangivelse']}" for p in med)


def main():
    tørr = '--tørr' in sys.argv
    per = collections.defaultdict(list)
    for f in json.load(open(SEFRAK, encoding='utf8'))['features']:
        per[f['properties']['bygningsnummer']].append(f['properties'])
    bygg = json.load(open(os.path.join(ROT, 'data', 'bygg.json'), encoding='utf8'))
    doc = json.load(open(INNHOLD, encoding='utf8'))
    hus = doc['hus']

    def har_aar(id_):
        v = hus.get(id_, {}).get('byggeaar', {})
        return bool(v.get('verdi'))
    før = sum(1 for x in bygg if har_aar(x['id']))
    lagt, beholdt, hoppet, grunner = 0, 0, [], collections.Counter()
    for x in bygg:
        bn = [m['bygningsnummer'] for m in x.get('matrikkel', []) if m.get('bygningsnummer')]
        poster = [p for n in bn for p in per.get(n, [])]
        if not poster:
            continue
        h = hus.get(x['id'])
        gammel = (h or {}).get('byggeaar') or {}
        egen = gammel.get('verdi') and all(str(k.get('note', '')).startswith(EGEN) for k in gammel.get('kilder', []))
        if gammel.get('verdi') and not egen:
            beholdt += 1
            continue
        p, grunn = velg(poster)
        if p is None:
            hoppet.append((x['id'], x.get('navn'), grunn))
            continue
        grunner[grunn] += 1
        if h is None:
            h = hus[x['id']] = {'bygningsnummer': p['bygningsnummer'], 'navn': {'verdi': None, 'kilder': []},
                                'byggeaar': {'verdi': None, 'kilder': []}, 'historie': {'verdi': None, 'kilder': []},
                                'bruk_i_dag': {'verdi': None, 'kilder': []}, 'status': 'delvis'}
        h['byggeaar'] = {'verdi': periode(p['tidsangivelse']), 'kilder': [{
            'adresse': URL, 'dato': DATO,
            'note': f"{EGEN} {p['tidsangivelse']}, sefrakId {p.get('sefrakId')}, «{p.get('objektnavn')}» ({grunn}). "
                    f"Samme post i Kulturminnesøk (Riksantikvaren)."}]}
        if h.get('status') == 'tom':
            h['status'] = 'delvis'
        lagt += 1
    etter = sum(1 for x in bygg if har_aar(x['id']))
    print(f'hus i data/bygg.json: {len(bygg)}; med byggeår før {før}, etter {etter}')
    print(f'SEFRAK lagt inn {lagt} ({dict(grunner)}), beholdt annen kilde {beholdt}, hoppet {len(hoppet)}')
    for i in hoppet:
        print('  hoppet', *i)
    if not tørr:
        with open(INNHOLD, 'w', encoding='utf8') as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
