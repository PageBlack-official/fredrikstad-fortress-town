#!/usr/bin/env python3
"""114 Mormors, steg 5: tell opp Geminis dommer. Runde 1 (dom-svar) og runde 2 med B og C byttet (dom-svar2).
   25-dom.py filter   -> flytter runde 2-bilder der runde 1 ikke sa «ark» til dom2/ikke/ (de endrer ikke kartet uansett)
   25-dom.py          -> dom/resultat.json + oppsummering
   25-dom.py ark      -> ogsaa ~/Claude/114-inn.jpg (de klareste som slipper inn) og ~/Claude/114-ute.jpg (de som taper)"""
import json, os, shutil, sys
H = os.path.expanduser('~/sot-maskin/gemini-test'); os.chdir(H)
n1 = json.load(open('dom/nokkel.json')); n2 = json.load(open('dom2/nokkel.json'))


def dom(mappe, nok, id_):
    f = os.path.join(mappe, id_ + '.json')
    if not os.path.exists(f):
        return None
    d = json.load(open(f))
    s = d.get('skjema') if isinstance(d.get('skjema'), dict) else None
    if d.get('status') != 'lest' or not s:
        return None
    v = str(s.get('vinner') or '').strip().upper()
    hvem = nok[id_].get(v) if v in ('B', 'C') else 'likt'
    return dict(hvem=hvem, sikker=s.get('sikker') or 0, synlig=bool(s.get('huset_synlig')), feil_ark=s.get('feil_' + ('B' if nok[id_]['B'] == 'ark' else 'C')) or [],
                feil_naa=s.get('feil_' + ('B' if nok[id_]['B'] == 'naa' else 'C')) or [])


if 'filter' in sys.argv:
    os.makedirs('dom2/ikke', exist_ok=True); ant = 0
    for id_ in n1:
        d = dom('dom-svar', n1, id_)
        if not (d and d['hvem'] == 'ark' and d['synlig']) and os.path.exists('dom2/%s.jpg' % id_):
            shutil.move('dom2/%s.jpg' % id_, 'dom2/ikke/%s.jpg' % id_); ant += 1
    print('runde 2: flyttet ut', ant, 'staar igjen', len([f for f in os.listdir('dom2') if f.endswith('.jpg')]))
    sys.exit(0)

res = {}
for id_ in n1:
    a, b = dom('dom-svar', n1, id_), dom('dom-svar2', n2, id_)
    if a is None:
        k = 'ikke domt'
    elif a['hvem'] != 'ark' or not a['synlig']:
        k = 'taper' if a['hvem'] == 'naa' else ('likt' if a['synlig'] else 'ikke synlig')
    elif b is None:
        k = 'runde 2 mangler'
    elif b['hvem'] == 'ark' and b['synlig'] and min(a['sikker'], b['sikker']) >= 4:
        k = 'inn'
    elif b['hvem'] == 'ark':
        k = 'usikker'
    else:
        k = 'uenig'
    res[id_] = dict(dom=k, r1=a, r2=b, bilde=n1[id_]['bilde'], fasade=n1[id_]['fasade'], elementer=n1[id_]['elementer'], endret=n1[id_].get('endret_andel'))
json.dump(res, open('dom/resultat.json', 'w'), ensure_ascii=False, indent=0)
import collections
print(collections.Counter(r['dom'] for r in res.values()).most_common())
if 'ark' in sys.argv:
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 24)
    pw, topp = 600, 36
    def lag(ider, sti, tittel):
        if not ider:
            return
        rader = []
        for id_ in ider:
            v = n1[id_]; kl = v.get('klipp', 1.0)
            ims = [Image.open('sv-alle/%s.jpg' % v['bilde']).convert('RGB'), Image.open('dom/lest-naa/%s.png' % id_).convert('RGB'), Image.open('dom/lest-ark/%s.png' % id_).convert('RGB')]
            ut = []
            for im in ims:
                w, h = im.size; cw, ch = int(w * kl), int(h * kl); x0, y0 = (w - cw) // 2, (h - ch) // 2
                ut.append(im.crop((x0, y0, x0 + cw, y0 + ch)).resize((pw, int(pw * h / w)), Image.LANCZOS))
            rader.append((id_, ut))
        ph = rader[0][1][0].size[1]
        ark = Image.new('RGB', (pw * 3 + 20, (ph + topp + 6) * len(rader) + 44), (250, 250, 248)); t = ImageDraw.Draw(ark)
        t.text((8, 8), tittel, fill=(20, 20, 20), font=f)
        for r, (id_, ut) in enumerate(rader):
            y = 44 + r * (ph + topp + 6)
            for c, (tekst, im) in enumerate(zip(('FOTO  ' + id_, 'KARTET I DAG', 'MED DET LESTE'), ut)):
                t.text((c * (pw + 10) + 6, y + 6), tekst, fill=(20, 20, 20), font=f); ark.paste(im, (c * (pw + 10), y + topp))
        ark.save(sti, quality=85); print('ARK', sti, ark.size, len(rader))
    inn = sorted((i for i, r in res.items() if r['dom'] == 'inn'), key=lambda i: -(res[i]['endret'] or 0))
    ute = sorted((i for i, r in res.items() if r['dom'] == 'taper'), key=lambda i: -((res[i]['r1'] or {}).get('sikker') or 0) * 10 - (res[i]['endret'] or 0))
    lag(inn[:10], os.path.expanduser('~/Claude/114-inn.jpg'), 'SLIPPER INN: de ti der det leste endrer mest (%d hus slipper inn)' % len(inn))
    lag(ute[:10], os.path.expanduser('~/Claude/114-ute.jpg'), 'SLIPPER IKKE INN: de ti klareste tapene (%d hus taper)' % len(ute))
