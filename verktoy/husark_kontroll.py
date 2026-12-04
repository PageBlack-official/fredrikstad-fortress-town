#!/usr/bin/env python3
"""Husark, trinn 5: KONTROLL (PAG-1724). Ark foto | modell per fasade, fra samme ståsted og i samme retning, automatisk.

    python3 bygg.py enkel
    python3 verktoy/husark_kontroll.py bnr-193918239 [del ...]     -> rapport/hus/ark/<id>-<del>.png  (+ modellbildet alene i rapport/hus/modell/)

Fotoet er kontrollbildet fra rapport/hus/sv/ (hentet med verktoy/sv_hent.mjs fra kilder/husark/skudd/<id>.json, vannrett: pitch 88,5,
fordi kartets gatekamera ikke kan se over horisonten). Modellen tegnes av verktoy/gatekamera.mjs med samme panorama-posisjon,
retning, pitch og synsvinkel, 1280×720 som skjermbildet. Delene som kontrolleres: hver fasades kontrollbilde (<del>k) og
detaljbildene som er tatt vannrett (d-*, pitch ≤ 88,5).
Street View: bildene og arkene ligger bare lokalt (rapport/hus/sv/ og rapport/hus/ark/ er gitignorert) og legges aldri i det som publiseres."""
import glob, json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAP = os.path.join(ROT, 'rapport', os.environ.get('HUSARK_RAPPORT', 'hus'))     # HUSARK_RAPPORT=hus2: rapport/hus2 (PAG-1737)
SV = os.path.join(RAP, 'sv'); ARK = os.path.join(RAP, 'ark'); MOD = os.path.join(RAP, 'modell')
MERKE = os.environ.get('HUSARK_MERKE', '')                                     # «-foer»: modellen før arket, egne filnavn
PW = os.environ.get('PW_MODUL', '/Users/vegarbakken/sot-maskin/repo/node_modules/playwright/index.js')


def kamera():
    k = {}
    for f in sorted(glob.glob(os.path.join(SV, 'hent-*.json'))):
        k.update(json.load(open(f)))
    return k


def font(n):
    for f in ('/System/Library/Fonts/Supplemental/Arial.ttf', '/System/Library/Fonts/Helvetica.ttc'):
        if os.path.exists(f):
            return ImageFont.truetype(f, n)
    return ImageFont.load_default()


def main(id_, deler=None):
    K = kamera()
    navn = [n for n, k in K.items() if n.startswith(id_ + '-') and k.get('pitch', 99) <= 88.6]
    if deler:
        navn = [n for n in navn if n[len(id_) + 1:] in deler]
    if not navn:
        raise SystemExit('ingen vannrette kontrollbilder hentet for ' + id_)
    pkt = [dict(navn=n, lat=K[n]['lat'], lon=K[n]['lon'], heading=K[n]['heading'], pitch=K[n]['pitch'], fov=K[n]['fov'], oye=2.5) for n in navn]
    os.makedirs(MOD, exist_ok=True); os.makedirs(ARK, exist_ok=True)
    pkt = [dict(p, navn=p['navn'] + MERKE) for p in pkt]
    pf = os.path.join(MOD, f'{id_}-standpunkter{MERKE}.json'); json.dump(pkt, open(pf, 'w'), indent=1)
    env = dict(os.environ, PW_GPU='1', PW_MODUL=PW, BREDDE='1280', HOYDE='720')
    subprocess.run(['node', os.path.join(ROT, 'verktoy', 'gatekamera.mjs'), os.path.join(ROT, 'ut', 'enkel', 'index.html'), pf, MOD], check=True, env=env, cwd=ROT)
    fa = os.path.join(ROT, 'kilder', 'husark', id_ + '.json')
    ark = json.load(open(fa, encoding='utf8')) if os.path.exists(fa) and not MERKE else dict(navn=id_, godkjent=dict(av='(før arket)', dato=''))
    f1, f2 = font(26), font(18)
    for p in pkt:
        n0 = p['navn'][:len(p['navn']) - len(MERKE)] if MERKE else p['navn']
        foto = Image.open(os.path.join(SV, n0 + '.jpg')).convert('RGB').resize((1280, 720))
        mod = Image.open(os.path.join(MOD, p['navn'] + '.png')).convert('RGB').resize((1280, 720))
        A = Image.new('RGB', (2 * 1280 + 20, 720 + 70), (250, 250, 248)); A.paste(foto, (0, 70)); A.paste(mod, (1300, 70))
        d = ImageDraw.Draw(A)
        k = K[n0]
        d.text((12, 8), f"FOTO  Street View {k.get('dato', '')}  pano {k['pano']}", fill=(20, 20, 20), font=f1)
        d.text((1312, 8), f"MODELL  {ark['navn']} ({id_}), husark godkjent {ark['godkjent'].get('av')} {ark['godkjent'].get('dato')}", fill=(20, 20, 20), font=f1)
        d.text((12, 42), f"samme ståsted: {k['lat']:.7f}, {k['lon']:.7f}  retning {k['heading']}°  pitch {k['pitch']}  synsvinkel {k['fov']}° (loddrett)  øye 2,5 m",
               fill=(90, 90, 90), font=f2)
        ut = os.path.join(ARK, p['navn'] + '.png'); A.save(ut); print('ark', ut)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:] or None)
