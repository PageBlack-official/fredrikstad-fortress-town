#!/usr/bin/env python3
"""Vakta for husregisteret (PAG-1738 punkt 6, Vegar 21.11: «hendelsesstyrt for alltid»).

Ser etter NYE kilder og sier hvilke hus de gjelder. Ingen batch-kontroll: et hus kontrolleres på nytt bare når en ny kilde ser det.

    python3 verktoy/husregister_vakt.py           finn nye kilder siden sist, legg hendelser i kilder/husregister/hendelser.json
    python3 verktoy/husregister_vakt.py --tørt    vis bare hva som er nytt
    python3 verktoy/husregister_vakt.py start     første gang: alt som finnes nå, er «sett» (ingen hendelser)

Kildene vakta ser på:
  Street View   panoramalageret (kilder/gate/sv_lager*.json, kilder/husark/sv_lager-hus.json) med dato per panorama. Lageret
                fylles av `node verktoy/sv_lager.mjs` (synlig Chromium, stopper ved robotsjekk). Et panorama vakta ikke har sett,
                eller et kjent panorama med nyere dato, er nytt. For hvert nytt panorama prøves husenes gatefasader med
                husark_bilde.velg (foran fasaden, 4–45 m, høyst 65° fra normalen, fri sikt, hindre): bare husene der panoramaet
                faktisk ser en fasade, får en hendelse.
  Kildearkivet  kilder/arkiv/<bnr>/ (dokumenter, tegninger og bilder lastet ned én gang, med dato). En ny eller endret fil
                (sha1) gir en hendelse på det huset.
Hva som er sett, står i kilder/husregister/vakt.json. Hendelsene (kø) i kilder/husregister/hendelser.json; den som leser et
hus på nytt (husark, kontrollen i steg 3), setter `behandlet` på hendelsen.
"""
import hashlib, json, math, os, sys, time

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT); sys.path.insert(0, os.path.join(ROT, 'verktoy'))
import datalag, husregister as HR  # noqa: E402

VAKT = os.path.join(HR.REG_DIR, 'vakt.json')
HEND = os.path.join(HR.REG_DIR, 'hendelser.json')
ARKIV = os.path.join(ROT, 'kilder', 'arkiv')


def _les(p, tom):
    return json.load(open(p, encoding='utf8')) if os.path.exists(p) else tom


def _skriv(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1); f.write('\n')


def panoramaer():
    import husark_bilde as HB
    return {k: (P, v) for k, P, v in HB.panoramaer()}


def arkivfiler():
    ut = {}
    if not os.path.isdir(ARKIV):
        return ut
    for bnr in sorted(os.listdir(ARKIV)):
        d = os.path.join(ARKIV, bnr)
        if not os.path.isdir(d):
            continue
        for rot, _, filer in os.walk(d):
            for f in filer:
                p = os.path.join(rot, f)
                ut[os.path.relpath(p, ROT)] = dict(bnr=bnr, sha1=hashlib.sha1(open(p, 'rb').read()).hexdigest())
    return ut


def _dato(v):
    return (v.get('aar') or 0) * 100 + (v.get('mnd') or 0)


def hus_som_ser(nye, A=None):
    """{id: [pano …]}: husene der et av de nye panoramaene ser en gatefasade (samme krav som husark-kalkylen)."""
    import husark_bilde as HB, vegger as VG
    from shapely.geometry import Polygon
    from shapely.strtree import STRtree
    if not nye:
        return {}
    A = A or datalag.alle()
    omg = VG.Omgivelser(A['bygg'], A['veier'], A['gardsrom'])
    polys = [Polygon(b['p']).buffer(0) for b in A['bygg'] if b.get('p') and len(b['p']) > 2 and not b.get('skjul')]
    tre = STRtree(polys); H = HB.Hinder(A)
    PP = [(k, P, v) for k, (P, v) in nye.items()]
    ut = {}
    for x in HR.registerhus(A):
        c = Polygon(x['p']).centroid
        if min(math.hypot(P[0] - c.x, P[1] - c.y) for _, P, _ in PP) > 80:
            continue                                 # ingen ny kilde i nærheten: huset prøves ikke
        for F in HB.fasader(x, omg, polys, tre):
            K = HB.velg(x, F, PP, polys, tre, hinder=H)
            for k in K:
                ut.setdefault(x['id'], set()).add(k['pano'])
    return {i: sorted(v) for i, v in ut.items()}


def main():
    tørt = '--tørt' in sys.argv; start = 'start' in sys.argv
    sett = _les(VAKT, dict(panoramaer={}, arkiv={}))
    PAN, ARK = panoramaer(), arkivfiler()
    nye = {k: (P, v) for k, (P, v) in PAN.items() if k not in sett['panoramaer'] or _dato(v) > sett['panoramaer'][k]}
    nye_filer = {p: f for p, f in ARK.items() if sett['arkiv'].get(p) != f['sha1']}
    print(f"{len(PAN)} panoramaer ({len(nye)} nye), {len(ARK)} filer i kildearkivet ({len(nye_filer)} nye/endret)")
    if start:
        nye, nye_filer = {}, {}
    hend = []
    nu = time.strftime('%Y-%m-%d %H:%M')
    for id_, pp in hus_som_ser(nye).items():
        hend.append(dict(id=id_, tid=nu, kilde='streetview', hva=[f"{p} ({nye[p][1].get('dato')})" for p in pp], behandlet=None))
    per_hus = {}
    for p, f in nye_filer.items():
        per_hus.setdefault(f['bnr'], []).append(p)
    for id_, pp in per_hus.items():
        hend.append(dict(id=id_, tid=nu, kilde='arkiv', hva=pp, behandlet=None))
    for h in hend:
        print(f"  {h['id']}: {h['kilde']} {', '.join(h['hva'])[:140]}")
    if tørt:
        return
    if hend:
        H = _les(HEND, dict(hendelser=[]))
        H['hendelser'] += hend
        _skriv(HEND, H)
    sett['panoramaer'] = {k: _dato(v) for k, (P, v) in PAN.items()}
    sett['arkiv'] = {p: f['sha1'] for p, f in ARK.items()}
    sett['sist'] = nu
    _skriv(VAKT, sett)
    print(f"{len(hend)} hendelser{' (start: alt som finnes nå er sett)' if start else ''}")


if __name__ == '__main__':
    main()
