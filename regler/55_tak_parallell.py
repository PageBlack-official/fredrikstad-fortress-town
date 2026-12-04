"""Regel (Vegar 26.11 00:49: «Hustak er delvis skråstilte … ikke symmetriske med lister og vinduer»): mønet og takfoten følger
husets hovedfasade. For hvert hus med skrått tak leses takflatenes fallretning (planene i tak2) og sammenlignes med
tak_enkel.hovedretning (lengste vegg, finjustert med veggene innenfor 4°). Rødt over 1°. Sammensatte tak som verktoy/takakse.py
ikke kan legge om (vinkel, knekk, flere kropper over hverandre), står i lista med grunn."""
from _felles import *
import sys, math
sys.path.insert(0, os.path.join(ROT, 'verktoy'))
import numpy as np
import tak_enkel as TE, takakse as TA
from shapely.geometry import Polygon

feil, ok, flate = [], 0, 0
for x in data('bygg'):
    if x.get('skjul') or not x.get('tak2') or not x.get('p') or len(x['p']) < 3:
        continue
    P = Polygon(x['p']).buffer(0)
    if P.geom_type != 'Polygon' or P.area < 4:
        continue
    g = []
    for f in x['tak2']:
        q = np.array(f, float)
        if len(q) < 3: continue
        s, *_ = np.linalg.lstsq(np.c_[q[:, 0], q[:, 1], np.ones(len(q))], q[:, 2], rcond=None)
        if math.hypot(s[0], s[1]) > 1e-3:
            g.append((math.atan2(s[1], s[0]) % (math.pi / 2), math.hypot(s[0], s[1]) * Polygon(q[:, :2]).area))
    if not g:
        flate += 1; continue
    th_tak = (np.angle(sum(w * np.exp(4j * a) for a, w in g)) / 4) % (math.pi / 2)
    d = abs((TE.hovedretning(P) - th_tak + math.pi / 4) % (math.pi / 2) - math.pi / 4)
    if math.degrees(d) > 1.0:
        feil.append(f"- {x['id']} {x.get('navn') or ''} ({x.get('takform') or 'tegnet'}): taket står {math.degrees(d):.1f}° fra hovedfasaden")
    else:
        ok += 1
linjer = [f"{ok + len(feil)} hus med skrått tak: {ok} følger hovedfasaden innenfor 1°, {len(feil)} gjør det ikke (krav: 0); {flate} flate"]
rapport('55_tak_parallell', not feil, linjer + sorted(feil))
