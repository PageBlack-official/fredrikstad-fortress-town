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
sys.path.insert(0, '/Users/vegarbakken/sot-maskin/geometri9-bygg')
from PIL import Image, ImageDraw, ImageFont
ROT = '/Users/vegarbakken/sot-maskin/geometri9-bygg'
R4 = '/Users/vegarbakken/sot-maskin/vinduer-2411'
SV = f'{R4}/rapport/geometri7-sv/sv'; ARK = f'{R4}/rapport/geometri9/ark'; MOD = f'{R4}/rapport/geometri7-sv/modell'
MERKE = os.environ.get('MERKE', ''); KAMDIR = os.environ.get('KAMDIR', f'{R4}/rapport/geometri9/kam'); BAK = float(os.environ.get('BAK', '7'))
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
    # en del uten lesebilde forsvinner ikke uten melding (PAG-1986, GEOMETRI 8: v2b, v8b, v3k)
    mangler = [d for d in deler if not (f'{id_}-{d}' in K and os.path.exists(f'{SV}/{id_}-{d}.jpg'))]
    for d in mangler:
        print(f"MANGLER {id_} {d}: {'ingen hent-*.json-post' if f'{id_}-{d}' not in K else 'ingen jpg'} i {SV}; ikke tegnet", file=sys.stderr)
    deler = [d for d in deler if d not in mangler]
    if not deler:
        raise SystemExit(f'kontroll {id_}: ingen av delene har lesebilde ({" ".join(mangler)})')
    pkt = []
    vf = (lambda f: round(math.degrees(2*math.atan(math.tan(math.radians(f/2))*720/1280)),1)) if os.environ.get('FOVH') else (lambda f: f)   # lenkas fov brukes som loddrett, som husark_kontroll.py (prøvd 23.11 PAG-1792 på 20–34 m: loddrett treffer, vannrett gir for trangt bilde)
    KAM = json.loads(os.environ['KAM']) if os.environ.get('KAM') else {}

    def kamera(d, k):
        "kameraet for delen d: panoramaets tall, overstyrt av KAM[d] (PAG-1980)"
        c = dict(lat=k['lat'], lon=k['lon'], heading=k['heading'], pitch=min(k['pitch'], 88.5), fov=vf(k['fov']), oye=oye.get(d, 2.5), kilde='Googles posisjon')
        o = KAM.get(d)
        kf = f'{KAMDIR}/{id_}-{d}.json'
        if not o and os.path.exists(kf):
            # kamfit-kameraet (PAG-1986, verktoy/kamfit.py): samme kamera som tilpasningen, høyden over husets fot i kartet
            J = json.load(open(kf))
            c.update(lat=J['lat'], lon=J['lon'], heading=J['heading'], pitch=min(J['pitch'], 88.5), fov=J['fov'], hus=id_, z_fot=J['z_fot'],
                     punkter=[[q['X'], q['Y'], q['Z']] for q in J['punkter']], maalt=[[q['px'], q.get('py')] for q in J['punkter']],
                     kilde=f"kamfit {os.path.basename(kf)}: rms {J['rms_px']} px, {J['flytt_m']} m fra Google, z {J['z_fot']} over husets fot")
            return c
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
            ek = {k: c[k] for k in ('hus', 'z_fot') if k in c}
            pkt.append(dict(navn=n + MERKE, lat=c['lat'], lon=c['lon'], heading=c['heading'], pitch=c['pitch'], fov=c['fov'], oye=c['oye'], **ek,
                            **({'punkter': c['punkter']} if 'punkter' in c else {})))
            h = math.radians(c['heading']); la = c['lat'] - BAK * math.cos(h) / 111320; lo = c['lon'] - BAK * math.sin(h) / (111320 * math.cos(math.radians(c['lat'])))
            pkt.append(dict(navn=n + MERKE + '-bak', lat=la, lon=lo, heading=c['heading'], pitch=c['pitch'], fov=c['fov'], oye=c['oye'], **ek))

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
        c = BRUKT[d]; avvik = ''
        if c.get('maalt'):
            # kamfit-punktene: grønt = målt i fotoet, rødt = projisert med kartets kamera i modellbildet (samme kamera = samme sted)
            mj = json.load(open(f'{MOD}/{n}{MERKE}.json'))['kamera']
            pr = mj.get('projeksjon') or []
            df, dm = ImageDraw.Draw(foto), ImageDraw.Draw(mod); rr = []
            for (mx_, my_), q in zip(c['maalt'], pr):
                for D_ in (df, dm):
                    D_.line([(mx_ - 9, (my_ or 360)), (mx_ + 9, (my_ or 360))], fill=(0, 220, 0), width=3)
                    D_.line([(mx_, (my_ or 360) - 9), (mx_, (my_ or 360) + 9)], fill=(0, 220, 0), width=3)
                dm.ellipse([q[0] - 6, q[1] - 6, q[0] + 6, q[1] + 6], outline=(230, 0, 0), width=3)
                rr += [q[0] - mx_] + ([q[1] - my_] if my_ is not None else [])
            if rr:
                avvik = f"  kamfit-punkt i modellbildet: rms {math.sqrt(sum(v * v for v in rr) / len(rr)):.1f} px (grønt målt, rødt modell), øye {mj.get('oye', 0):.2f}"
                print(f'{n}: kamfit-punktene i modellbildet rms {math.sqrt(sum(v * v for v in rr) / len(rr)):.1f} px')
        bak = Image.open(f'{MOD}/{n}{MERKE}-bak.png').convert('RGB').resize((1280, 720))
        A = Image.new('RGB', (2580, 70 + 720 + 50 + 720), (250, 250, 248))
        A.paste(foto, (0, 70)); A.paste(mod, (1300, 70)); A.paste(bak, (1300, 840))
        dr = ImageDraw.Draw(A)
        dr.text((12, 8), f"FOTO  Street View {k.get('dato', '')}  pano {k['pano']}", fill=(20, 20, 20), font=f1)
        dr.text((1312, 8), f"MODELL  {id_}  husark: forslag {g.get('forslag')}  (prøvebygging, ark godkjent i kopi{'; trær i siktlinja tatt ut' if os.environ.get('SKJUL') else ''})" if ('forslag' in g and g.get('ja') and 'foer' not in MERKE) else f"MODELL  {id_}  (kartet slik det tegnes nå)", fill=(20, 20, 20), font=f1)
        dr.text((12, 42), (f"modellkamera: {c['lat']:.7f}, {c['lon']:.7f}  retning {c['heading']}°  pitch {c['pitch']}  synsvinkel {c['fov']}°  " + (f"z {c['z_fot']} over husets fot" if 'z_fot' in c else f"øye {c['oye']} m") + f"  [{c['kilde']}]{avvik}")[:260],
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
