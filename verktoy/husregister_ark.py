#!/usr/bin/env python3
"""Registerark: kilder/husark/<id>.json for hvert hus i registeret som ikke har ark ennå (PAG-1738 pkt. 1, Fable 22.11 02:55 pkt. 5).

Arket er husets ene mappe. Det sier hvilke kilder som finnes, og hva som er målt. Det sier ikke at noe er lest der det ikke er lest:
  godkjent.ja = false, fasader = [] og ingen «felt»
  Uten fasader og uten godkjenning tegnes arket ikke. Huset tegnes fra modellen med utfyllingen tatt ut (datalag.legg_paa_register).
  dokumentasjon  kildene kalkylen fant (Askeladden, SEFRAK, kvartaltegning, lokalhistoriewiki, kulturminneplan), med pekere
  maalt          takformen i DOM − DTM (kilder/husregister/tak_dom.json): gavl eller ikke i hver ende, møne og takfot
  street_view    beste panorama per gatefasade etter alle år og nabogater (rapport/hus2/kalkyle.json), og hva som stopper der det ikke ses
  kategori       hva som avgjør huset (kalkylen)
Tilstanden og kilden per felt regnes i registeret (kilder/husregister/register.json), ikke her, så de to aldri spriker.
Husark-kjøringene (HUS 7–10) leser huset inn i samme fil: de fyller ut kilder, felt, fasader og hus og lar resten stå.

Husene i kilder/husregister/reservert.txt (HUS-saker som går nå) hoppes over til de er flettet, så flettingen ikke gir add/add-konflikt.

    python3 verktoy/husregister_ark.py [--tørt]"""
import json, math, os, sys
from datetime import date

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT)
import datalag  # noqa: E402
import husregister as HR  # noqa: E402


def main(tort=False):
    A = datalag.alle()
    hus = HR.registerhus(A)
    finnes = set(datalag.husark_alle())
    res_fil = os.path.join(ROT, 'kilder', 'husregister', 'reservert.txt')
    reservert = set(open(res_fil).read().split()) if os.path.exists(res_fil) else set()
    kal = {h['id']: h for h in json.load(open(os.path.join(ROT, 'rapport', 'hus2', 'kalkyle.json')))['hus']}
    TD = json.load(open(os.path.join(ROT, 'kilder', 'husregister', 'tak_dom.json')))['hus']
    ny, hopp = [], []
    for x in hus:
        id_ = x['id']
        if id_ in finnes:
            continue
        if id_ in reservert:
            hopp.append(id_); continue
        k = kal.get(id_) or {}
        sv = []
        for f in k.get('fasader') or []:
            b = f.get('idag') or f.get('noen')
            sv.append(dict(vegg=f['vegg'], vender=f['vender'], lengde=f['lengde'],
                           beste=(dict(pano=b['pano'], dato=f"{b['mnd']:02d}.{b['aar']}", vinkel=b['skraa'], avstand=b['avstand'],
                                       tre=b['tre'] or None, i_dag=bool(f.get('idag'))) if b else None),
                           stopper=None if b else f.get('grunn')))
        td = TD.get(id_) or {}
        a = dict(
            id=id_, navn=x.get('navn') or k.get('navn') or '', format=1,
            godkjent=dict(ja=False, av=None, dato=None,
                          gjelder='Registerark (PAG-1738). Ingen fasade er lest i arket ennå. Kartet tegner huset fra modellen med '
                                  'utfyllingen tatt ut; felt uten kilde står som ukjent i registeret.'),
            opphav=f'husregister (verktoy/husregister_ark.py, {date.today().isoformat()})',
            kategori=k.get('kategori'),
            dokumentasjon=k.get('kilder') or [],
            arkiv=f'kilder/arkiv/{id_}/ (fylles når huset leses)',
            maalt=dict(takform_dom=dict(kilde='Kartverket DOM − DTM 1 m (CC BY 4.0), verktoy/tak_dom.py',
                                         **{kk: td.get(kk) for kk in ('status', 'form', 'ender', 'gavl', 'mone', 'takfot', 'grunn')
                                            if td.get(kk) is not None})),
            street_view=sv, kilder=[], fasader=[],
            registeret='kilder/husregister/register.json (tilstand og kilde per felt regnes der)')
        ny.append(a)
        if not tort:
            json.dump(a, open(os.path.join(datalag.HUSARK_DIR, f'{id_}.json'), 'w'), ensure_ascii=False, indent=1)
    print(f'{len(ny)} registerark skrevet' + (' (tørt)' if tort else '') + f', {len(finnes)} fantes, {len(hopp)} reservert for HUS-saker som går')
    return ny, hopp


def tegning(ider=None, tort=False):
    """Leser huset inn i arket: a['tegning'] = det kartet tegner (bygg) med klasse og kilde per felt og per vindu/dør/port fra
    registeret, og «ukjent» der det ikke finnes kilde. Kjeden uten arkene (datalag.FRA_ARK = False) er råmaterialet.
    Godkjente ark og husene i Vegars dom hoppes over (de har sin egen vei). ider = None: alle hus i registeret."""
    datalag.FRA_ARK = False
    A = datalag.alle()
    ind = datalag.indeks(A['bygg'])
    reg = {h['id']: h for h in HR.bygg_register()}
    god, dom, alle_ark = datalag.husark_ark(), datalag.dom_hus(), datalag.husark_alle()
    res_fil = os.path.join(ROT, 'kilder', 'husregister', 'reservert.txt')
    reservert = set(open(res_fil).read().split()) if os.path.exists(res_fil) else set()
    skrevet, hopp, uendret = [], [], 0
    import farge_arv
    arv = farge_arv.les()
    for id_ in (ider or list(reg)):
        if id_ in god or id_ in dom or id_ in reservert or id_ not in reg or id_ not in alle_ark:
            hopp.append(id_); continue
        x = A['bygg'][ind[id_]]; r = reg[id_]
        # kilden per element (registeret leser modellen med utfyllingen; kartet tegner bare det som er kildet)
        kl = {json.dumps(e['v']): e for e in r.get('elementer') or []}
        kildeliste, elementer = [], []
        for v in x.get('vind') or []:
            e = kl.get(json.dumps(v[:3] + [v[9]])) or {}     # registeret nøkler elementet på x, y, z og type (husregister.les_hus)
            k = (e.get('kilde') or 'ikke funnet i registeret')[:160]
            if k not in kildeliste:
                kildeliste.append(k)
            elementer.append([e.get('klasse', 'ukjent'), kildeliste.index(k)])
        kilder_felt = {f: {kk: k.get(kk) for kk in ('klasse', 'kilde', 'dato', 'hvem') if k.get(kk) is not None} for f, k in (r.get('felt') or {}).items()}
        # PAG-1738 (Fable 22.11 09:29): en farge som er utfylling, regnes ikke på nytt (nabohusregelen flytter seg med naboen);
        # huset beholder fargen det hadde i kartet før registeret (kilder/husregister/farge-arv.json). Bare en ny kilde i arket
        # med høyere rang bytter den.
        a0 = arv['hus'].get(id_)
        for f in ('vegg', 'tak'):
            kf = kilder_felt.get(f) or {}
            if a0 and kf.get('klasse') == 'utfylling' and list(x.get(f) or [])[:3] != a0[f]:
                naa = list(x.get(f) or [])
                x = dict(x, **{f: list(a0[f]) + naa[3:]})
                kilder_felt[f] = dict(kf, kilde=(f"arvet: {arv['kilde'][:70]} (regelen ga nå {naa[:3]}; {kf.get('kilde', '')})")[:200])
        # omriss_dom (PAG-1970 GEOMETRI 1, CEO 27.11 vei A): geometrien fra DOM/DTM i arket skrives inn i tegningen (hovedkropp,
        # deler[], flytt). Kilden per element følger åpningen (samme z/mål/type, nærmeste plass før geometrien)
        import geometri_dom_tegning as GDT
        v0 = list(x.get('vind') or [])
        x, deler_t, glogg = GDT.legg_i_tegning(id_, x, alle_ark[id_], A)
        if glogg:
            el0 = list(elementer)     # PAG-1976 løp B: _kilde slår opp i listen FØR geometrien (elementer skrives om under)
            def _kilde(v):
                k = [j for j, w in enumerate(v0) if list(w[2:]) == list(v[2:])]
                return el0[min(k, key=lambda j: math.hypot(v0[j][0] - v[0], v0[j][1] - v[1]))] if k else ['ukjent', 0]
            elementer = [_kilde(v) for v in x.get('vind') or []]
            deler_el = {y['id']: [_kilde(v) for v in y.get('vind') or []] for y in deler_t}
        T = dict(lest=date.today().isoformat(), av='verktoy/husregister_ark.py --tegning',
                 grunnlag='kjeden uten arkene (modell, rettelser, kvartaltegning, Street View, DOM, dokumentene; utfyllingen tatt ut). '
                          'Kilde per felt fra registeret. Felt i «ukjent» er tegnet nøkternt og er ikke lest',
                 ukjent=r.get('ikke_kildet') or [],
                 kilder=kilder_felt,
                 elementer=elementer, elementkilder=kildeliste,
                 bygg=x)
        if glogg:
            T['deler'] = deler_t
            T['geometri_dom'] = glogg
            T['deler_elementer'] = deler_el
            # utfylling-v39 som ikke tegnes lenger (datalag.legg_paa_utfylling: bare på hovedkroppens vegger), med grunn
            u = (datalag.utfylling_v39().get(id_) or {}).get('vind') or []
            if u:
                tegnet = {json.dumps(w) for w in (datalag.legg_paa_utfylling(json.loads(json.dumps(dict(x, vind=[]))), {'vind': u}).get('vind') or [])}
                dx, dy = (x.get('geometri_dom') or {}).get('flytt') or (0.0, 0.0)
                from shapely.geometry import Polygon, Point
                DP = {y['id']: Polygon(y['p']).buffer(0) for y in deler_t}
                ut_u = []
                for w in u:
                    w1 = [round(w[0] + dx, 2), round(w[1] + dy, 2)] + w[2:]
                    if json.dumps(w1) in tegnet:
                        continue
                    pt = Point(w1[0], w1[1]); naer = min(DP, key=lambda k: DP[k].exterior.distance(pt)) if DP else None
                    if naer and DP[naer].exterior.distance(pt) <= 0.6:
                        topp = w1[2] + w1[8] / 2; hd = next(y['h'] for y in deler_t if y['id'] == naer)
                        grunn = (f"står på delens vegg ({naer}); utfylling legges ikke på deler"
                                 + (f"; dom2015 takfot {hd:.1f} m < vinduets topp {topp:.2f} m" if w1[9] != 3 and topp > hd - 0.1 else ''))
                    else:
                        grunn = 'står ikke på en vegg i hovedkroppen etter omriss_dom (veggen er flyttet eller tatt bort)'
                    ut_u.append(dict(vindu=w1[:3] + [w1[9]], type={0: 'vindu', 1: 'dør', 2: 'port'}.get(w1[9], w1[9]),
                                     kilde=datalag.UTFYLLING_KILDE, grunn=grunn))
                glogg['utfylling_ikke_tegnet'] = ut_u
        sti =os.path.join(datalag.HUSARK_DIR, f'{id_}.json')
        a = json.load(open(sti, encoding='utf8'))
        gml = a.get('tegning') or {}
        if {k: v for k, v in gml.items() if k != 'lest'} == json.loads(json.dumps({k: v for k, v in T.items() if k != 'lest'})):
            uendret += 1; continue
        a['tegning'] = T
        skrevet.append(id_)
        if not tort:
            json.dump(a, open(sti, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print(f'tegning lest inn i {len(skrevet)} ark' + (' (tørt)' if tort else '') + f', {uendret} uendret, {len(hopp)} hoppet over '
          '(godkjent, Vegars dom, reservert eller uten ark)')
    return skrevet, hopp


if __name__ == '__main__':
    if '--tegning' in sys.argv:
        tegning([a for a in sys.argv[1:] if not a.startswith('--')] or None, '--tørt' in sys.argv)
    else:
        datalag.FRA_ARK = False
        main('--tørt' in sys.argv)
