#!/usr/bin/env python3
"""kamfit.py: kameraet til et lesebilde fra kjente punkter (PAG-1986, GEOMETRI 9 kodehull 2: ett kamera i kamfit og kontroll).

    python3 verktoy/kamfit.py <punkter.json> [--ut <kam.json>] [--fov F] [--z Z | --z-fri] [--fov-fri]

punkter.json: {"id": "<bnr>", "del": "<del>", "start": {lat, lon, heading, pitch, fov} (Street View-tallene for bildet,
f.eks. fra rapport/*/sv/hent-*.json), "punkter": [{"X", "Y", "Z", "px", "py" (null = bare vannrett), "hva"}]}
X, Y i modellmeter (x øst, y nord), Z i meter over HUSETS FOT I KARTET (src/07 __husFot), px/py i bildet 1280 x 720.

Konvensjonen er kartets gatekamera (src/15_loop.js __gate): heading = kompassretning, pitch 90 = vannrett, fov = loddrett
synsvinkel. Kameraet skrives med høyden over husets fot (z_fot), så verktoy/gatekamera.mjs setter det på samme sted i kartet:
øye = husets fot + z_fot − kartets bakke under kameraet. gatekamera projiserer de samme punktene i modellbildet og skriver
avviket, så foto | modell viser om modellkameraet er kamfit-kameraet.

Utfila (--ut, standard <punkter>-kam.json): {id, del, x, y, z_fot, heading, pitch, fov, lat, lon, rest_px, rms_px, flytt_m,
punkter, start, kilde}. Pitch over 88,5 kan ikke tegnes i kartet (MapLibre): da står «advarsel» i fila.
"""
import argparse, json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from scipy.optimize import least_squares
import datalag as dl


def proj(c, X, Y, Z, fov):
    """Punkt (X, Y, Z) -> piksel (1280 x 720) for kameraet c = (x, y, z, heading, pitch); fov loddrett."""
    x, y, z, h, p = c
    f = 360 / math.tan(math.radians(fov / 2))
    dx, dy, dz = X - x, Y - y, Z - z
    hr = math.radians(h); pr = math.radians(p - 90)
    fx, fy = math.sin(hr), math.cos(hr); rx, ry = math.cos(hr), -math.sin(hr)
    s = dx * rx + dy * ry; fwd = dx * fx + dy * fy
    up = dz * math.cos(pr) - fwd * math.sin(pr); fw = fwd * math.cos(pr) + dz * math.sin(pr)
    return 640 + f * s / fw, 360 - f * up / fw


# Kartet (src/00_oppsett.js tilModell/tilLngLat) regner modellmeter fra MapLibres mercator, som bruker jordradius 6 371 008,8 m;
# datalag.til_modell bruker 6 378 137. Forskjellen er 0,11 % av avstanden fra origo (0,6 m ved Cicignongt. 7). Kameraet går til
# kartet som lat/lon, så det regnes om med kartets radius (PAG-1986, funnet av F2: sb 10,9 -> 8,4 px i modellbildet)
R_KART = 6371008.8


def _y(lat):
    return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def kart_modell(lon, lat):
    """lat/lon -> modellmeter slik kartet regner (tilModell)."""
    k = R_KART * dl._S
    return math.radians(lon - dl.ORIGO[0]) * k, (_y(lat) - _y(dl.ORIGO[1])) * k


def til_lonlat(x, y):
    """modellmeter -> lat/lon slik kartet regner (tilLngLat)."""
    k = R_KART * dl._S
    lon = dl.ORIGO[0] + math.degrees(x / k)
    Y = _y(dl.ORIGO[1]) + y / k
    return lon, math.degrees(2 * math.atan(math.exp(Y)) - math.pi / 2)


def tilpass(P, start, fov, z=None, fov_fri=False):
    """P = [(X, Y, Z, px, py)]. Fri: x, y, heading, pitch, (z), (fov). Gir (kamera, fov, rester)."""
    def kam(q):
        c = [q[0], q[1], z if z is not None else q[4], q[2], q[3]]
        return c, (q[-1] if fov_fri else fov)

    def r(q):
        c, fv = kam(q); ut = []
        for X, Y, Z, px, py in P:
            u, v = proj(c, X, Y, Z, fv)
            ut.append(u - px)
            if py is not None:
                ut.append(v - py)
        return ut
    q0 = [start[0], start[1], start[3], start[4]] + ([] if z is not None else [start[2]]) + ([fov] if fov_fri else [])
    s = least_squares(r, q0)
    c, fv = kam(s.x)
    return c, fv, np.round(r(s.x), 1).tolist()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('punkter'); ap.add_argument('--ut'); ap.add_argument('--fov', type=float)
    ap.add_argument('--z', type=float, help='kamerahøyden over husets fot holdes fast'); ap.add_argument('--z-fri', action='store_true')
    ap.add_argument('--fov-fri', action='store_true')
    a = ap.parse_args()
    J = json.load(open(a.punkter))
    st = J['start']; fov = a.fov or st['fov']
    x0, y0 = kart_modell(st['lon'], st['lat'])
    P = [(p['X'], p['Y'], p['Z'], p['px'], p.get('py')) for p in J['punkter']]
    if len(P) < 3:
        raise SystemExit('kamfit: trenger minst 3 punkter')
    z = None if a.z_fri else (a.z if a.z is not None else 2.5)
    c, fv, rest = tilpass(P, [x0, y0, z if z is not None else 2.5, st['heading'], min(st.get('pitch', 88.5), 88.5)], fov, z, a.fov_fri)
    lon, lat = til_lonlat(c[0], c[1])
    rms = float(np.sqrt(np.mean(np.array(rest) ** 2)))
    ut = dict(id=J.get('id'), **{'del': J.get('del')}, x=round(c[0], 3), y=round(c[1], 3), z_fot=round(c[2], 3),
              heading=round(c[3] % 360, 3), pitch=round(c[4], 3), fov=round(fv, 3), lat=round(lat, 8), lon=round(lon, 8),
              rest_px=rest, rms_px=round(rms, 2), flytt_m=round(math.hypot(c[0] - x0, c[1] - y0), 2),
              punkter=J['punkter'], start=st,
              kilde=f"kamfit {len(P)} punkter, z {'fri' if z is None else f'fast {z}'} over husets fot, fov {'fri' if a.fov_fri else 'fast'}")
    if c[4] > 88.5:
        ut['advarsel'] = f'pitch {c[4]:.2f} over 88,5: kartet kan ikke tegne blikket (MapLibre); bruk et vannrett lesebilde (…h)'
    sti = a.ut or a.punkter.replace('.json', '') + '-kam.json'
    json.dump(ut, open(sti, 'w'), ensure_ascii=False, indent=1)
    print(f"kamfit {J.get('id')} {J.get('del')}: x {ut['x']} y {ut['y']} z_fot {ut['z_fot']} hd {ut['heading']} pitch {ut['pitch']} "
          f"fov {ut['fov']} rms {ut['rms_px']} px, {ut['flytt_m']} m fra Googles posisjon -> {sti}")
    if ut.get('advarsel'):
        print('ADVARSEL', ut['advarsel'])


if __name__ == '__main__':
    main()
