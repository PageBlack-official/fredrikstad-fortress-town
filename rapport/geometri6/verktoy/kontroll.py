#!/usr/bin/env python3
"""kontroll2.py <id> <del ...>  (PAG-1792, verktøymappe, ikke repokode)
Ark foto | modell som verktoy/husark_kontroll.py (samme ståsted, retning, pitch, synsvinkel, øye 2,5),
pluss nederst modellen med kameraet BAK m bak langs blikket, fordi kartets nærplan (ca. 2–6 m) klipper veggen
når panoramaet står nær (GAMLEBYEN, PAG-1749/1788). Miljø: BAK (standard 7), MERKE (filsuffiks), UTE (oye-overstyring).
Skriver rapport/hus/ark/<id>-<del><MERKE>.png og .jpg (maks 1600 px bred).
PAG-1980 kodehull 2: KAM='{"<del>": {...}}' gir modellkameraet en tilpasset posisjon i stedet for Googles:
  x, y (modellmeter, f.eks. fra kamfit.py) eller lat, lon; hd (retning), pitch, fov, oye (m over kartets bakke), kilde (tekst);
  "dtm": true setter øyet til DTM under kameraet + 2,5 m (Street View-kameraet på biltaket) minus kartets bakke der
  (to gjengivelser: den første gir kartets bakke). Feltene som ikke står, tas fra panoramaet. Arket skriver kameraet som ble brukt."""
import glob, json, math, os, subprocess, sys
sys.path.insert(0, '/Users/vegarbakken/sot-maskin/geometri6-bygg')
from PIL import Image, ImageDraw, ImageFont
ROT = '/Users/vegarbakken/sot-maskin/geometri6-bygg'
R4 = '/Users/vegarbakken/sot-maskin/vinduer-2411'
SV = f'{R4}/rapport/geometri6-sv/sv'; ARK = f'{R4}/rapport/geometri6/ark'; MOD = f'{R4}/rapport/geometri6-sv/modell'
MERKE = os.environ.get('MERKE', ''); BAK = float(os.environ.get('BAK', '7'))
PW = '/Users/vegarbakken/sot-maskin/repo/node_modules/playwright/index.js'


def font(n):
    for f in ('/System/Library/Fonts/Supplemental/Arial.ttf', '/System/Library/Fonts/Helvetica.ttc'):
        if os.path.exists(f):
            return ImageFont.truetype(f, n)
    return ImageFont.load_default()


def main(id_, deler):
    K = {}
    for f in sorted(glob.glob(f'{SV}/hent-*.json')):
        K.update(json.load(open(f)))
    oye = json.loads(os.environ['OYE']) if os.environ.get('OYE') else {}
    deler = [d for d in deler if f'{id_}-{d}' in K and os.path.exists(f'{SV}/{id_}-{d}.jpg')]
    pkt = []
    vf = (lambda f: round(math.degrees(2*math.atan(math.tan(math.radians(f/2))*720/1280)),1)) if os.environ.get('FOVH') else (lambda f: f)   # lenkas fov brukes som loddrett, som husark_kontroll.py (prøvd 23.11 PAG-1792 på 20–34 m: loddrett treffer, vannrett gir for trangt bilde)
    KAM = json.loads(os.environ['KAM']) if os.environ.get('KAM') else {}

    def kamera(d, k):
        "kameraet for delen d: panoramaets tall, overstyrt av KAM[d] (PAG-1980)"
        c = dict(lat=k['lat'], lon=k['lon'], heading=k['heading'], pitch=min(k['pitch'], 88.5), fov=vf(k['fov']), oye=oye.get(d, 2.5), kilde='Googles posisjon')
        o = KAM.get(d)
        if not o:
            return c
        import datalag as dl
        if 'x' in o:
            mx = o['x']/dl._S+dl._MX0; my = o['y']/dl._S+dl._MY0
            c['lon'] = math.degrees(mx/dl._R); c['lat'] = math.degrees(2*math.atan(math.exp(my/dl._R))-math.pi/2)
        elif 'lat' in o:
            c['lat'], c['lon'] = o['lat'], o['lon']
        for a, b in (('hd', 'heading'), ('heading', 'heading'), ('pitch', 'pitch'), ('fov', 'fov'), ('oye', 'oye')):
            if a in o:
                c[b] = min(o[a], 88.5) if b == 'pitch' else o[a]
        c['kilde'] = o.get('kilde', 'tilpasset (KAM)')
        return c

    def lag(pk):
        for d in deler:
            n = f'{id_}-{d}'; c = pk[d]
            pkt.append(dict(navn=n + MERKE, lat=c['lat'], lon=c['lon'], heading=c['heading'], pitch=c['pitch'], fov=c['fov'], oye=c['oye']))
            h = math.radians(c['heading']); la = c['lat'] - BAK * math.cos(h) / 111320; lo = c['lon'] - BAK * math.sin(h) / (111320 * math.cos(math.radians(c['lat'])))
            pkt.append(dict(navn=n + MERKE + '-bak', lat=la, lon=lo, heading=c['heading'], pitch=c['pitch'], fov=c['fov'], oye=c['oye']))

    def kjor():
        os.makedirs(MOD, exist_ok=True); os.makedirs(ARK, exist_ok=True)
        pf = f'{MOD}/{id_}-st{MERKE}.json'; json.dump(pkt, open(pf, 'w'), indent=1)
        env = dict(os.environ, PW_GPU='1', PW_MODUL=PW, BREDDE='1280', HOYDE='720')
        subprocess.run(['node', '/Users/vegarbakken/sot-maskin/proviant-verktoy/gatekamera2.mjs' if os.environ.get('SKJUL') else f'{ROT}/verktoy/gatekamera.mjs', f'{ROT}/ut/enkel/index.html', pf, MOD], check=True, env=env, cwd=ROT,
                       stdout=subprocess.DEVNULL)

    BRUKT = {d: kamera(d, K[f'{id_}-{d}']) for d in deler}
    lag(BRUKT); kjor()
    dtm_d = [d for d in deler if KAM.get(d, {}).get('dtm')]
    if dtm_d:   # øyet etter DTM: les kartets bakke fra første gjengivelse og gjengi på nytt
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from dtmlag import dtm as _dtm
        import datalag as dl
        for d in dtm_d:
            n = f'{id_}-{d}'; c = BRUKT[d]
            bakke = float(json.load(open(f'{MOD}/{n}{MERKE}.json'))['kamera']['bakke'])
            g = float(_dtm(dl.til_modell(c['lon'], c['lat']))[0])
            c['oye'] = round(g + 2.5 - bakke, 2); c['kilde'] += f'; øye DTM {g:.2f} + 2,5 − kartets bakke {bakke:.2f}'
        pkt.clear(); lag(BRUKT); kjor()
    ark = json.load(open(f'{ROT}/kilder/husark/{id_}.json'))
    g = ark.get('godkjent', {})
    f1, f2 = font(26), font(19)
    for d in deler:
        n = f'{id_}-{d}'; k = K[n]
        foto = Image.open(f'{SV}/{n}.jpg').convert('RGB').resize((1280, 720))
        mod = Image.open(f'{MOD}/{n}{MERKE}.png').convert('RGB').resize((1280, 720))
        bak = Image.open(f'{MOD}/{n}{MERKE}-bak.png').convert('RGB').resize((1280, 720))
        A = Image.new('RGB', (2580, 70 + 720 + 50 + 720), (250, 250, 248))
        A.paste(foto, (0, 70)); A.paste(mod, (1300, 70)); A.paste(bak, (1300, 840))
        dr = ImageDraw.Draw(A)
        dr.text((12, 8), f"FOTO  Street View {k.get('dato', '')}  pano {k['pano']}", fill=(20, 20, 20), font=f1)
        dr.text((1312, 8), f"MODELL  {id_}  husark: forslag {g.get('forslag')}  (prøvebygging, ark godkjent i kopi{'; trær i siktlinja tatt ut' if os.environ.get('SKJUL') else ''})" if ('forslag' in g and g.get('ja') and 'foer' not in MERKE) else f"MODELL  {id_}  (kartet slik det tegnes nå)", fill=(20, 20, 20), font=f1)
        c = BRUKT[d]
        dr.text((12, 42), f"modellkamera: {c['lat']:.7f}, {c['lon']:.7f}  retning {c['heading']}°  pitch {c['pitch']}  synsvinkel {c['fov']}°  øye {c['oye']} m  [{c['kilde']}]"[:210],
                fill=(90, 90, 90), font=f2)
        dr.text((1312, 802), f"MODELL, kameraet {BAK:g} m bak langs blikket (nærplanet klipper nærmere enn ca. 2–6 m; kontrollbygg: papirtoningen tatt ut)", fill=(20, 20, 20), font=f2)
        y = 860
        tekst = [f"{ark.get('navn', id_)}"[:60], f"del {d}  ({id_})", os.environ.get('NOTE',''), '', 'Les: omriss/lengde, takfot, møne, takform,', 'vindusrekker og antall, dører, farge vegg/tak/listverk,', 'sokkel, bånd.']
        for t in tekst:
            dr.text((20, y), t, fill=(40, 40, 40), font=f1); y += 40
        NR = os.environ.get('NR'); p = f'{ARK}/{id_}-{NR}-{d}{MERKE}.jpg' if NR else f'{ARK}/{n}{MERKE}.jpg'
        A.resize((1600, round(A.height * 1600 / A.width))).save(p, quality=86)
        print('ark', p)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
