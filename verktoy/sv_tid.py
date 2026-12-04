"""Tidsmaskinen (PAG-1737, 22.11): for hvert panorama i kilder/gate/sv_lager*.json, hent alle år på samme sted + nabopanoramaene
(Google photometa, bare posisjon og dato, ingen bilder).
    python3 verktoy/sv_tid.py <rå.json>       ledd 1 (lageret)
    python3 verktoy/sv_tid.py <rå.json> 2     ledd 2 (nabopanoramaene uten dato)
Råfila ble gjort om til kilder/gate/sv_tid.json {pano: {lat, lon, aar, mnd}} (bare daterte)."""
import json, sys, time, urllib.request, os, glob
ROT = os.path.expanduser('~/sot-maskin/hus-2011'); UT = sys.argv[1]
PB = ("!1m4!1smaps_sv.tactile!11m2!2m1!1b1!2m2!1sno!2sno!3m3!1m2!1e2!2s{P}!4m57!1e1!1e2!1e3!1e4!1e5!1e6!1e8!1e12!2m1!1e1!4m1!1i48!5m1!1e1!5m1!1e2!6m1!1e1!6m1!1e2!9m36!1m3!1e2!2b1!3e2!1m3!1e2!2b0!3e3!1m3!1e3!2b1!3e2!1m3!1e3!2b0!3e3!1m3!1e8!2b0!3e3!1m3!1e1!2b0!3e3!1m3!1e4!2b0!3e3!1m3!1e10!2b1!3e2!1m3!1e10!2b0!3e3")
L = json.load(open(UT)) if os.path.exists(UT) else {'hentet': {}, 'pano': {}}
def hent(P):
    u = "https://www.google.com/maps/photometa/v1?authuser=0&hl=no&gl=no&pb=" + PB.format(P=P)
    r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read().decode()
    d = json.loads(r[4:]); s = d[1][0][5][0]
    own = d[1][0][6][7] if d[1][0][6] and len(d[1][0][6]) > 7 else None
    lst = s[3][0] if s[3] else []; dat = {e[0]: e[1] for e in (s[8] or [])}
    ut = []
    for i, e in enumerate(lst):
        try:
            pid = e[0][1]; lat, lon = e[2][0][2], e[2][0][3]
        except Exception:
            continue
        ym = dat.get(i); ut.append([pid, lat, lon, ym[0] if ym else None, ym[1] if ym else None, i == 0])
    return own, ut
def main():
    kilde = {}
    for f in sorted(glob.glob(os.path.join(ROT, 'kilder/gate/sv_lager*.json'))):
        kilde.update(json.load(open(f))['panoramaer'])
    ko = [k for k in kilde if k not in L['hentet']]
    if len(sys.argv) > 2:   # nivå 2: nabopanoramaer uten dato
        ko = [k for k, v in L['pano'].items() if v[2] is None and k not in L['hentet']]
    print(len(ko), 'å hente', flush=True); n = 0
    for P in ko:
        try:
            own, ut = hent(P)
        except Exception as e:
            print('feil', P, e, flush=True); L['hentet'][P] = 'feil'; time.sleep(2); continue
        L['hentet'][P] = own
        for pid, lat, lon, y, m, er_selv in ut:
            if er_selv and own: y, m = own
            old = L['pano'].get(pid)
            if old is None or (old[2] is None and y):
                L['pano'][pid] = [lat, lon, y, m]
        n += 1
        if n % 50 == 0:
            json.dump(L, open(UT, 'w')); print(n, len(L['pano']), flush=True)
        time.sleep(0.25)
    json.dump(L, open(UT, 'w')); print('ferdig', n, len(L['pano']))
main()
