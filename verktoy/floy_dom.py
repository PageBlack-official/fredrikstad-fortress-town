#!/usr/bin/env python3
"""Tverrfløyer fra høydemodellen, hele byen (tak-hele-byen-16122026 del B). Måten fra proeve-marketenteriet-16122026/se/dom-rute.py:
DOM − DTM lest i husets egne akser (rute 0,5 m), her for alle hus tak_dom.json har målt som ett rektangel.

Per langvegg: hovedtakets flate er takfot + (møne − takfot) · d / (B/2), d = avstanden inn fra veggen. En tverrfløy er en strekning
langs veggen der
  - taket 1,5–2,5 m inn står minst 1,0 m over hovedtakets flate (tverrmønet), og
  - høyden ved vegglivet (0,5–1,0 m inn) er minst takfot + 1,0 (fløyen når helt ut til langveggen: «fløy gjennom taket»),
  - minst 2,0 m bred, og ikke nærmere enn 1,0 m fra endene.
Ikke en tverrfløy, men husets eget møne (fredag-2, sett på nært hold): toppen går gjennom hele dybden (laveste topp ≤ 0,35 av møne −
takfot under mønet), og utenfor strekningen finnes ikke noe hovedmøne på langs (midten ≤ 0,15 over vegglivet og ≥ 0,9 under mønet).
Da er «fløyen» gavlen til et hus der mønet går på tvers av målt akse: av, med grunn.
Det som ikke når veggen er ark, og står ikke her. spiss = p90 av høyden over strekningen, fløyens takfot = p25 av høyden ved
vegglivet i strekningens ytterste 0,5 m.
Klar (slås på i kartet: frontispis med gjennom, datalag.legg_paa_tak_dom): bredde 2,5–8 m, spiss ≤ møne + 1,0, under 10 % under
trekroner. Resten står i lista som forslag.
Hus med navn (landemerker): `paa: false` (forslag), bortsett fra fløyer over 4 m brede som reiser seg over 1,5 m over hovedtaket
(et kjennetegn folk ser). Vegars lag: alltid forslag. `paa` i floy_dom.json er bryteren datalag leser; en fløy med
`paa_laast: true` beholder sin `paa` når skriptet kjøres på nytt (slå av/på etter dom uten ny kode).

    ~/sot-maskin/py/bin/python verktoy/floy_dom.py [--tørt]
-> kilder/husregister/floy_dom.json og rapport/tak-dom/floyer.md"""
import json, os, sys
import numpy as np

os.environ['TAK_DOM_ENDER'] = '0'
ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT, 'verktoy'))
import datalag  # noqa: E402
import tak_dom  # noqa: E402

UT = os.path.join(ROT, 'kilder', 'husregister', 'floy_dom.json')
LISTE = os.path.join(ROT, 'rapport', 'tak-dom', 'floyer.md')
STEG = 0.5


def finn(m, HO):
    E0, E1 = np.array(m['ende_xy'], float)
    L, B = m['L'], m['B']; hm = B / 2
    u = (E1 - E0) / np.linalg.norm(E1 - E0); w = np.array([-u[1], u[0]]); c = (E0 + E1) / 2
    s = np.arange(-L / 2 + STEG / 2, L / 2, STEG)
    tf, mo = m['takfot'], m['mone']
    ut = []
    for sgn, vegg in ((1, 'venstre'), (-1, 'hoyre')):          # venstre/høyre om mønet sett fra ende 1 mot ende 2
        def Z(d):
            p = c[None, :] + u[None, :] * s[:, None] + w[None, :] * sgn * (hm - d)
            E, N = HO.utm(p).T
            return HO.z(E, N)
        zw = np.nanmedian(np.stack([Z(0.5), Z(0.75), Z(1.0)]), 0)
        rest = np.nanmedian(np.stack([Z(d) - (tf + (mo - tf) * d / hm) for d in (1.5, 2.0, 2.5)]), 0)
        # mot sidens eget nivå: et bratt eller lavt hovedtak flytter hele siden, en fløy står over resten av siden
        rest = rest - max(0.0, float(np.nanmedian(rest)))
        ok = (zw >= tf + 1.0) & (rest >= 1.0) & (np.abs(s) <= L / 2 - 1.0)
        i = 0
        while i < len(s):
            if not ok[i]:
                i += 1; continue
            j = i
            while j + 1 < len(s) and ok[j + 1]:
                j += 1
            b = (j - i + 1) * STEG
            if b >= 2.0:
                zz = np.concatenate([Z(d)[i:j + 1] for d in np.arange(0.5, hm, 0.5)])
                spiss = float(np.nanpercentile(zz, 90))
                kant = np.concatenate([zw[i:i + 1], zw[j:j + 1]])
                tff = float(np.nanpercentile(kant, 25))
                midt = float(np.nanmax(zw[i:j + 1]))
                # egen gavl: høyden ved vegglivet står høyere midt i fløyen enn i kantene, og spissen minst 1 m over fløyens takfot
                if spiss - tff >= 1.0 and midt - tff >= 0.5:
                    ut.append(dict(vegg=vegg, side=sgn, s=round(float((s[i] + s[j]) / 2), 2), b=round(b, 1),
                                   takfot=round(tff, 1), spiss=round(spiss, 1),
                                   over_tak=round(float(np.nanmedian(rest[i:j + 1])), 1)))
            i = j + 1
    return ut


def eget_mone(m, f, HO):
    """True når strekningen er husets egen mønegavl, ikke en tverrfløy (se over)."""
    E0, E1 = np.array(m['ende_xy'], float); L, B = m['L'], m['B']; H = m['mone'] - m['takfot']
    u = (E1 - E0) / np.linalg.norm(E1 - E0); w = np.array([-u[1], u[0]]); c = (E0 + E1) / 2
    s = np.arange(-L / 2 + 0.75, L / 2 - 0.5, STEG); t = np.arange(-B / 2 + 0.75, B / 2 - 0.5, STEG)
    S, T = np.meshgrid(s, t, indexing='ij')
    Z = HO.z(*np.moveaxis(HO.utm(np.stack([c[0] + u[0] * S + w[0] * T, c[1] + u[1] * S + w[1] * T], -1)), -1, 0))
    inne = np.abs(s - f['s']) <= f['b'] / 2; ute = np.abs(s - f['s']) > f['b'] / 2 + 1
    if inne.sum() < 3 or ute.sum() < 3 or H <= 0:
        return False
    gjennom = m['mone'] - min(float(np.nanmax(Z[inne][:, k])) for k in range(len(t)))
    midt = float(np.nanmedian(Z[ute][:, np.abs(t) < 1.0])); kant = float(np.nanmedian(Z[ute][:, np.abs(t) > B / 2 - 1.3]))
    return gjennom <= 0.35 * H and midt - kant <= 0.15 * H and m['mone'] - midt >= 0.9 * H


def main(tort=False):
    TD = json.load(open(os.path.join(ROT, 'kilder', 'husregister', 'tak_dom.json'), encoding='utf8'))['hus']
    HO = tak_dom.Hoyde()
    A = datalag.alle(); ind = {x['id']: x for x in A['bygg'] if not x.get('skjul')}
    vegar = {r['id'] for r in datalag.vegar_linjer() if r['felt'] == 'takform'} | set(datalag.dom_hus())
    god = datalag.husark_ark()
    hus, rader = {}, []
    gammel = (json.load(open(UT, encoding='utf8')).get('hus') or {}) if os.path.exists(UT) else {}
    for id_, m in sorted(TD.items()):
        if m.get('status') != 'målt' or str(m.get('form', '')).startswith('fløyer') or 'ende_xy' not in m or id_ not in ind:
            continue
        if m['mone'] - m['takfot'] < 1.5:
            continue
        F = finn(m, HO)
        if not F:
            continue
        x = ind[id_]
        for f in F:
            grunner = []
            if not 2.5 <= f['b'] <= 8.0:
                grunner.append(f"bredde {f['b']} m")
            if f['spiss'] > m['mone'] + 1.0:
                grunner.append(f"spiss {f['spiss']} over møne + 1,0 ({m['mone']})")
            if (m.get('under_tre') or 0) > 0.10:
                grunner.append(f"{m['under_tre']:.0%} under trekroner")
            if id_ in vegar:
                grunner.append('Vegars lag')
            if id_ in god:
                grunner.append('godkjent husark (fløyer legges i arket)')
            if (x.get('geometri_dom') or {}).get('av') == 'verktoy/deler_inn.py':
                grunner.append('huset er delt i egne kropper (deler[])')
            if eget_mone(m, f, HO):
                grunner.append('husets eget møne på tvers av målt akse, ikke en fløy')
            if x.get('navn') and not (f['b'] > 4.0 and f['over_tak'] > 1.5):
                grunner.append('hus med navn (landemerke): forslag, fløyen er ikke over 4 m bred og 1,5 m over taket')
            if any(fr.get('gjennom') for fr in x.get('frontispiser') or []):
                grunner.append('har alt fløy gjennom taket')
            if str(x.get('takform') or '').split(':')[-1].startswith(('pult', 'flatt', 'knekk', 'vinkel', 'atrium')) or x.get('_knekk'):
                grunner.append(f"takform {x.get('takform') or 'knekk'}")
            f['sikkerhet'] = 'klar' if not grunner else 'forslag'
            f['paa'] = not grunner
            if grunner:
                f['grunn'] = '; '.join(grunner)
            gl = next((g for g in (gammel.get(id_) or {}).get('floyer') or []
                       if g.get('paa_laast') and g.get('vegg') == f['vegg'] and abs(g.get('s', 1e9) - f['s']) < 1.0), None)
            if gl:
                f['paa'] = bool(gl['paa']); f['paa_laast'] = True
            rader.append((id_, (x.get('navn') or '').replace('|', '/')[:40], f))
        hus[id_] = dict(floyer=F, ende_xy=m['ende_xy'], L=m['L'], B=m['B'], mone=m['mone'], takfot=m['takfot'],
                        kilde='DOM − DTM 1 m i husets akser, rute 0,5 m (verktoy/floy_dom.py)')
    klare = [r for r in rader if r[2]['paa']]
    L_ = ['# Tverrfløyer fra høydemodellen (fløy gjennom taket)', '',
          f'Skrevet av verktoy/floy_dom.py. {len(rader)} fløyer funnet på {len(hus)} hus; {len(klare)} klare er slått på, '
          f'{len(rader) - len(klare)} står som forslag.', '',
          '| id | navn | vegg | s (m fra midten) | b | takfot | spiss | over hovedtaket | sikkerhet | grunn |', '|---|---|---|---|---|---|---|---|---|---|']
    L_ += [f"| {i} | {n} | {f['vegg']} | {f['s']} | {f['b']} | {f['takfot']} | {f['spiss']} | {f['over_tak']} | {f['sikkerhet']} | {f.get('grunn', '')} |"
           for i, n, f in rader]
    os.makedirs(os.path.dirname(LISTE), exist_ok=True)
    open(LISTE, 'w', encoding='utf8').write('\n'.join(L_) + '\n')
    if not tort:
        json.dump(dict(meta=dict(om=__doc__.split('\n\n')[0]), hus=hus), open(UT, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print(len(rader), 'fløyer på', len(hus), 'hus;', len(klare), 'klare')


if __name__ == '__main__':
    main('--tørt' in sys.argv or '--tort' in sys.argv)
