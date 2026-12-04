"""Regel (22.11, PAG-1775, Vegar: «Alle de hvite områdene må også fylles på med grus eller gress»): ingen bar bakke.
Bar bakke = land i terrengrammen (ikke vann) uten noe dekke oppå (terrenggress, grønt, gårdsromgress, flater, veier, brostein,
parkering, hus, brygger, terrasser), slik verktoy/dekke.py maske() regner det; striper under ca. 2 m (fuger) telles ikke.
Hus Matrikkelen har, men modellen ikke tegner (taket i DOM − DTM rundt bygningspunktet), er ikke bakke og føres for seg.
Krav:
- i hvert område som er fylt (verktoy/dekke.py OMRAADER, nå: isegran): høyst TERSKEL m² bar bakke i alt, og ingen enkeltflate over STOR m²
- i hele terrengrammen: den bare bakken vokser ikke (høyst grunnlinja i kilder/dekke-grunnlinje.json + 1 %). Grunnlinja senkes når
  et nytt område fylles (python3 regler/53_ingen_bar_bakke.py --ny-grunnlinje); den heves aldri av regelen selv.
Resten av kartet (utenfor de fylte områdene) står som gjeld i rapporten, størst først, så neste område kan velges derfra."""
import os, sys, json
from _felles import *
sys.path.insert(0, os.path.join(ROT, 'verktoy')); sys.path.insert(0, ROT)
import numpy as np, cv2, datalag, dekke

TERSKEL, STOR = 50.0, 20.0
GL = os.path.join(ROT, 'kilder', 'dekke-grunnlinje.json')
d = datalag.alle()
feil, linjer = [], []
res, B, lab, px, R = dekke.bar(d)
HUS, husliste = dekke.hus_uten_modell(d, R, px, B.shape)
husm = cv2.dilate(HUS, np.ones((3, 3), np.uint8))
mpp = dekke.MPP
def areal(i): return float(((lab == i) & (husm == 0)).sum()) * mpp * mpp
alle = [(areal(i), xy, i) for _, xy, i in res]
alle = [a for a in alle if a[0] >= 4]
tot = sum(a for a, _, _ in alle)
for navn, omr in dekke.OMRAADER.items():
    M = np.zeros_like(B); cv2.fillPoly(M, [np.round(np.array([px(*q) for q in omr])).astype(np.int32)], 1)
    inne = [(float(((lab == i) & (M > 0) & (husm == 0)).sum()) * mpp * mpp, xy) for _, xy, i in alle]
    inne = [(a, xy) for a, xy in inne if a >= 4]; s = sum(a for a, _ in inne); st = max([a for a, _ in inne] or [0])
    linjer.append(f"- {navn}: {s:.0f} m² bar bakke i {len(inne)} flater, største {st:.0f} m² (krav høyst {TERSKEL:.0f} m² i alt og {STOR:.0f} m² per flate)")
    if s > TERSKEL or st > STOR:
        feil.append(f"- {navn}: {s:.0f} m² bar bakke, største {st:.0f} m² ved " + ', '.join(f'{xy}' for a, xy in sorted(inne, key=lambda t: -t[0])[:5]))
gl = json.load(open(GL)) if os.path.exists(GL) else None
if '--ny-grunnlinje' in sys.argv or gl is None:
    gl = {'m2': round(tot), 'dato': __import__('time').strftime('%Y-%m-%d'), 'grunn': 'satt av regel 53 (--ny-grunnlinje)'}
    json.dump(gl, open(GL, 'w'), ensure_ascii=False, indent=1)
linjer.insert(0, f"bar bakke i hele terrengrammen: {tot:.0f} m² i {len(alle)} flater (grunnlinje {gl['m2']} m², {gl['dato']})")
if tot > gl['m2'] * 1.01: feil.append(f"- hele kartet: {tot:.0f} m² bar bakke, mer enn grunnlinja {gl['m2']} m² + 1 %")
linjer.append(f"- hus i Matrikkelen som modellen ikke tegner (ikke bakke, ikke fylt): " + ('; '.join(f'{b} ved ({x}, {y}) {a} m²' for b, x, y, a in husliste) or 'ingen'))
linjer.append('')
linjer.append('Gjeld utenfor de fylte områdene (størst først, modellmeter):')
for a, xy, _ in sorted(alle, key=lambda t: -t[0])[:20]: linjer.append(f"- {a:.0f} m² ved ({xy[0]:.0f}, {xy[1]:.0f})")
rapport('53_ingen_bar_bakke', not feil, (feil + [''] if feil else []) + linjer)
