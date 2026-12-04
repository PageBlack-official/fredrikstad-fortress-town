#!/usr/bin/env python3
# For | etter for hus lest av Gemini. Jobber i egen worktree (~/sot-maskin/gemini-ligner), aldri i rask-samlet, og publiserer ingenting.
# Bruk: ~/sot-maskin/py/bin/python foer-etter.py   -> ark/<id>-v<vegg>.png  (foto | for | etter)
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); SM = os.path.dirname(H)
S = os.path.join(SM, 'rask-samlet'); W = os.path.join(SM, 'gemini-ligner')
PY = os.path.join(SM, 'py', 'bin', 'python'); PW = os.path.join(SM, 'repo', 'node_modules', 'playwright', 'index.js')
def kjor(cmd, cwd, env=None):
    print('>', ' '.join(cmd)[:120], flush=True)
    r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)
    if r.returncode:
        print('FEIL', r.returncode, (r.stdout + r.stderr)[-900:], flush=True); sys.exit(1)
    return r.stdout
if not os.path.isdir(W):
    kjor(['git', 'worktree', 'add', W, '-b', 'gemini-ligner'], S)
K = json.load(open(os.path.join(H, 'sv', 'hent-0.json')))
pkt = [dict(navn=n, lat=k['lat'], lon=k['lon'], heading=k['heading'], pitch=min(k.get('pitch', 88.5), 88.5), fov=min(k.get('fov', 90), 110), oye=2.5) for n, k in K.items()]
env = dict(os.environ, PW_GPU='1', PW_MODUL=PW, BREDDE='1280', HOYDE='720', PATH='/usr/local/bin:' + os.environ.get('PATH', ''))
def bilder(merke):
    ut = os.path.join(H, 'modell-' + merke); os.makedirs(ut, exist_ok=True)
    pf = os.path.join(ut, 'standpunkter.json'); json.dump(pkt, open(pf, 'w'), indent=1)
    kjor([PY, 'bygg.py', 'enkel'], W)
    kjor(['node', os.path.join(W, 'verktoy', 'gatekamera.mjs'), os.path.join(W, 'ut', 'enkel', 'index.html'), pf, ut], W, env)
    return ut
trinn = sys.argv[1] if len(sys.argv) > 1 else 'alt'
if trinn in ('alt', 'foer'):
    bilder('foer'); print('FOER FERDIG', flush=True)
if trinn in ('alt', 'etter'):
    mf = os.path.join(W, 'kilder', 'bygg-merknader.json'); m = json.load(open(mf)); ny = json.load(open(os.path.join(H, 'merknader-gemini.json')))
    ids = {h['id'] for h in ny}; m['hus'] = [h for h in m['hus'] if h['id'] not in ids] + ny
    json.dump(m, open(mf, 'w'), ensure_ascii=False, indent=1)
    print(kjor([PY, 'verktoy/bygg_merknader.py'], W)[-300:], flush=True)
    bilder('etter'); print('ETTER FERDIG', flush=True)
if trinn in ('alt', 'ark'):
    os.makedirs(os.path.join(H, 'ark'), exist_ok=True)
    f = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 30)
    for p in pkt:
        n = p['navn']; deler = [os.path.join(H, 'sv', n + '.jpg'), os.path.join(H, 'modell-foer', n + '.png'), os.path.join(H, 'modell-etter', n + '.png')]
        if not all(os.path.exists(x) for x in deler):
            print('mangler', n); continue
        A = Image.new('RGB', (3 * 960 + 40, 540 + 60), (250, 250, 248)); d = ImageDraw.Draw(A)
        for i, (x, t) in enumerate(zip(deler, ['FOTO', 'FØR', 'ETTER (lest av Gemini)'])):
            A.paste(Image.open(x).convert('RGB').resize((960, 540)), (i * 980, 60)); d.text((i * 980 + 10, 12), t, fill=(20, 20, 20), font=f)
        A.save(os.path.join(H, 'ark', n + '.png')); print('ark', n, flush=True)
    print('ARK FERDIG', flush=True)
