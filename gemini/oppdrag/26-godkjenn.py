#!/usr/bin/env python3
"""114 Mormors, steg 6 (Vegar 02.12 20:03: «Ja, men ikke skriv over dunkejongaarden og torvgaten 59b»).
   26-godkjenn.py foer      -> oppdrag/26-foer.json (alle bygg slik datalag.alle() gir dem naa)
   26-godkjenn.py godkjenn  -> godkjent.ja = true paa husene Gemini domte inn i begge runder (dom/resultat.json), kopi i runder/foer-oppdrag25/
   26-godkjenn.py etter     -> hvilke bygg er endret? Stopper (rc 3) hvis et vernet hus er endret."""
import json, os, shutil, sys
G = os.path.expanduser('~/sot-maskin/gemini-ligner'); T = os.path.expanduser('~/sot-maskin/gemini-test')
VERN = ['bnr-193867588', 'bnr-193991718']
res = json.load(open(os.path.join(T, 'dom', 'resultat.json')))
inn = sorted(i for i, v in res.items() if v['dom'] == 'inn' and i not in VERN)
hva = sys.argv[1] if len(sys.argv) > 1 else ''


def alle():
    sys.path.insert(0, G); os.chdir(G)
    import datalag
    d = datalag.alle()
    return {x['id']: json.dumps(x, sort_keys=True, ensure_ascii=False) for x in d['bygg']}, {k: json.dumps(v, sort_keys=True, ensure_ascii=False) for k, v in d.items() if k != 'bygg'}


if hva == 'foer':
    b, r = alle()
    json.dump(dict(bygg=b, rest=r), open(os.path.join(T, 'oppdrag', '26-foer.json'), 'w'), ensure_ascii=False)
    print('FOER', len(b), 'bygg')
elif hva == 'godkjenn':
    os.makedirs(os.path.join(T, 'runder', 'foer-oppdrag25'), exist_ok=True)
    likt, tekst = 0, 0
    for i in inn:
        f = os.path.join(G, 'kilder', 'husark', i + '.json')
        s = open(f, encoding='utf8').read(); a = json.loads(s)
        g = a.get('godkjent') or {}
        if g.get('ja'):
            print('alt godkjent', i); continue
        kopi = os.path.join(T, 'runder', 'foer-oppdrag25', i + '.json')
        if not os.path.exists(kopi):
            shutil.copy2(f, kopi)
        form = None
        for ind in (1, 2, 4, None):
            for hale in ('\n', ''):
                if json.dumps(a, ensure_ascii=False, indent=ind) + hale == s:
                    form = (ind, hale)
        ny = dict(g)
        ny['forrige'] = dict(ja=False, av=g.get('av'), dato=g.get('dato'))
        ny['ja'] = True
        ny['av'] = ('Vegar 02.12.2026 20:03 («ja» til 114 Mormors). Lest av Studio; Gemini domte arket mot fotoet (%s) i to runder med tegningene byttet om, '
                    'og det leste vant begge (gemini-test/dom/resultat.json).' % res[i]['bilde'])
        ny['dato'] = '2026-12-02'
        if g.get('grunn') and not g.get('aapent'):
            ny['aapent'] = 'Det som sto aapent da arket ble sluppet inn staar i «grunn». Ikke lost, bare domt bedre enn tegningen som sto.'
        a['godkjent'] = ny
        if form:
            open(f, 'w', encoding='utf8').write(json.dumps(a, ensure_ascii=False, indent=form[0]) + form[1]); likt += 1
        else:
            open(f, 'w', encoding='utf8').write(json.dumps(a, ensure_ascii=False, indent=1) + '\n'); tekst += 1
    print('GODKJENT', len(inn), 'samme filform', likt, 'ny filform (indent 1)', tekst)
elif hva == 'etter':
    f = json.load(open(os.path.join(T, 'oppdrag', '26-foer.json')))
    b, r = alle()
    endret = sorted(i for i in b if f['bygg'].get(i) != b[i]); borte = sorted(set(f['bygg']) - set(b)); nye = sorted(set(b) - set(f['bygg']))
    utenfor = [i for i in endret if i not in inn]
    print('ENDRET', len(endret), 'av dem blant de', len(inn), 'godkjente:', len([i for i in endret if i in inn]))
    print('ENDRET UTENFOR:', len(utenfor), ' '.join(utenfor[:40]))
    print('BORTE', borte[:20], 'NYE', nye[:20])
    print('ANDRE EMNER ENDRET:', [k for k in r if f['rest'].get(k) != r[k]])
    for i in utenfor[:12]:
        x0, x1 = json.loads(f['bygg'][i]), json.loads(b[i])
        print('  ', i, [k for k in set(x0) | set(x1) if x0.get(k) != x1.get(k)])
    v = [i for i in VERN if f['bygg'].get(i) != b.get(i)]
    print('VERN', 'URORT' if not v else 'ENDRET: ' + ' '.join(v))
    sys.exit(3 if v else 0)
