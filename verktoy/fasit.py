#!/usr/bin/env python3
"""Fasit: sikkerhetsnett for kartdataene (pakke 3A, 03.12). Tegner ingenting.

    ~/sot-maskin/py/bin/python verktoy/fasit.py lag     skriver kilder/fasit/bygg.json
    ~/sot-maskin/py/bin/python verktoy/fasit.py sjekk   sammenligner nå mot fila; returkode 0 når ingenting er endret

Dataene er de samme som kartet tegner: datalag.alle() og deretter målt-laget fra bygg_maalt._anvend_maalinger, med samme
miljø som ../gemini-test/bygg-ark.sh (MAALT=../gemini-test/maalt-inn, MAALT_TVING fra tving-ider.txt) når MAALT ikke er satt.
Vegg-loggen bygg_maalt skriver, går til en midlertidig fil, så ingenting i gemini-test endres.

Fingeravtrykket er per bygg-id og per felt: omriss, hoyde, tak, veggfarge, takfarge, vinduer/dører per vegg, trapper, deler,
tillegg (markiser, møbler, geiter) og «annet» (alle andre felt, så ingen endring slipper forbi).
"""
import contextlib
import copy
import hashlib
import io
import json
import math
import os
import sys
import tempfile

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEST = os.path.join(os.path.dirname(ROT), 'gemini-test')
FIL = os.path.join(ROT, 'kilder', 'fasit', 'bygg.json')
for _s in (ROT, os.path.join(ROT, 'verktoy')):
    if _s not in sys.path:
        sys.path.insert(0, _s)

FELT = {
    'omriss': ('p',),
    'hoyde': ('h', 'th', 'ph', 'tegnet_h'),
    'tak': ('tak2', 'gavl2', 'takform', 'r', 'rf', 'tk', 'takakse', 'arker', 'piper', 'takvinduer', 'frontispiser', '_knekk',
            'flatt', 'tak_forvitret'),
    'veggfarge': ('vegg', 'veggs', 'karm_farge', 'dor_farge', 'sokkel', 'baand', 'vegg_panel', 'vegg_puss', 'vegg_tegl',
                  'vegg_tegl_lest', 'veggfelt', 'fasadefelt', 'gesims'),
    'takfarge': ('tak', 'taks'),
    'trapper': ('trapper',),
    'deler': ('deler', 'floyer', 'arkader', 'balkong', 'plattform', 'ramper', 'atrium', 'bunn', 'fot', 'glass'),
    'tillegg': ('markiser', 'mobler', 'geiter'),
    'skjul': ('skjul', 'del_av', 'innlagt_i'),
}
BRUKT = {k for v in FELT.values() for k in v} | {'vind', 'id'}
TYPE = {0: 'vindu', 1: 'dor', 2: 'port'}


def miljo():
    """Samme miljø som ../gemini-test/bygg-ark.sh, når det ikke er satt fra før."""
    if not os.environ.get('MAALT'):
        os.environ['MAALT'] = os.path.join(TEST, 'maalt-inn')
        tv = os.path.join(TEST, 'tving-ider.txt')
        if 'MAALT_TVING' not in os.environ and os.path.exists(tv):
            os.environ['MAALT_TVING'] = open(tv, encoding='utf8').read().strip()


def endelige_data(stille=True, med_foer=False):
    """Dataene kartet tegner: datalag.alle() + målt-laget (som bygg_maalt.main før bygg.py), uten å skrive noe i gemini-test.
    med_foer=True gir (før målt-laget, etter, logg) i stedet for (etter, logg)."""
    miljo()
    import bygg_maalt as BM
    tmp = tempfile.NamedTemporaryFile(prefix='fasit-vegglogg-', suffix='.log', delete=False).name
    BM._vegglogg_sti = lambda: tmp
    ut = io.StringIO()
    try:
        foer = BM._REAL_ALLE(raa=False)
        with contextlib.redirect_stdout(ut) if stille else contextlib.nullcontext():
            data = BM._anvend_maalinger(copy.deepcopy(foer))
    finally:
        try:
            os.remove(tmp)
        except OSError:
            pass
    return (foer, data, ut.getvalue()) if med_foer else (data, ut.getvalue())


def ren(v):
    """JSON-trygg kopi med tall rundet til 4 desimaler (np.float64 og flytstøy gir ikke falske endringer)."""
    if isinstance(v, dict):
        return {str(k): ren(w) for k, w in sorted(v.items(), key=lambda t: str(t[0]))}
    if isinstance(v, (list, tuple)):
        return [ren(w) for w in v]
    if isinstance(v, bool) or v is None or isinstance(v, str):
        return v
    try:
        f = float(v)
    except (TypeError, ValueError):
        return str(v)
    if math.isnan(f):
        return 'nan'
    r = round(f, 4)
    return int(r) if r == int(r) and abs(r) < 1e15 else r


def avtrykk(v):
    return hashlib.sha1(json.dumps(ren(v), ensure_ascii=False, sort_keys=True).encode('utf8')).hexdigest()[:12]


def vegger(p):
    """Veggene i omrisset: [(a, b)] i rekkefølgen p har (vegg i går fra p[i] til p[i+1])."""
    if not isinstance(p, list) or len(p) < 2:
        return []
    return [(p[i], p[(i + 1) % len(p)]) for i in range(len(p))]


def naermeste_vegg(V, x, y):
    """(vegg-indeks, avstand) for punktet (x, y)."""
    best = (None, 1e9)
    for i, (a, b) in enumerate(V):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dy * dy
        t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((x - a[0]) * dx + (y - a[1]) * dy) / L2))
        d = math.hypot(x - a[0] - t * dx, y - a[1] - t * dy)
        if d < best[1]:
            best = (i, d)
    return best


def vind_per_vegg(x):
    """{vegg-indeks (str): [element, ...]} for vinduer, dører og porter; '-' når huset ikke har omriss."""
    V = vegger(x.get('p'))
    ut = {}
    for v in x.get('vind') or []:
        i = naermeste_vegg(V, v[0], v[1])[0] if V else None
        ut.setdefault('-' if i is None else str(i), []).append(v)
    return ut


def tell(liste):
    t = {'vindu': 0, 'dor': 0, 'port': 0}
    for v in liste:
        k = TYPE.get(int(v[9]) if len(v) > 9 else 0, 'annet')
        t[k] = t.get(k, 0) + 1
    return t


def bygg_avtrykk(x):
    f = {navn: avtrykk({k: x.get(k) for k in nokler}) for navn, nokler in FELT.items()}
    pv = vind_per_vegg(x)
    f['vind'] = {i: avtrykk(liste) for i, liste in sorted(pv.items())}
    f['annet'] = avtrykk({k: v for k, v in x.items() if k not in BRUKT})
    t = tell(x.get('vind') or [])
    return {'felt': f, 'antall': dict(t, trapper=len(x.get('trapper') or []),
                                      vind_per_vegg={i: tell(liste) for i, liste in sorted(pv.items())})}


def lag_fasit(data):
    B = [x for x in data.get('bygg') or [] if isinstance(x, dict)]
    hus = {}
    for n, x in enumerate(B):
        id_ = x.get('id') or f'_plass-{n}'
        hus[id_] = bygg_avtrykk(x)
    synlig = [x for x in B if not x.get('skjul')]
    tellere = {
        'bygg': len(B),
        'bygg_synlige': len(synlig),
        'vinduer': sum(h['antall']['vindu'] for h in hus.values()),
        'dorer': sum(h['antall']['dor'] for h in hus.values()),
        'porter': sum(h['antall']['port'] for h in hus.values()),
        'trapper': sum(h['antall']['trapper'] for h in hus.values()),
    }
    return {'laget_av': 'verktoy/fasit.py', 'miljo': {'MAALT': os.path.relpath(os.environ.get('MAALT', ''), ROT),
                                                      'MAALT_TVING': os.environ.get('MAALT_TVING', '')},
            'rekkefolge': avtrykk([x.get('id') for x in B]), 'tellere': tellere, 'bygg': hus}


def sammenlign(gml, ny):
    """[(id, [felt …])] for bygg som er endret, lagt til eller borte."""
    ut = []
    for id_ in sorted(set(gml['bygg']) | set(ny['bygg'])):
        a, b = gml['bygg'].get(id_), ny['bygg'].get(id_)
        if a is None:
            ut.append((id_, ['NY']))
            continue
        if b is None:
            ut.append((id_, ['BORTE']))
            continue
        felt = [k for k in b['felt'] if k != 'vind' and a['felt'].get(k) != b['felt'][k]]
        va, vb = a['felt'].get('vind', {}), b['felt']['vind']
        felt += [f'vind vegg {i}' for i in sorted(set(va) | set(vb), key=lambda s: (len(s), s)) if va.get(i) != vb.get(i)]
        if felt:
            ut.append((id_, felt))
    return ut


def main(argv):
    if len(argv) < 2 or argv[1] not in ('lag', 'sjekk'):
        print(__doc__)
        return 2
    data, _ = endelige_data()
    ny = lag_fasit(data)
    if argv[1] == 'lag':
        os.makedirs(os.path.dirname(FIL), exist_ok=True)
        with open(FIL, 'w', encoding='utf8') as f:
            json.dump(ny, f, ensure_ascii=False, indent=0, sort_keys=True)
            f.write('\n')
        t = ny['tellere']
        print(f"fasit skrevet: {os.path.relpath(FIL, ROT)}  bygg {t['bygg']} (synlige {t['bygg_synlige']}), vinduer {t['vinduer']}, "
              f"dører {t['dorer']}, porter {t['porter']}, trapper {t['trapper']}")
        return 0
    if not os.path.exists(FIL):
        print('fant ikke', os.path.relpath(FIL, ROT), '- kjør «fasit.py lag» først')
        return 2
    gml = json.load(open(FIL, encoding='utf8'))
    endr = sammenlign(gml, ny)
    print('tellere   før -> nå')
    for k in ny['tellere']:
        a, b = gml['tellere'].get(k), ny['tellere'][k]
        print(f"  {k:14s} {a} -> {b}{'' if a == b else '   ENDRET'}")
    if gml.get('rekkefolge') != ny['rekkefolge']:
        print('rekkefølgen på byggene er endret (plassene i lista styrer porter og legende)')
    print(f'{len(endr)} bygg endret')
    for id_, felt in endr:
        print(f'  {id_}: {", ".join(felt)}')
    return 0 if not endr and gml.get('rekkefolge') == ny['rekkefolge'] and gml['tellere'] == ny['tellere'] else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
