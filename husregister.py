"""Husregisteret (PAG-1738, Vegar 21.11: «én sannhet per hus, for alltid»).

Steg 1 (denne fila): registeret LESER hvor hvert felt på hvert hus kommer fra, og sier hva som er kildet og hva som er fylt
inn av en regel. Ingenting tegnes annerledes ennå. Det er målestokken overgangen måles mot: når byggekjeden er bygd om til
å tegne bare fra registeret, skal hvert felt her med klasse «utfylling» enten ha fått en kilde eller stå som «ukjent».

Klassene (rekkefølgen i saken: fredningsdokument/oppmåling → kvartaltegning/SEFRAK → gammelt foto → Street View):
  dokument   fredningsdokument (Riksantikvaren), SEFRAK-registreringen, landsverneplan og oppmålingskartotek (22.11: KILDET
             hadde ingen klasse for dem, så HUS 6 skrev «tegning»; ark_klasse leser dem som dokument)
  husark     godkjent husark (kilder/husark/<id>.json), lest fasade for fasade fra ett bilde
  maalt      oppmåling: kommunekartets FKB-omriss, Kartverkets DOM−DTM, Matrikkelen
  tegning    kvartaltegningene (2015), 2019-trykket, trykkfila, tegningen 2017 som vektor
  foto       Street View med dato, gatevandringen, rettede Street View-bilder, ortofoto 2024, Vegars egne foto
  dom        Vegars eller Fables avgjørelse på huset (kilder/bygg-merknader.json, rettelser med hvem Vegar)
  utfylling  en regel fylte inn det ingen kilde viser: vindusrytme (vinduer_regler.py, blanke_vegger.py), sorte sider i
             gatevandringen, nabohusets farge, standardhøyde 6,0, tegnet_h/1,72, første høydegjetning, nøytral farge
  ukjent     feltet står i grunndataene (OSM) uten kilde

Et felt er kildet når klassen er dokument, husark, maalt, tegning, foto eller dom.
Tilstanden per hus (saken punkt 5). Kilden per felt leses fra det kartet tegner huset fra: godkjent husark, Vegars dom, eller
arkets tegning (tegning.kilder og tegning.elementer i kilder/husark/<id>.json, CEO 22.11 03:32: én sannhet per hus). Bare
husregister_ark.py --tegning (datalag.FRA_ARK = False) regner kildene fra rettelsene, når huset leses inn i arket.
  roedt      kontrollen har målt et avvik over grensen (kilder/husregister/kontroll/<id>.json, rod = true), eller en kilde i
             husarket sier noe annet enn det kartet tegner (takform: helvalm/pyramide i RA/SEFRAK der modellen har saltak)
  ukjent     minst ett felt er utfylling eller ukjent
  ukontrollert  alle felt kildet, men kontrollen er ikke kjørt
  ferdig     alle felt kildet og kontrollen grønn
"""
import json, math, os, re

import datalag

ROT = datalag.ROT
REG_DIR = os.path.join(ROT, 'kilder', 'husregister')
KILDET = ('dokument', 'husark', 'maalt', 'tegning', 'foto', 'dom')
DOKUMENT = re.compile(r'SEFRAK|\bRA\b|Riksantikvaren|fredning|freda|landsverneplan|oppmålingskartotek', re.I)
FELT = ('omriss', 'hoyde', 'takform', 'vegg', 'tak', 'sokkel', 'piper', 'vinduer')

# Felt i bygget -> registerfelt. Feltene til høyre er de kjeden skriver for samme sak.
FELT_AV = {'p': 'omriss', 'ph': 'omriss', 'r': 'omriss', 'rf': 'omriss', 'tk': 'omriss',
           'h': 'hoyde', 'th': 'hoyde',
           'tak2': 'takform', 'gavl2': 'takform', 'sk': 'takform', 'takform': 'takform', 'takform_lest': 'takform',
           'vegg': 'vegg', 'veggs': 'vegg', 'tak': 'tak', 'taks': 'tak',
           'sokkel': 'sokkel', 'piper': 'piper', 'arker': 'piper', 'vind': 'vinduer'}

# grunn -> klasse. Første treff vinner; rekkefølgen er viktig (utfylling før de brede ordene).
MOENSTER = [
    (r'^blanke frie vegger', 'utfylling'), (r'^regler fra kvartaltegningene', 'utfylling'), (r'nabohuset', 'utfylling'),
    (r'første gjetning|nøytral', 'utfylling'),
    (r'^avdobling|^regel 0?4', 'justering'), (r'^kommunekart FKB.*vinduene fra kvartaltegningen flyttet', 'justering'),
    (r'^merknad på huset', 'dom'), (r'Vegars dom|Vegar \d', 'dom'),
    (r'^kommunekart FKB|^Kartverket DOM|^id etter Matrikkelen|Matrikkel', 'maalt'),
    (r'^kvartaltegning|^v\d+ \(|^rent tak etter tegningen|^husdeling etter tegningen|^fasadesegmenter fra kvartaltegningene|'
     r'^former fra tegningen|2019-trykket|trykkfila|^tegningen 2017|^farger-dom', 'tegning'),
    (r'Street View|^Gatevandring|^Fasade fra rettet|^sokkel fra Street View|ortofoto|fasadefoto|^Kaserna etter|Vegars foto', 'foto'),   # Vegars foto: PAG-1758 (pb-31, pb-40)
    (r'^landemerker', 'dom'),
]


def klasse_av(grunn, felt=None, verdi=None):
    g = grunn or ''
    for m, k in MOENSTER:
        if re.search(m, g):
            return k
    return 'ukjent'


def _dato_i(tekst):
    m = re.search(r'(20\d\d)[-.](\d\d)(?:[-.](\d\d))?', tekst or '')
    if m:
        return '-'.join(x for x in m.groups() if x)
    m = re.search(r'\b(19\d\d|20\d\d)\b', tekst or '')
    return m.group(1) if m else None


def _kilde(r):
    """Kilden en rettelse gir: klasse, tekst og dato (datoen i kilden selv der den står, ellers datoen linja ble skrevet)."""
    g = r.get('grunn', '')
    return dict(klasse=klasse_av(g), kilde=g[:160], dato=_dato_i(g) or r.get('dato'), hvem=r.get('hvem'))


def _naer(e, liste, d):
    best, bd = None, d
    for o in liste:
        if o['v'][9] != e[9]:
            continue
        dd = math.hypot(o['v'][0] - e[0], o['v'][1] - e[1])
        if dd <= bd and abs(o['v'][2] - e[2]) <= max(d, 1.5):
            best, bd = o, dd
    return best


def _paa_lest_vegg(e, sv):
    """Elementet står på veggen en Street View-/gatevandringslinje leste (fasade_sv: vegg = midtpunkt, n = normal)."""
    if not sv or not sv.get('vegg') or not sv.get('n'):
        return True
    (mx, my), (nx, ny) = sv['vegg'], sv['n']
    return abs((e[0] - mx) * nx + (e[1] - my) * ny) < 0.6


def vind_opphav(rettelser):
    """{id: [{v, klasse, kilde, dato, justert}]}: opphavet til hvert vindu, hver dør og port, lest av rettelseslaget i rekkefølge.
    Et element som står likt i en nyere linje, beholder opphavet. En justering (avdobling, regel 04, vinduer flyttet inn på ny
    vegg) arver opphavet til nærmeste gamle element (2 m). En lesning fra Street View/gatevandring gir sitt opphav bare til
    elementene på veggen den leste; resten er de gamle elementene (sorte sider: størrelsen kopiert, plassen fra regelen)."""
    spor, sv, alle = {}, {}, {}      # alle: hvert element som har stått på et hus, med opphav (id_flytt/husdeling flytter mellom id-er)
    for r in rettelser:
        if r['emne'] != 'bygg' or r['op'] != 'sett':
            continue
        if r['felt'] == 'fasade_sv':
            sv[r['id']] = r['verdi']; continue
        if r['felt'] != 'vind':
            continue
        gml = spor.get(r['id'], []); k = _kilde(r); ny = []
        if re.search(r'^id etter Matrikkelen|^husdeling etter tegningen', k['kilde']):
            k['klasse'] = 'justering'          # vinduene flyttes fra et annet id/hus, de leses ikke
        eksakt = {json.dumps(o['v']): o for o in gml}
        for e in r['verdi'] or []:
            o = eksakt.get(json.dumps(e))
            if o is not None:
                ny.append(o); continue
            lesning = k['klasse'] in KILDET
            vegg_ok = _paa_lest_vegg(e, sv.get(r['id'])) if re.search(r'^Gatevandring|^Fasade fra rettet|^Street View-fasader', k['kilde']) else True
            if k['klasse'] == 'justering' or (lesning and not vegg_ok) or k['klasse'] == 'utfylling':
                o = _naer(e, gml, 2.0 if k['klasse'] != 'utfylling' else 0.3)
                if o is not None:
                    ny.append(dict(o, v=e, justert=(o.get('justert') or []) + [k['kilde'][:40]])); continue
                if k['klasse'] == 'justering' and json.dumps(e) in alle:
                    ny.append(dict(alle[json.dumps(e)], justert=[k['kilde'][:40]])); continue
                if k['klasse'] == 'justering' or (lesning and not vegg_ok):
                    ny.append(dict(v=e, klasse='utfylling', kilde=k['kilde'] + ' (uten forelder: regnet av regelen)', dato=k['dato'])); continue
            ny.append(dict(v=e, klasse=k['klasse'], kilde=k['kilde'], dato=k['dato']))
        spor[r['id']] = ny
        for o in ny:
            alle.setdefault(json.dumps(o['v']), o)
    return spor


def felt_kilder(rettelser):
    """{(id, registerfelt): kilde} fra siste rettelse som satte et av feltene. Fargene leses fra vegg_kilde/tak_kilde, som
    fargeverktøyene setter til kilden de faktisk brukte (2019-trykket, Street View 2016, nabohuset …)."""
    ut = {}
    for r in rettelser:
        if r['emne'] == 'bygg' and r['op'] == 'ny':
            # nytt bygg (kommunehus uten modellhus, husdeling): omrisset har linjas kilde; høyden er første gjetning og fargen
            # nøytral til noe annet er satt (LESMEG «Grunnmuren fra kommunekartet»)
            k = _kilde(r); v = r.get('verdi') or {}
            ut[(r['id'], 'omriss')] = k
            if v.get('h') is not None:
                ut[(r['id'], 'hoyde')] = dict(k, klasse='utfylling', kilde='første høydegjetning for nytt bygg: ' + k['kilde'][:100])
            for f in ('vegg', 'tak'):
                if v.get(f) is None:
                    continue
                if list(v[f])[:3] == datalag.NOKTERN[f]:
                    ut[(r['id'], f)] = dict(k, klasse='utfylling', kilde='nøytral farge for nytt bygg: ' + k['kilde'][:100])
                    continue
                # PAG-1738 (Fable 22.11 09:29): husdelingen og id-flyttingen tar med fargen huset hadde, med kilden den hadde
                # (vegg_kilde/tak_kilde i verdien). Den er ikke nøytral, og den er ikke ukjent.
                kk = _kilde(dict(r, grunn=str(v.get(f + '_kilde') or '')))
                if not v.get(f + '_kilde') or kk['klasse'] == 'ukjent':
                    kk = dict(k, klasse='utfylling', kilde='arvet ved ' + k['kilde'][:60] + ' (fargens kilde ikke ført)')
                else:
                    kk['kilde'] = (kk['kilde'] + ' (arvet ved ' + k['kilde'][:40] + ')')[:160]
                ut[(r['id'], f)] = kk
            if v.get('tak2') or v.get('sk'):
                ut[(r['id'], 'takform')] = k
            if v.get('piper') or v.get('arker'):
                ut[(r['id'], 'piper')] = k
            continue
        if r['emne'] != 'bygg' or r['op'] != 'sett':
            continue
        f = FELT_AV.get(r['felt'])
        if f == 'piper' and re.search(r'^kommunekart FKB|^husdeling', r.get('grunn', '')):
            # grunnmuren og husdelingen flytter pipene og arkene som stod der (de måler dem ikke): opphavet er det forrige
            ut.setdefault((r['id'], f), dict(klasse='grunndata', kilde='piper/arker fra grunndata, flyttet av ' + r.get('grunn', '')[:60]))
            continue
        if f == 'hoyde' and r.get('grunn', '').startswith('rent tak etter tegningen og DOM'):
            # tak_enkel.py: h og th fra DOM-tilpasningen (målt); bare h uten th er reserven DOM p50 − 1 m (gjetning). Flate tak med
            # tilpasning får ingen th og havner også her (kjent, få hus)
            k = _kilde(r)
            ut[(r['id'], f)] = dict(k, klasse='maalt', kilde='Kartverket DOM−DTM, tilpasset takflatene (tak_enkel.py)') if r['felt'] == 'th' \
                else dict(k, klasse='utfylling', kilde='DOM p50 − 1 m (tak_enkel.py, reserve uten sikker tilpasning)')
            continue
        if f and f != 'vinduer':
            ut[(r['id'], f)] = _kilde(r)
        if r['felt'] in ('vegg_kilde', 'tak_kilde') and r.get('verdi'):
            kk = _kilde(dict(r, grunn=str(r['verdi'])))
            if kk['klasse'] == 'ukjent':
                kk['klasse'] = klasse_av(r.get('grunn', ''))
            ut[(r['id'], 'vegg' if r['felt'] == 'vegg_kilde' else 'tak')] = kk
    return ut


def registerhus(A=None):
    """Husene i registeret: modellbygg (ikke skjult) med midtpunkt i Gamlebyen-avgrensningen, samme utvalg som
    husark-kalkylen (verktoy/husark_kalkyle.py) og registeret over kommunehusene."""
    import sys
    sys.path.insert(0, os.path.join(ROT, 'verktoy'))
    import register
    from shapely.geometry import Point, Polygon
    A = A or datalag.alle()
    R, _ = register.omraade(Point(0, 0).buffer(1))
    # delene av et godkjent husark (deler[], PAG-1892: «<id>~<n>», del_av) hører til huset sitt og er ikke egne registerhus
    return [x for x in A['bygg'] if not x.get('skjul') and not x.get('del_av') and len(x.get('p') or []) > 2
            and R.contains(Polygon(x['p']).buffer(0).centroid)]


def kontroll(id_):
    p = os.path.join(REG_DIR, 'kontroll', id_ + '.json')
    return json.load(open(p, encoding='utf8')) if os.path.exists(p) else None


def _grunn_omriss(g):
    # gml: huset står i Vegars trykkfil for Gamlebyen (2015), omrisset er tegnet der; ellers OSM
    return dict(klasse='tegning', kilde='trykkfila Gamlebyen (grunndata, gml)', dato='2015') if (g or {}).get('gml') else \
        dict(klasse='ukjent', kilde='grunndata (OSM)')


def ark_klasse(k):
    """Klassen til et felt i et husark (felt.<navn>.klasse). Dokumentene (RA, SEFRAK) som er skrevet som «tegning», er dokument."""
    kl = k.get('klasse') or 'ukjent'
    return 'dokument' if kl == 'tegning' and DOKUMENT.search(k.get('kilde') or '') else kl


def kilder_i_arket(a):
    """Det husarket (godkjent eller ikke) har lest per felt: klasse, verdi, kilde, dato. Tegnes ikke; står i registeret."""
    return {f: dict(klasse=ark_klasse(k), verdi=k.get('verdi'), kilde=(k.get('kilde') or '')[:200], dato=k.get('dato'))
            for f, k in (a.get('felt') or {}).items() if isinstance(k, dict) and not (k.get('kilde') or '').startswith('registeret')}


def tegning_i_arket(a, id_):
    """Arkets tegning når kartet tegner huset fra den (datalag.bygg_fra_arkene): ikke godkjent ark, ikke Vegars dom, og
    datalag.FRA_ARK på. Ellers None (da regnes tilstanden fra råmaterialet, som husregister_ark.py --tegning skriver fra)."""
    if not datalag.FRA_ARK or not a or (a.get('godkjent') or {}).get('ja') or id_ in datalag.dom_hus():
        return None
    T = a.get('tegning') or {}
    return T if T.get('bygg') and T.get('kilder') is not None else None


def les_hus(x, grunn, fk, vo, ark, alle_ark=None):
    """Registerposten for ett hus."""
    id_ = x['id']; felt = {}
    a_alle = (alle_ark or {}).get(id_) or ark.get(id_)
    motsier = []
    if a_alle:
        Tt = tegning_i_arket(a_alle, id_) if id_ not in ark else None
        m = datalag.takform_motsagt(a_alle, Tt['bygg'] if Tt else x)     # mot det kartet tegner
        if m:
            motsier.append(dict(felt='takform', hva=m, ark=f"kilder/husark/{id_}.json"))
    if id_ in ark:
        a = ark[id_]; H = a['hus']
        hk = dict(klasse='husark', kilde=f"kilder/husark/{id_}.json", dato=(a.get('godkjent') or {}).get('dato'),
                  hvem=(a.get('godkjent') or {}).get('av'))
        for f in ('hoyde', 'vegg', 'tak', 'vinduer'):
            felt[f] = hk
        # takform og sokkel er husark bare når arket leser dem; ellers står modellens, med modellens kilde
        felt['takform'] = hk if H.get('takform') else (fk.get((id_, 'takform')) or dict(klasse='ukjent', kilde='arket leser ikke takformen'))
        if H.get('sokkel'):
            felt['sokkel'] = hk
        elif x.get('sokkel'):
            felt['sokkel'] = fk.get((id_, 'sokkel')) or dict(klasse='ukjent', kilde='arket leser ikke sokkelen')
        felt['omriss'] = fk.get((id_, 'omriss')) or _grunn_omriss(grunn.get(id_))
        felt['piper'] = fk.get((id_, 'piper')) or (dict(klasse='grunndata', kilde='grunndata') if x.get('piper') else hk)
        ukjent_ark = [i['hva'] for i in a.get('ikke_uttrykt', [])]
        if x.get('arker') and a.get('takarker') != 'lest':
            ukjent_ark.append(f"takarker: {len(x['arker'])} fra modellen står, ikke lest i arket")
        # utfylling-v39 på vegger arket ikke leser (PAG-1831, Fable-mottak 24.11 07:20): gjettet, merket per element
        Uv, Uo = datalag.utfylling_ulest_for(id_, a) if datalag.UTFYLLING and id_ not in datalag.dom_hus() else ([], [])
        Uk = {json.dumps(v): o for v, o in zip(Uv, Uo)}
        elementer = [dict(v=v[:3] + [v[9]], klasse='husark') for v in x.get('vind') or [] if json.dumps(v) not in Uk]
        if a.get('behold_ulest'):
            for e in elementer:
                o = _naer(e['v'][:3] + [0] * 6 + [e['v'][3]], vo.get(id_, []), 0.05)   # beholdt fra modellen (behold_ulest)
                if o is not None:
                    e.update(klasse=o['klasse'], kilde=o.get('kilde'))
        her = {json.dumps(v) for v in x.get('vind') or []}
        for k, o in Uk.items():
            if k in her:
                elementer.append(dict(v=json.loads(k)[:3] + [json.loads(k)[9]], klasse='utfylling', kilde=f'{datalag.UTFYLLING_KILDE_ULEST}: {o}'))
        if Uk:
            felt['vinduer'] = dict(hk, kilde=f"{hk['kilde']}; {len(Uk)} av {len(elementer)} er {datalag.UTFYLLING_KILDE_ULEST} "
                                              '(kilder/husregister/utfylling-v39.json, godkjent_ulest)')
    elif tegning_i_arket(a_alle, id_) is not None:
        # én sannhet per hus (CEO 22.11 03:32 pkt. 1): huset tegnes fra arkets tegning, og tilstanden leses fra den samme
        # tegningen (tegning.kilder per felt, tegning.elementer per vindu/dør/port). Rettelsene er råmateriale som bare
        # husregister_ark.py --tegning leser (med datalag.FRA_ARK = False); en endring der flytter ikke huset før det er lest inn.
        T = tegning_i_arket(a_alle, id_)
        ukjent_ark = [i['hva'] for i in a_alle.get('ikke_uttrykt', [])]
        felt = {f: dict(k, klasse=k.get('klasse') or 'ukjent') for f, k in (T.get('kilder') or {}).items()}
        EK = T.get('elementkilder') or []
        elementer = [dict(v=v[:3] + [v[9]], klasse=kl, kilde=EK[i] if isinstance(i, int) and i < len(EK) else 'ukjent opphav')
                     for v, (kl, i) in zip((T.get('bygg') or {}).get('vind') or [], T.get('elementer') or [])]
        # utfylling-v39 (midlertidig) (PAG-1831): det kartet tegner oppå tegningen, gjettet, til arket godkjennes
        Uf = (datalag.utfylling_v39() if datalag.UTFYLLING else {}).get(id_) or {}
        for v, o in zip(Uf.get('vind') or [], Uf.get('opphav') or []):
            elementer.append(dict(v=v[:3] + [v[9]], klasse='utfylling', kilde=f'{datalag.UTFYLLING_KILDE}: {o}'))
        if Uf.get('vind'):
            felt['vinduer'] = dict(klasse='utfylling', kilde=f"{len(Uf['vind'])} av {len(elementer)} er {datalag.UTFYLLING_KILDE} "
                                                             '(kilder/husregister/utfylling-v39.json)')
    else:
        ukjent_ark = []
        for f in FELT:
            if f == 'vinduer':
                continue
            k = fk.get((id_, f))
            if k is None:
                g = grunn.get(id_) or {}
                if f == 'omriss':
                    k = _grunn_omriss(g)
                elif f == 'hoyde':
                    k = dict(klasse='utfylling', kilde='standardhøyde 6,0 (grunndata)') if g.get('h') == 6.0 else \
                        dict(klasse='utfylling', kilde='tegnet_h/1,72') if g.get('tegnet_h') else dict(klasse='ukjent', kilde='grunndata (OSM)')
                elif f in ('vegg', 'tak') and x.get(f + '_kilde'):
                    k = dict(klasse=klasse_av(x[f + '_kilde']), kilde=x[f + '_kilde'][:160], dato=_dato_i(x[f + '_kilde']))
                    if k['klasse'] == 'ukjent':
                        k['klasse'] = 'tegning' if x.get('gml') else 'ukjent'
                elif f in ('vegg', 'tak'):
                    k = dict(klasse='tegning', kilde='trykkfila 2015 (grunndata)', dato='2015') if x.get('gml') else dict(klasse='ukjent', kilde='grunndata (OSM)')
                elif f in ('sokkel', 'piper') and not x.get(f) and not (f == 'piper' and x.get('arker')):
                    continue                                  # huset har ikke feltet: ingenting å kilde
                else:
                    k = dict(klasse='grunndata', kilde='grunndata')
            felt[f] = k
        elementer = []
        spor = vo.get(id_, [])
        eksakt = {json.dumps(o['v']): o for o in spor}
        for v in x.get('vind') or []:
            o = eksakt.get(json.dumps(v)) or _naer(v, spor, 0.3)
            elementer.append(dict(v=v[:3] + [v[9]], klasse=o['klasse'] if o else 'ukjent', kilde=(o or {}).get('kilde', 'ukjent opphav')))
        if id_ in datalag.dom_hus():
            # godkjent i Vegars dom (Del A): elementene står slik han godkjente dem (datalag.legg_paa_dom)
            elementer = [dict(e, klasse='dom', kilde=datalag.DOM_KILDE) for e in elementer]
    fra_tegning = 'vinduer' in felt and tegning_i_arket(a_alle, id_) is not None and id_ not in ark
    per = {}
    for e in elementer:
        per[e['klasse']] = per.get(e['klasse'], 0) + 1
    if fra_tegning and not per.get('utfylling'):
        pass                                   # vinduer: klassen står i arkets tegning.kilder
    elif fra_tegning:
        pass                                   # utfylling-v39: felt['vinduer'] satt over
    elif elementer:
        verst = 'utfylling' if per.get('utfylling') else 'ukjent' if per.get('ukjent') else max(per, key=per.get)
        felt['vinduer'] = dict(klasse=verst if any(k not in KILDET for k in per) else max(per, key=per.get),
                               kilde=', '.join(f'{k} {n}' for k, n in sorted(per.items(), key=lambda t: -t[1])))
    else:
        felt['vinduer'] = dict(klasse='ukjent', kilde='ingen vinduer i modellen')
    gml = (grunn.get(id_) or {}).get('gml')
    for f, k in felt.items():   # grunndata: trykkfila Gamlebyen 2015 for gml-husene (tegnet), ellers OSM uten kilde
        if k['klasse'] == 'grunndata':
            felt[f] = dict(k, klasse='tegning', kilde=k['kilde'] + ' (trykkfila Gamlebyen 2015, gml)', dato='2015') if gml else dict(k, klasse='ukjent')
    ikke_kildet = sorted(f for f, k in felt.items() if k['klasse'] not in KILDET)
    kk = kontroll(id_)
    if (kk and kk.get('rod')) or motsier:
        tilstand = 'roedt'
    elif ikke_kildet:
        tilstand = 'ukjent'
    elif not kk or not kk.get('alle_maalt'):
        tilstand = 'ukontrollert'          # ferdig krever at hver fasade i arket er målt og grønn (verktoy/husregister_kontroll.py)
    else:
        tilstand = 'ferdig'
    return dict(id=id_, navn=x.get('navn') or x.get('adr') or '', tilstand=tilstand, ikke_kildet=ikke_kildet,
                ikke_uttrykt=ukjent_ark, felt=felt, motsier=motsier, kilder_i_arket=kilder_i_arket(a_alle) if a_alle else {}, vinduer=dict(antall=len(elementer), per_klasse=per),
                elementer=elementer, kontroll=kk and {k: kk[k] for k in ('rod', 'dato', 'kontrollert', 'av', 'grunn') if k in kk})


def bygg_register(A=None):
    # registeret leser hele modellen, også det datalag.legg_paa_register tar ut av kartet: utfyllingen skal stå i registeret
    if A is None:
        streng, datalag.REGISTER_STRENG = datalag.REGISTER_STRENG, False
        try:
            A = datalag.alle()
        finally:
            datalag.REGISTER_STRENG = streng
    R = datalag.les('rettelser')
    grunn = {x['id']: x for x in datalag.les('bygg') if 'id' in x}
    fk, vo, ark, alle_ark = felt_kilder(R), vind_opphav(R), datalag.husark_ark(), datalag.husark_alle()
    return [les_hus(x, grunn, fk, vo, ark, alle_ark) for x in registerhus(A)]
