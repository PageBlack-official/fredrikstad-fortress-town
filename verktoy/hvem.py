#!/usr/bin/env python3
"""Hvem har tegnet hva på et hus nå, og hvor rettes det (pakke 3A, 03.12). Tegner ingenting, endrer ingenting.

    ~/sot-maskin/py/bin/python verktoy/hvem.py <bygg-id> [<bygg-id> …]

Per vegg (vegg i = kanten p[i] -> p[i+1] i omrisset, samme nummer som fasit.py): lengde, kilden som har tegnet elementene nå,
antall vinduer og dører, og fila og feltet som må endres. Deretter veggfarge, takfarge, tak og trapper.

Kildene spores bakover gjennom lagene i samme rekkefølge som byggekjeden (se KILDERANG.md):
  målt fra Gemini   elementet finnes etter bygg_maalt._anvend_maalinger, men ikke i datalag.alle()
  Vegars dom        verktoy/rett/del_a_frys.json (legg_paa_dom erstatter hele huset)
  godkjent husark   kilder/husark/<id>.json fasader[].elementer (legg_paa_husark)
  modellen          godkjent ark med behold_ulest: modellens element på en vegg arket ikke leser
  regelfyll         kilder/husregister/utfylling-v39.json (legg_paa_utfylling / legg_paa_utfylling_ulest)
  arkets tegning    kilder/husark/<id>.json tegning.bygg.vind[i], klasse og kilde fra tegning.elementer/elementkilder
                    (kvartaltegning, gatevandring, Street View/foto, Vegars rettelse)
  arkets tillegg    kilder/husark/<id>.json tillegg.vind (erstatter hele vind-lista)
  tom               ingen elementer på veggen
  Vegars retting    kilder/vegar.json (verktoy/rett.py): farge, takform og trapper, står over alt annet
"""
import json
import math
import os
import sys

HER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HER)
import fasit  # noqa: E402

ROT, TEST = fasit.ROT, fasit.TEST
import datalag  # noqa: E402

TYPE = {0: 'vindu', 1: 'dør', 2: 'port'}


def naer(v, liste, typ=None, grense=0.25):
    """Indeks til elementet i liste som står nærmest v (x, y), med samme type (v[9]), innen grense m; None ellers."""
    best, bi = grense, None
    for i, w in enumerate(liste or []):
        if typ is not None and len(w) > 9 and int(w[9]) != typ:
            continue
        d = math.hypot(w[0] - v[0], w[1] - v[1])
        if d <= best:
            best, bi = d, i
    return bi


def naer_dict(t, liste, grense=0.4):
    for i, w in enumerate(liste or []):
        if math.hypot(w.get('x', 1e9) - t.get('x', 0), w.get('y', 1e9) - t.get('y', 0)) <= grense:
            return i
    return None


def kort(s, n=90):
    s = str(s or '')
    return s if len(s) <= n else s[:n - 1] + '…'


def tegningsklasse(klasse, kilde):
    k = (kilde or '').lower()
    if 'vegar' in k:
        return 'Vegars rettelse'
    if klasse == 'utfylling':
        return 'regelfyll'
    if klasse == 'dom':
        return 'Vegars rettelse' if 'vegar' in k else 'dom (rettelse)'
    if 'gatevandring' in k:
        return 'gatevandring'
    if 'kvartaltegning' in k or 'kvartal' in k:
        return 'kvartaltegning'
    if klasse == 'foto' or 'street view' in k:
        return 'Street View/foto'
    return klasse or 'ukjent'


def maalt_vegg(x, mf, V):
    """{p-vegg-indeks: målt veggnummer (VG.vegger)} for fasadene i en måling, koblet på midtpunktet."""
    ut = {}
    for fa in (mf or {}).get('fasader') or []:
        a, b = fa.get('a'), fa.get('b')
        if not (a and b):
            continue
        i, d = fasit.naermeste_vegg(V, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if i is not None and d < 1.0:
            ut[i] = fa.get('vegg')
    return ut


def les_json(sti, std=None):
    return json.load(open(sti, encoding='utf8')) if os.path.exists(sti) else std


def husark_fasade(a, v):
    """Navnet på fasaden i arket som elementet står på (nærmest linja venstre-høyre)."""
    best = (None, 1e9)
    for F in a.get('fasader') or []:
        p, q = F.get('venstre'), F.get('hoyre')
        if not (p and q):
            continue
        i, d = fasit.naermeste_vegg([(p, q)], v[0], v[1])
        if d < best[1]:
            best = (F.get('navn'), d)
    return best[0]


def forklar(id_, foer, etter, ctx):
    Bf = {x.get('id'): x for x in foer['bygg'] if isinstance(x, dict)}
    Be = {x.get('id'): x for x in etter['bygg'] if isinstance(x, dict)}
    x, x0 = Be.get(id_), Bf.get(id_)
    if x is None:
        print(f'{id_}: finnes ikke i dataene som tegnes')
        return
    ark_fil = f'kilder/husark/{id_}.json'
    alle_ark, god, dom = ctx['alle_ark'], ctx['god'], ctx['dom']
    a = alle_ark.get(id_) or {}
    T = a.get('tegning') or {}
    TB = T.get('bygg') or {}
    tving = id_ in ctx['tving']
    mf = les_json(os.path.join(TEST, 'maalt-inn', id_ + '.json'))
    V = fasit.vegger(x.get('p'))
    MV = maalt_vegg(x, mf, V)
    MR = maalt_vegg(x, les_json(os.path.join(TEST, 'maalt', id_ + '.json')), V)   # rå måling, også vegger velg.py stoppet
    vv = {(i, w) for i, w, *_ in ctx['vegar_vegger']}

    if id_ in dom:
        vei = 'Vegars dom (verktoy/rett/del_a_frys.json, legg_paa_dom erstatter hele huset)'
    elif id_ in god:
        vei = f'godkjent husark ({ark_fil}, legg_paa_husark)'
    elif T.get('bygg'):
        vei = f'arkets tegning ({ark_fil} tegning.bygg, bygg_fra_arkene)'
    else:
        vei = 'modellen + rettelsene (ikke i husregisteret)'
    navn = x.get('navn') or x.get('adr') or ''
    print(f'=== {id_}  {navn}')
    print(f'grunnlag: {vei}')
    if tving:
        print('NB: huset står i ../gemini-test/tving-ider.txt (MAALT_TVING): målingene går inn også over godkjent husark')
    laast = (id_ in god or id_ in dom) and not tving
    if mf and laast:
        print(f'NB: ../gemini-test/maalt-inn/{id_}.json finnes, men bygg_maalt._er_laast_hus stopper den (godkjent/dom, ikke tvunget)')
    elif mf:
        print(f'måling som slipper inn: ../gemini-test/maalt-inn/{id_}.json (valgt av ../gemini-test/velg.py fra maalt/{id_}.json)')

    # elementene i lagene under
    ark_el = []
    if id_ in god:
        for F in god[id_].get('fasader') or []:
            for e in F.get('elementer') or []:
                try:
                    w = datalag.husark_element_vektor(F, e)
                except (SystemExit, KeyError, TypeError, ValueError):
                    w = None
                if w:
                    ark_el.append((w, F.get('navn')))
    ulest = []
    if id_ in god:
        ulest, _ = datalag.utfylling_ulest_for(id_, god[id_], ctx['U_ulest'])
    utf = (ctx['U'].get(id_) or {}).get('vind') or []
    G = TB.get('geometri_dom') or {}
    dx, dy = G.get('flytt') or (0.0, 0.0)
    utf = [[w[0] + dx, w[1] + dy] + list(w[2:]) for w in utf]
    tegn = TB.get('vind') or []
    tel = T.get('elementer') or []
    tek = T.get('elementkilder') or []
    till = (a.get('tillegg') or {}).get('vind') or []
    dom_v = (dom.get(id_) or {}).get('vind') or []

    def kilde_for(v):
        typ = int(v[9]) if len(v) > 9 else 0
        if x0 is None or naer(v, x0.get('vind'), typ, 0.05) is None:
            return 'målt fra Gemini', None
        if id_ in dom:
            return 'Vegars dom', f'verktoy/rett/del_a_frys.json -> "{id_}".vind[{naer(v, dom_v, typ, 0.05)}]'
        if id_ in god:
            if naer(v, ulest, typ, 0.05) is not None:
                return 'regelfyll', f'kilder/husregister/utfylling-v39.json -> godkjent_ulest."{id_}" (verktoy/utfylling_v39.py); ' \
                                    f'varig: les veggen inn som fasade i {ark_fil}'
            i = naer(v, [w for w, _ in ark_el], typ, 0.3)
            if i is not None:
                return 'godkjent husark', f'{ark_fil} -> fasader[navn={ark_el[i][1]}].elementer'
            return 'modellen (behold_ulest)', f'{ark_fil} -> tegning.bygg.vind (står fordi arket har behold_ulest og ikke leser veggen); ' \
                                              f'varig: les veggen inn i fasader'
        if till and naer(v, till, typ, 0.05) is not None:
            return 'arkets tillegg', f'{ark_fil} -> tillegg.vind (erstatter hele lista)'
        i = naer(v, tegn, typ, 0.05)
        if i is not None:
            kl, ki = (tel[i] + [None, None])[:2] if i < len(tel) else (None, None)
            ktekst = tek[ki] if isinstance(ki, int) and ki < len(tek) else ''
            return tegningsklasse(kl, ktekst), f'{ark_fil} -> tegning.bygg.vind[{i}] ({kort(ktekst, 60)}); skrives av ' \
                                               f'verktoy/husregister_ark.py --tegning fra data/rettelser.json'
        if naer(v, utf, typ, 0.3) is not None:
            return 'regelfyll', f'kilder/husregister/utfylling-v39.json -> hus."{id_}" (verktoy/utfylling_v39.py)'
        return 'ukjent', None

    pv = fasit.vind_per_vegg(x)
    print(f'{"vegg":>4} {"lengde":>6}  {"kilde nå":28s} {"v/d/p":7s} rett her')
    for i, (p, q) in enumerate(V):
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        el = pv.get(str(i), [])
        t = fasit.tell(el)
        kilder = {}
        for v in el:
            k, hvor = kilde_for(v)
            kilder.setdefault(k, []).append(hvor)
        mvegg = MV.get(i)
        if not el:
            navn_k = 'tom'
            hvor = f'ingen kilde: legg veggen inn som fasade i {ark_fil}' if id_ in alle_ark else 'data/rettelser.json (sett vind)'
        else:
            navn_k = ' + '.join(f'{k} ({len(h)})' if len(kilder) > 1 else k for k, h in kilder.items())
            hv = []
            for k, h in kilder.items():
                h = sorted({s for s in h if s})
                if k == 'målt fra Gemini':
                    h = [f'../gemini-test/maalt/{id_}.json -> fasader[vegg={mvegg}].elementer, så velg.py; sperre: '
                         f'[\"{id_}\", {mvegg}, grunn] i ../gemini-test/vegar-vegger.json']
                hv += h[:1] + ([f'(+{len(h) - 1} andre steder)'] if len(h) > 1 else [])
            hvor = ' | '.join(hv)
        merk = []
        if MR.get(i) is not None and (id_, MR.get(i)) in vv:
            merk.append(f'måling {MR.get(i)} sperret i ../gemini-test/vegar-vegger.json')
        print(f'{i:>4} {L:6.1f}  {kort(navn_k, 28):28s} {t["vindu"]}/{t["dor"]}/{t["port"]:<3}  {hvor}'
              + (f'  [{"; ".join(merk)}]' if merk else ''))
    if '-' in pv:
        print(f'   -  elementer uten vegg: {len(pv["-"])}')

    # farge, tak, trapper
    def felt(navn, nokkel, ark_nokkel):
        verdi = x.get(nokkel)
        vk = str(x.get(nokkel + '_kilde') or '')
        if vk.startswith('Vegar '):
            return f'{nokkel}={verdi}: Vegars retting -> kilder/vegar.json ({kort(vk, 70)}); endres med verktoy/rett.py'
        if x0 is not None and json.dumps(fasit.ren(x0.get(nokkel))) != json.dumps(fasit.ren(verdi)):
            return f'{nokkel}={verdi}: endret av målt-laget (verktoy/bygg_maalt.py)'
        if id_ in dom:
            return f'{nokkel}={verdi}: Vegars dom -> verktoy/rett/del_a_frys.json "{id_}".{nokkel}'
        if id_ in god:
            fk = (god[id_].get('felt_kilder') or {}).get(ark_nokkel, '')
            return f'{nokkel}={verdi}: godkjent husark -> {ark_fil} hus.{ark_nokkel} ({kort(fk, 70)})'
        if (a.get('tillegg') or {}).get(nokkel):
            return f'{nokkel}={verdi}: arkets tillegg -> {ark_fil} tillegg.{nokkel}'
        if T.get('bygg'):
            k = (T.get('kilder') or {}).get(nokkel) or {}
            return (f'{nokkel}={verdi}: arkets tegning [{k.get("klasse", "?")}: {kort(k.get("kilde"), 60)}] -> {ark_fil} '
                    f'tegning.bygg.{nokkel} (fra data/rettelser.json via husregister_ark.py --tegning)')
        return f'{nokkel}={verdi}: data/bygg.json + data/rettelser.json (sett {nokkel})'
    print('veggfarge:', felt('veggfarge', 'vegg', 'vegg'))
    print('takfarge: ', felt('takfarge', 'tak', 'tak'))
    tf = x.get('takform') or ('flatt' if x.get('flatt') else '?')
    if str(x.get('takform_kilde') or '').startswith('Vegar '):
        tk = f"Vegars retting -> kilder/vegar.json ({kort(x['takform_kilde'], 60)}); endres med verktoy/rett.py"
    elif id_ in dom:
        tk = 'verktoy/rett/del_a_frys.json'
    elif id_ in god:
        tk = f'{ark_fil} hus.takform/takfot/mone (datalag._husark_tak); takakse.py hopper over godkjente'
    else:
        tk = (f'{ark_fil} tegning.bygg.tak2/gavl2, deretter verktoy/takakse.py rett_alle og datalag.tak_etter_kilde '
              f'(kilde: {kort(((T.get("kilder") or {}).get("takform") or {}).get("kilde"), 50)})')
    print(f'tak:       takform={tf}, h={x.get("h")}, th={x.get("th")}: {tk}')
    tr = x.get('trapper') or []
    tr0 = (x0 or {}).get('trapper') or []
    nye = [t for t in tr if naer_dict(t, tr0) is None]
    gml = len(tr) - len(nye)
    deler = []
    if gml:
        deler.append(f'{gml} fra ' + ('godkjent husark (fasader[].elementer form trapp)' if id_ in god else
                                      'Vegars dom' if id_ in dom else 'arkets tegning/rettelsene'))
    if nye:
        regel = sum(1 for t in nye if t.get('regel'))
        deler.append(f'{len(nye)} fra målt-laget (bygg_maalt._legg_til_trapper_for_vegg / _sikre_trapper_under_alle_doerer…; '
                     f'kilde ../gemini-test/maalt-inn/{id_}.json{", " + str(regel) + " med regel" if regel else ""})')
    if any('trapp=' in m for m in x.get('vegar_rettet') or []):
        deler = ['Vegar har sagt trapp=bort (kilder/vegar.json)']
    print(f'trapper:   {len(tr)}' + (': ' + '; '.join(deler) if deler else ''))
    print()


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    foer, etter, _ = fasit.endelige_data(med_foer=True)
    tvf = os.path.join(TEST, 'tving-ider.txt')
    ctx = dict(alle_ark=datalag.husark_alle(), god=datalag.husark_ark(), dom=datalag.dom_hus(),
               U=datalag.utfylling_v39(), U_ulest=datalag.utfylling_ulest(),
               tving=set(filter(None, os.environ.get('MAALT_TVING', '').split(','))),
               vegar_vegger=[tuple(v) for v in (les_json(os.path.join(TEST, 'vegar-vegger.json'), []) or [])])
    for id_ in argv[1:]:
        forklar(id_, foer, etter, ctx)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
