"""Regel (Vegar 22.11, PAG-1776, Søndre ravelin: «"broer" som er veldig snodig plassert»): et veibånd merket som bro
(landskap.veier «b», fra OSM bridge=yes) skal tegnes som en bro. src/08 tar et bro-bånd ut når det ligger på en bro i
data/broer.json (midtpunktet innenfor 6 m fra broas linje, samme test som paaBro), og da tegner src/11 broa med dekke,
rekkverk og pilarer. Står det ingen bro der, tegnes båndet som en flat, grå planke 1,1 m over vannet uten rekkverk. Slik
så de to ekte bruene til Søndre ravelin ut. Et bro-bånd som ligger på en brygge (landgang, data/brygger.json, innenfor
1,5 m), er brygga og godtas. Regelen er rød for hvert bro-bånd som verken har en bro eller en brygge."""
from _felles import *
import math
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union

L = data('landskap'); B = data('broer') or []
bry = [Polygon(b['p']).buffer(0) for b in data('brygger') if not b.get('skjul') and len(b.get('p', [])) >= 3]
BU = unary_union(bry).buffer(1.5) if bry else None


def paa_bro(P):
    m = P[len(P) // 2]; q = [(P[0][0] + P[-1][0]) / 2, (P[0][1] + P[-1][1]) / 2] if len(P) > 1 else m
    for br in B:
        for k in range(1, len(br['p'])):
            a, b = br['p'][k], br['p'][k - 1]; dx, dy = a[0] - b[0], a[1] - b[1]; L2 = dx * dx + dy * dy or 1
            for p in (m, q):
                t = max(0, min(1, ((p[0] - b[0]) * dx + (p[1] - b[1]) * dy) / L2))
                if math.hypot(p[0] - b[0] - t * dx, p[1] - b[1] - t * dy) < 6:
                    return br.get('navn') or 'bro uten navn'
    return None


bro_baand = [v for v in L['veier'] if v.get('b')]
feil, ok_bro, ok_bry = [], 0, 0
for v in bro_baand:
    if paa_bro(v['p']):
        ok_bro += 1; continue
    lin = LineString([q[:2] for q in v['p']])
    if BU is not None and lin.length > 0 and lin.intersection(BU).length / lin.length >= 0.5:
        ok_bry += 1; continue
    x0, y0 = v['p'][0][:2]; x1, y1 = v['p'][-1][:2]
    feil.append(f"- bro-bånd ({v['k']}, {lin.length:.0f} m) fra ({x0:.0f}, {y0:.0f}) til ({x1:.0f}, {y1:.0f}) har ingen bro i data/broer.json "
                f"og ligger ikke på en brygge: tegnes som flat planke. Legg broa inn i data/broer.json etter ortofotoet, eller ta bro-merket bort")
linjer = [f"{len(bro_baand)} bro-bånd i landskap.veier: {ok_bro} tegnet som bro (data/broer.json, {len(B)} bruer), {ok_bry} på en brygge, "
          f"{len(feil)} uten (krav: 0)"]
rapport('54_bruer', not feil, linjer + feil)
