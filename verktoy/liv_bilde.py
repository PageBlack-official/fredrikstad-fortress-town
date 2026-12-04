"""F3 for SOT LIV 1: er det frosne bildet + livlaget likt dagens fulle bilde utenom livets egne piksler?

Leser skjermbildene fra verktoy/liv_maal.mjs (<profil>-<sted>-frys-t5.png, -full-t5.png, -full-t6.png) og regner:
  liv       = piksler der to fulle bilder med ulik vanntid (t=5, t=6) er ulike (> 2/255), utvidet 2 px: livets egne piksler
  avvik     = piksler der frys-t5 og full-t5 er ulike med mer enn TERSKEL/255 i en kanal
  utenfor   = avvik utenfor liv, i prosent av alle piksler (krav F3: <= 0,05 %)
Skriver også et diff-bilde (<profil>-<sted>-diff.png): avvik utenfor liv i rødt, inne i liv i blått.
Bruk: python3 verktoy/liv_bilde.py <mappe> [TERSKEL=8]
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

mappe = sys.argv[1]
TERSKEL = int(sys.argv[2]) if len(sys.argv) > 2 else 8
ut = {}
for f in sorted(os.listdir(mappe)):
    if not f.endswith('-frys-t5.png'):
        continue
    stem = f[:-len('-frys-t5.png')]
    les = lambda n: np.asarray(Image.open(os.path.join(mappe, f'{stem}-{n}.png')).convert('RGB')).astype(np.int16)
    a, b, c = les('frys-t5'), les('full-t5'), les('full-t6')
    liv = (np.abs(b - c).max(axis=2) > 2)
    liv = np.asarray(Image.fromarray((liv * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
    d = np.abs(a - b).max(axis=2)
    avvik = d > TERSKEL
    n = d.size
    r = {
        'piksler': int(n),
        'liv_andel_pst': round(100 * liv.sum() / n, 3),
        'avvik_utenfor_liv_pst': round(100 * (avvik & ~liv).sum() / n, 4),
        'avvik_i_liv_pst': round(100 * (avvik & liv).sum() / n, 4),
        'avvik_alle_gt0_pst': round(100 * (d > 0).sum() / n, 4),
        'maks_diff_utenfor_liv': int(d[~liv].max()) if (~liv).any() else 0,
        # blankt lerret = en skyggelegger kompilerte ikke (last-testen ser det ikke når effekten er av der); da er «0 avvik» falskt
        'blank': bool(min(a.std(), b.std(), c.std()) < 5),
    }
    vis = np.zeros(a.shape, np.uint8) + 255
    vis[avvik & ~liv] = (220, 30, 30)
    vis[avvik & liv] = (40, 80, 230)
    Image.fromarray(vis).save(os.path.join(mappe, f'{stem}-diff.png'))
    ut[stem] = r
    print(stem, json.dumps(r))
json.dump({'terskel': TERSKEL, 'bilder': ut}, open(os.path.join(mappe, 'liv_bilde.json'), 'w'), indent=1)
