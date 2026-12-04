# dtmlag.py (PAG-1980): DTM 1 m (Kartverket NHM, rapport/hoyder/kilder/dtm1_25832.tif) i modellhøyde (−7,0 moh) for modellpunkter
import importlib.util, json, sys
import numpy as np
R = '/Users/vegarbakken/sot-maskin/vinduer-2411'
_H = R + '/rapport/hoyder'
_sp = importlib.util.spec_from_file_location('hent', _H + '/hent.py'); _hent = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_hent)
_SH = np.array(json.load(open(_H + '/tall.json'))['forskyvning'])
_dtm, _gt = _hent.les(_H + '/kilder/dtm1_25832.tif')


def dtm(xy):
    xy = np.atleast_2d(np.asarray(xy, float)); U = _hent.til_utm(xy) + _SH; g = _gt
    fc = (U[:, 0] - g[0]) / g[2] - 0.5; fr = (g[1] - U[:, 1]) / g[3] - 0.5
    c = np.floor(fc).astype(int); r = np.floor(fr).astype(int); tx = fc - c; ty = fr - r; A = _dtm
    return (A[r, c] * (1 - tx) + A[r, c + 1] * tx) * (1 - ty) + (A[r + 1, c] * (1 - tx) + A[r + 1, c + 1] * tx) * ty - 7.0
