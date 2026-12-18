"""Regel 52 (PAG-1724, Vegar 20.11): et godkjent husark skal stå i modellen, element for element.

For hvert godkjent husark (kilder/husark/<id>.json, godkjent.ja) leses dataene slik kartet får dem (datalag, samme kode som bygg.py)
og den bygde siden (ut/enkel/index.html). Rød hvis et element i arket ikke er tegnet:
  vindu/dør/åpning/port   et element i bygget (vind) på samme sted (±0,15 m), med samme type (typ/bue/ant) og mål (±0,05 m)
  ark                     en frontispis med samme bredde og høyde
  trapp                   en trapp foran samme sted
  bånd, sokkel, takform   feltet satt med arkets verdier (takformen også i takflatene: halvvalm = gavlen slutter under mønet)
  farger                  vegg og tak som i arket
Og den bygde siden må ha tegnekoden for hver form (src/07: frontispiser, trapper, baand, og shaderkodene 6–9).
Det arket selv sier ikke kan uttrykkes (ikke_uttrykt, med grunn), listes, men gir ikke rødt: det står i arket og i rapporten."""
import os, sys, json, math
from _felles import ROT, rapport
sys.path.insert(0, ROT)
import datalag  # noqa: E402
sys.path.insert(0, os.path.join(ROT, 'verktoy'))
import takakse  # noqa: E402

A = datalag.alle(); B = {x['id']: x for x in A['bygg']}
html = open(os.path.join(ROT, 'ut', 'enkel', 'index.html'), encoding='utf8').read() if os.path.exists(os.path.join(ROT, 'ut', 'enkel', 'index.html')) else ''
KODE = {'frontispiser': 'b.frontispiser', 'trapper': 'b.trapper', 'baand': 'b.baand', 'krysspost': 'spross>5.5 && spross<6.5',
        'tredelt': 'spross>6.5 && spross<7.5', 'teglbue': 'spross>7.5 && spross<8.5', 'overlys/plankeport': 'spross>8.5 && spross<9.5', 'oval': 'dot(q,q)>1.',
        'hvit ramme i karm': 'bue>3.5 && bue<4.5', 'tettet åpning': 'spross>10.5 && spross<11.5', 'lykt': 'spross>11.5 && spross<12.5', 'nedløp': 'spross>12.5 && spross<13.5',
        # PAG-1756 (Tøihuset): rundbue med strålende sprosser, rund plankeport, glassdør/luke, tettet bue, skodde, ramper, murstein, forvitret tak, felt
        'rundbue med stråler': 'bue>4.5 && bue<5.5', 'rund plankeport': 'spross>13.5 && spross<14.5', 'rund glassdør': 'spross>14.5 && spross<15.5',
        'tettet bue': 'spross>15.5 && spross<16.5', 'skodde': 'spross>16.5 && spross<17.5', 'luke': 'spross>17.5 && spross<18.5', 'ramper': 'b.ramper',
        'murstein': 'tegl>0.5 && lp.y>0.', 'forvitret tak': 'forv>0.5', 'veggfelt': 'b.veggfelt',
        'fasadefelt/tegn': 'b.fasadefelt', 'plattform': 'bygPlattform', 'kanon': 'bygKanon'}   # PAG-1758 (Provianthuset)
linjer, ok, n_el = [], True, 0
for k, s in KODE.items():
    if s not in html:
        ok = False; linjer.append(f'FEIL bygd side mangler tegnekoden for {k} ({s})')
for id_, a in datalag.husark_ark().items():
    x = B.get(id_)
    if not x:
        ok = False; linjer.append(f'FEIL {id_}: bygget finnes ikke'); continue
    D_ = [y for y in B.values() if y.get('del_av') == id_]
    if D_:
        # deler[] i arket (PAG-1892): åpningene på en dels vegg tegnes i delen; arkets elementer leses fra huset og delene samlet
        x = dict(x, vind=list(x.get('vind') or []) + [w for y in D_ for w in y.get('vind') or []])
    if id_ not in html:
        ok = False; linjer.append(f'FEIL {id_}: ikke i den bygde siden')
    H = a['hus']; mangler = []
    if x.get('vegg') != H['vegg']: mangler.append('veggfarge')
    if x.get('tak') != H['tak']: mangler.append('takfarge')
    if H.get('sokkel') and (x.get('sokkel') or {}).get('h') != H['sokkel']['h']: mangler.append('sokkel')
    if H.get('baand') and not x.get('baand'): mangler.append('bånd')
    # per fasade (PAG-1986): fasader[].vegg gir en flate i fasadefelt, fasader[].baand et bånd med normal (B.n) langs fasaden
    if any(F.get('vegg') for F in a['fasader']) and not any(f.get('farge') in [F.get('vegg') for F in a['fasader']] for f in x.get('fasadefelt') or []): mangler.append('veggfarge per fasade')
    if any(datalag._baand_liste(F.get('baand')) for F in a['fasader']) and not any(B.get('n') for B in x.get('baand') or []): mangler.append('bånd per fasade')
    for nk, felt_ in (('takarker', 'arker'), ('takvinduer', 'takvinduer'), ('piper', 'piper')):
        if H.get(nk) is not None and len(x.get(felt_) or []) != len(H[nk]): mangler.append(nk)
    if H.get('vegg_monster') == 'tegl' and not x.get('vegg_tegl'): mangler.append('murstein')
    if H.get('tak_forvitret') and not x.get('tak_forvitret'): mangler.append('forvitret tak')
    T = H.get('takform')
    if T:
        if x.get('takform') != T['form']: mangler.append('takform ' + T['form'])
        if T['form'] == 'halvvalm' and not T.get('ende'):
            # ender fra tak_til_ark.py (PAG-1760): xy er mønets endepunkt. En gavl til mønet har et takpunkt i mønehøyde der;
            # halvvalmen trekker mønet inn, så det står ikke noe takpunkt i mønehøyde innen 0,8 m fra punktet
            topp = max(q[2] for f in x['tak2'] for q in f)
            for E in T.get('ender') or []:
                if E.get('form') == 'halvvalm' and any(math.hypot(q[0] - E['xy'][0], q[1] - E['xy'][1]) < 0.8 and q[2] >= topp - 0.3
                                                      for f in x['tak2'] for q in f):
                    mangler.append('halvvalm (gavlen går til mønet)')
        elif T['form'] == 'halvvalm':
            F = next(f for f in a['fasader'] if f['navn'] == T['ende'])
            (ax, ay), (ex, ey), _, FL = datalag._fasade_ramme(F)
            def paa(q):   # punktet ligger på gavlveggen (linja mellom hjørnene)
                t = (q[0] - ax) * ex + (q[1] - ay) * ey
                return -0.3 <= t <= FL + 0.3 and abs((q[0] - ax) * ey - (q[1] - ay) * ex) < 0.3
            gavl = [q for f in x['tak2'] for q in f if paa(q)]
            topp = max(q[2] for f in x['tak2'] for q in f)
            if not gavl or max(q[2] for q in gavl) >= topp - 0.3:
                mangler.append('halvvalm (gavlen går til mønet)')
    # fasadefelt og tegn (PAG-1758): hvert felt/tegn har minst én flate i sin farge på fasaden, i fasadens plan
    for F in a['fasader']:
        ft = [e for e in F['elementer'] if datalag.er_fasadefelt(e)]
        if ft:
            (ax, ay), _, _, _ = datalag._fasade_ramme(F)
            her = [f for f in x.get('fasadefelt') or [] if abs(f['a'][0] - ax) < 0.01 and abs(f['a'][1] - ay) < 0.01]
            for e in ft:
                if not any(f['farge'] == list(e['farge']) for f in her):
                    mangler.append(f"{F['navn']}: {e['form']} {e.get('navn') or e.get('tegn')}")
    if H.get('plattform'):   # plattformen med kanonene (PAG-1758)
        Pl = x.get('plattform') or {}
        if len(Pl.get('kanoner') or []) != len(H['plattform'].get('kanoner') or []) or not Pl.get('dekke_p'):
            mangler.append('plattform/kanoner')
    for F in a['fasader']:
        for e in F['elementer']:
            n_el += 1
            if datalag.er_fasadefelt(e):
                continue
            if e['form'] == 'ark':
                if not any(abs(math.hypot(f['b'][0] - f['a'][0], f['b'][1] - f['a'][1]) - e['b']) < 0.05 and abs(f['reis'] - (e['reis'] if e.get('takfot') is None else e['spiss'] - e['takfot'])) < 0.05 for f in x.get('frontispiser') or []):   # fløy gjennom taket: takfot/spiss (deler-16122026)
                    mangler.append(f"{F['navn']}: ark u {e['u']}")
                continue
            if e['form'] == 'felt':   # pusset felt (PAG-1756): et veggfelt med arkets ender, farge og høyde
                v0 = datalag.husark_element_vektor(F, dict(e, form='dor', u=e['u'] - e['b'] / 2, h=0, farge=None))
                if not any(math.hypot(f[0] - v0[0], f[1] - v0[1]) < 0.15 and list(f[4:7]) == [int(c) for c in e['farge']] and abs(f[8] - e['z'] - e['h']) < 0.05
                           for f in x.get('veggfelt') or []):
                    mangler.append(f"{F['navn']}: felt u {e['u']}")
                continue
            if e['form'] == 'rampe':
                v0 = datalag.husark_element_vektor(F, dict(e, form='dor', h=0, farge=None))
                if not any(math.hypot(r['x'] - v0[0], r['y'] - v0[1]) < 0.15 and abs(r['lengde'] - e['lengde']) < 0.05 for r in x.get('ramper') or []):
                    mangler.append(f"{F['navn']}: rampe u {e['u']}")
                continue
            if e['form'] == 'trapp':
                v0 = datalag.husark_element_vektor(F, dict(e, form='dor', h=0, farge=None))
                if not any(math.hypot(t['x'] - v0[0], t['y'] - v0[1]) < 0.15 and t['trinn'] == e.get('trinn', 4) for t in x.get('trapper') or []):
                    mangler.append(f"{F['navn']}: trapp u {e['u']}")
                continue
            v = datalag.husark_element_vektor(F, e)
            if v is None:
                mangler.append(f"{F['navn']}: {e['form']} (ukjent form)"); continue
            if e['form'] in ('lykt', 'skodde') and e.get('ut'):   # lykt som står ut (PAG-1749): to plater på tvers av veggen, bue 0 og 1, ut fra veggpunktet
                bues = {w[10] for w in x.get('vind') or [] if w[11] == v[11] and math.hypot(w[0] - v[0], w[1] - v[1]) < e['b'] / 2 + 0.15
                        and abs(w[2] - v[2]) < 0.15 and abs(w[7] - v[7]) < 0.05 and abs(w[8] - v[8]) < 0.05}
                if bues != {0, 1}:
                    mangler.append(f"{F['navn']}: {e['form']} (ut) u {e['u']} z {e['z']}")
                continue
            if e.get('ut'):   # åpning som står ut fra veggen i en del (karnappens front, PAG-1974): samme forskyvning som legg_paa_husark
                _, _, (nx_, ny_), _ = datalag._fasade_ramme(F)
                v[0], v[1] = round(v[0] + nx_ * float(e['ut']), 2), round(v[1] + ny_ * float(e['ut']), 2)
            if not any(math.hypot(w[0] - v[0], w[1] - v[1]) < 0.15 and abs(w[2] - v[2]) < 0.15 and w[9:12] == v[9:12]
                       and abs(w[7] - v[7]) < 0.05 and abs(w[8] - v[8]) < 0.05 for w in x.get('vind') or []):
                mangler.append(f"{F['navn']}: {e['form']} {e.get('type', '')} u {e['u']} z {e['z']}")
    if mangler:
        ok = False; linjer.append(f"FEIL {id_} {a.get('navn', '')}: ikke tegnet: " + '; '.join(mangler))
    else:
        linjer.append(f"OK {id_} {a.get('navn', '')}: alle {sum(len(f['elementer']) for f in a['fasader'])} elementer, farger, sokkel, bånd og takform tegnet")
    for i in a.get('ikke_uttrykt', []):
        linjer.append(f"  ikke uttrykt (står i arket): {i['hva']} – {i['hvorfor']}")
if not datalag.husark_ark():
    linjer.append('ingen godkjente husark')
# Husregisteret (PAG-1738): regelen dekker alle husene i registeret. For hus uten godkjent husark skal det kartet tegner, ha kilde:
# hvert vindu, hver dør og port har et kildet opphav (husregister.vind_opphav), og en vegg-/takfarge som var utfylling står som
# den nøytrale fargen. Tilstanden per hus (ferdig / ukontrollert / ukjent / rødt) står i registeret og telles her.
import husregister as HR  # noqa: E402
R_ = datalag.les('rettelser'); VO = HR.vind_opphav(R_); FK = HR.felt_kilder(R_); ARK = datalag.husark_ark()
reg = HR.registerhus(A); n_gj = 0; DOMHUS = datalag.dom_hus()
UTF = datalag.utfylling_v39() if datalag.UTFYLLING else {}
DATALAG_UTF = datalag.UTFYLLING_KILDE
# Godkjent hus (husark eller Vegars dom) som tegner utfylling-v39: rødt. Arket eier huset; laget skal være borte for det.
n_utf_god = 0
for id_, u in UTF.items():
    if id_ in ARK or id_ in DOMHUS:
        her = {json.dumps(w) for w in (B.get(id_) or {}).get('vind') or []}
        n = sum(1 for v in u.get('vind') or [] if json.dumps(v) in her)
        if n:
            ok = False; n_utf_god += 1; linjer.append(f"FEIL {id_}: godkjent, men tegner {n} elementer {datalag.UTFYLLING_KILDE}")
n_utf = sum(len(u.get('vind') or []) for i, u in UTF.items() if i not in ARK and i not in DOMHUS)
# Godkjent hus med utfylling-v39 på vegger uten lesning (Fable-mottak 24.11 07:20, pkt. 3): grønt bare når hvert element som
# tegnes står på en fri vegg arket ikke har noen lesning for, og over 0,6 m fra alle fasadene arket leser.
sys.path.insert(0, os.path.join(ROT, 'verktoy'))
import vegglesning as VL  # noqa: E402
UL = datalag.utfylling_ulest() if datalag.UTFYLLING else {}
n_ul = n_ul_hus = 0
if UL:
    VGOD = VL.vegger_godkjent(A, ARK, set(DOMHUS))
    for id_, u in sorted(UL.items()):
        if id_ not in ARK or id_ in DOMHUS:
            continue
        her = {json.dumps(w) for w in (B.get(id_) or {}).get('vind') or []}
        tegnet = [v for v in u.get('vind') or [] if json.dumps(v) in her]
        LL = datalag.lest_linjer(ARK[id_]); uv = [r['w'] for r in VGOD.get(id_, []) if r['lest'] < VL.LEST_GRENSE and not r['kilde_blank']]
        galt = [v for v in tegnet if not datalag.ulest(v, LL) or not any(VL.paa_vegg(v, w) for w in uv)]
        if galt:
            ok = False; linjer.append(f"FEIL {id_}: godkjent, {len(galt)} av {len(tegnet)} elementer {datalag.UTFYLLING_KILDE_ULEST} "
                                      "står på en vegg arket leser")
        n_ul += len(tegnet); n_ul_hus += bool(tegnet)
for x in reg:
    if x['id'] in ARK or x['id'] in DOMHUS:       # godkjent husark, eller godkjent i Vegars dom (Del A, datalag.legg_paa_dom)
        continue
    spor = VO.get(x['id'], []); eks = {json.dumps(o['v']): o for o in spor}; gj = []
    # åpninger fra arkets tillegg har egen kilde (vind_kilde i tillegget; PAG-1789: luka i geitehuset pb-30)
    fra_tillegg = {json.dumps(v) for v in ((datalag.husark_alle().get(x['id']) or {}).get('tillegg') or {}).get('vind') or []}
    # utfylling-v39 (midlertidig) (PAG-1831, Vegar 24.11 valg A): lov på hus som ikke er godkjent, merket i registeret; telles under
    fra_utf = {json.dumps(v) for v in (UTF.get(x['id']) or {}).get('vind') or []}
    # ligner (A6): arkets leste elementer har kilden i arket (husark), ikke i rettelseslaget
    if x['id'] in datalag.ligner():
        _a = datalag.husark_alle()[x['id']]
        _t = datalag.legg_paa_utfylling(datalag.legg_paa_tillegg(json.loads(json.dumps(_a['tegning']['bygg'])), _a), UTF.get(x['id']))
        fra_utf |= {json.dumps(v) for v in datalag.ligner_elementer(_t, datalag.ligner_fordel(_t, _a['tegning'].get('deler'), _a)[x['id']])[0]}
    for v in x.get('vind') or []:
        if json.dumps(v) in fra_tillegg or json.dumps(v) in fra_utf:
            continue
        o = eks.get(json.dumps(v)) or HR._naer(v, spor, 0.3)
        if o is not None and o['klasse'] not in HR.KILDET:
            gj.append(f"{o['klasse']} vindu ({v[0]}, {v[1]})")
    # Farger som var utfylling, tegnes videre som arvet (PAG-1738, Fable 22.11 09:29) og står ukjent i registeret; regelen
    # sjekker dem ikke her. Vakt c i rask.sh (verktoy/fargevakt.py) stopper en fargeendring uten ny kilde i arket.
    if gj:
        ok = False; n_gj += 1; linjer.append(f"FEIL {x['id']} {x.get('navn') or ''}: tegner utfylling: " + '; '.join(gj[:4]) + (' …' if len(gj) > 4 else ''))
# Kartet bygges bare fra arkene (PAG-1738, CEO 22.11 pkt. 3): hvert hus i registeret uten godkjent husark og utenfor Vegars dom
# tegnes nøyaktig som tegningen i arket (datalag.bygg_fra_arkene). Rødt hvis kartet tegner noe annet enn arket, eller arket mangler
# tegning. Om tegningen er eldre enn råmaterialet, står i registeret (tegning_foreldet), og gir ikke rødt: arket er sannheten.
ALLE_ARK = datalag.husark_alle(); n_ark = 0
def med_logikk(y):
    """Huset slik arket vil ha det, med regelen for trapp og gesims (naboene fra kartet). Materiallaget (vegg-materiale.json)
    er fortsatt ukjent for regelen, som før."""
    k = B.get(y['id']) or {}
    if k.get('skjul'):
        return y
    mat = {f: k[f] for f in ('vegg_tegl_lest', 'vegg_panel', 'vegg_puss') if f in k and f not in y}     # bare til å regne gesimsen
    y = dict(y, **mat)
    datalag.legg_paa_logikk({'bygg': [q if q['id'] != y['id'] else y for q in B.values()]}, bare={y['id']})
    return {f: v for f, v in y.items() if f not in mat}


LIG = datalag.ligner(); n_lig = n_lig_el = n_lig_ut = 0
for x in reg:
    if x['id'] in ARK or x['id'] in DOMHUS:
        continue
    T = (ALLE_ARK.get(x['id']) or {}).get('tegning') or {}
    if not T.get('bygg'):
        ok = False; linjer.append(f"FEIL {x['id']} {x.get('navn') or ''}: arket har ingen tegning"); continue
    # tillegget i arket (PAG-1789: rampe og geitelinja på Krutthuset) legges oppå tegningen samme vei som i datalaget
    forvent = datalag.legg_paa_utfylling(datalag.legg_paa_tillegg(json.loads(json.dumps(T['bygg'])), ALLE_ARK.get(x['id']) or {}), UTF.get(x['id']))
    # LIGNER (ligner-16122026, regel A6): de leste fasadene i arket legges på tegningen (datalag.legg_paa_ligner). Hvert lest
    # element (vindu, dør, port, trapp) skal stå i kartet; ellers rødt
    UD = datalag.utfylling_deler(T['bygg'], T.get('deler'), UTF.get(x['id']))     # PAG-1976: utfyllingen på delenes vegger
    DL = json.loads(json.dumps(T.get('deler') or []))
    for y in DL:
        if UD.get(y['id']):
            y['vind'] = list(y.get('vind') or []) + UD[y['id']]
    if x['id'] in LIG:
        # rettingene per element (fredag-1): hvert lest element er tegnet, eller står i loggen som tatt ut med grunn
        # sammensatt hus (fredag-2): fasaden står på kroppen veggen hører til, så tellingen går over hovedkroppen og delene
        LA = datalag.ligner_fordel(forvent, T.get('deler'), ALLE_ARK[x['id']])
        feil_l = None
        for k, (kropp, kart) in enumerate([(forvent, x)] + [(y, B.get(y['id']) or {}) for y in DL]):
            ak = LA[kropp['id']]
            if k and not ak['fasader']:
                continue
            rv, rt, _, _ = datalag.ligner_raa(kropp, ak)
            lv, lt, _, _ = datalag.ligner_elementer(kropp, ak)
            tatt = [g for _, hva, g in datalag.ligner_logg(kropp, ak) if hva == 'tatt ut']
            datalag.legg_paa_ligner(kropp, ak)
            if len(rv) + len(rt) != len(lv) + len(lt) + len(tatt) or not all(tatt):
                feil_l = f"{len(rv) + len(rt)} leste elementer på {kropp['id']}, men {len(lv) + len(lt)} tegnet og {len(tatt)} tatt ut med grunn"; break
            n_lig_ut += len(tatt)
            her = {json.dumps(w) for w in kart.get('vind') or []}
            mangler_l = sum(1 for w in lv if json.dumps(w) not in her) + sum(1 for t in lt if t not in (kart.get('trapper') or []))
            if mangler_l:
                feil_l = f"{mangler_l} leste elementer er ikke tegnet på {kropp['id']}"; break
            n_lig_el += len(lv) + len(lt)
        if feil_l:
            ok = False; linjer.append(f"FEIL {x['id']} {x.get('navn') or ''}: ligner, {feil_l}"); continue
        n_lig += 1
    # takaksen (PAG-1950): kartet legger taket i tegningen om til hovedfasaden (datalag.alle -> takakse.rett_alle, b79d03e). Det
    # forventede taket går gjennom samme steg, så regelen ser bare avvik fra arket, ikke takaksen. takakse-koden er urørt.
    forvent = takakse.rett_alle({'bygg': [forvent]})['bygg'][0]
    forvent = med_logikk(forvent)          # trapp under dør og gesims for alle hus (fredag-3), samme steg som i datalag.alle()
    if json.dumps(forvent, sort_keys=True) != json.dumps(x, sort_keys=True):
        ok = False; linjer.append(f"FEIL {x['id']} {x.get('navn') or ''}: kartet tegner noe annet enn arket"); continue
    # delene i tegningen (PAG-1970, omriss_dom skrevet inn i arket): hver del tegnes nøyaktig som tegningen, gjennom samme takakse
    galt_del = []
    for y in DL:
        fy = med_logikk(takakse.rett_alle({'bygg': [y]})['bygg'][0])
        if json.dumps(fy, sort_keys=True) != json.dumps(B.get(y['id']), sort_keys=True):
            galt_del.append(y['id'])
    if galt_del:
        ok = False; linjer.append(f"FEIL {x['id']} {x.get('navn') or ''}: kartet tegner delene {', '.join(galt_del)} annerledes enn arket"); continue
    n_ark += 1
linjer.insert(0, f"kartet bygges fra arkene: {n_ark} hus tegnet nøyaktig som arkets tegning, {len(ARK)} fra godkjent husark, "
              f"{sum(1 for x in reg if x['id'] in DOMHUS)} fra Vegars dom")
linjer.insert(1, f"ligner (A6, kilder/husark-ligner.json): {n_lig} hus tegner arkets leste fasader, {n_lig_el} leste elementer tegnet, {n_lig_ut} tatt ut med grunn (rapport/ligner/liste.md)")
T_ = {}
p_ = os.path.join(HR.REG_DIR, 'register.json')
if os.path.exists(p_):
    for h in json.load(open(p_, encoding='utf8'))['hus']:
        T_[h['tilstand']] = T_.get(h['tilstand'], 0) + 1
linjer.insert(0, f"{DATALAG_UTF}: {n_utf} elementer på {sum(1 for i in UTF if i not in ARK and i not in DOMHUS)} hus uten godkjent ark "
              f"(lov, merket i registeret); {n_utf_god} godkjente hus tegner utfylling for hus uten ark")
linjer.insert(1, f"{datalag.UTFYLLING_KILDE_ULEST}: {n_ul} elementer på {n_ul_hus} godkjente hus, alle på frie vegger uten lesning"
              if ok or not n_ul else f"{datalag.UTFYLLING_KILDE_ULEST}: {n_ul} elementer på {n_ul_hus} godkjente hus")
linjer.insert(0, f"husregisteret: {len(reg)} hus, {len(ARK)} med godkjent husark, {n_gj} tegner utfylling uten merke; tilstand " +
              ', '.join(f'{k} {v}' for k, v in sorted(T_.items())))
sys.exit(0 if rapport('52_husark_tegnet', ok, linjer) else 1)
