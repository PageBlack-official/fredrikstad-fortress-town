#!/usr/bin/env python3
# Tar Geminis skript ut av svaret, bygger utgaven lest i worktree gemini-ligner og lager ark foto | for | lest.
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); SM = os.path.dirname(H); W = os.path.join(SM, 'gemini-ligner')
PY = os.path.join(SM, 'py', 'bin', 'python'); PW = os.path.join(SM, 'repo', 'node_modules', 'playwright', 'index.js')
t = open(os.path.join(H, 'oppdrag', '01-svar.md'), encoding='utf-8').read()
a = t.index('#!/usr/bin/env python3'); b = t.index('print(\'lest klar ->\'', a); b = t.index('\n', b)
kode = t[a:b] + '\n'
# rettet av dirigenten: skriptet kalte seg selv (datalag.alle var byttet ut for kallet)
kode = kode.replace('import datalag\n', 'import datalag\n_ALLE = datalag.alle\n', 1).replace('data = datalag.alle(raa=True)', 'data = _ALLE(raa=True)')
mal = os.path.join(W, 'verktoy', 'bygg_lest.py'); open(mal, 'w', encoding='utf-8').write(kode)
print('SKRIPT', len(kode), 'tegn,', kode.count('\n'), 'linjer', flush=True)
def kjor(cmd, env=None):
    r = subprocess.run(cmd, cwd=W, env=env, capture_output=True, text=True)
    print('>', ' '.join(cmd)[-70:], '| exit', r.returncode, '|', (r.stdout + r.stderr)[-500:].replace('\n', ' / '), flush=True)
    if r.returncode: sys.exit(1)
kjor([PY, '-m', 'py_compile', mal])
mf = os.path.join(W, 'kilder', 'bygg-merknader.json'); m = json.load(open(mf)); nye = json.load(open(os.path.join(H, 'merknader-gemini.json')))
ids = {h['id'] for h in nye}; m['hus'] = [h for h in m['hus'] if h['id'] not in ids] + nye
json.dump(m, open(mf, 'w'), ensure_ascii=False, indent=1); print('MERKNADER flettet', len(nye), flush=True)
kjor([PY, 'verktoy/bygg_merknader.py'])
kjor([PY, 'verktoy/bygg_lest.py'])
K = json.load(open(os.path.join(H, 'sv', 'hent-0.json')))
pkt = [dict(navn=n, lat=k['lat'], lon=k['lon'], heading=k['heading'], pitch=min(k.get('pitch', 88.5), 88.5), fov=min(k.get('fov', 90), 110), oye=2.5) for n, k in K.items()]
ut = os.path.join(H, 'modell-lest'); os.makedirs(ut, exist_ok=True); pf = os.path.join(ut, 'standpunkter.json'); json.dump(pkt, open(pf, 'w'))
env = dict(os.environ, PW_GPU='1', PW_MODUL=PW, BREDDE='1280', HOYDE='720', PATH='/usr/local/bin:' + os.environ.get('PATH', ''))
kjor(['node', os.path.join(W, 'verktoy', 'gatekamera.mjs'), os.path.join(W, 'ut', 'lest', 'index.html'), pf, ut], env)
f = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 30); rader = []
for n in ['bnr-193867952-v6', 'bnr-193972012-v0', 'bnr-193870287-v3']:
    A = Image.new('RGB', (3 * 960 + 40, 600), (250, 250, 248)); d = ImageDraw.Draw(A)
    for i, (x, tt) in enumerate([(os.path.join(H, 'sv', n + '.jpg'), 'FOTO'), (os.path.join(H, 'modell-foer', n + '.png'), 'GAMMELT KART'), (os.path.join(ut, n + '.png'), 'LEST (grunndata + Gemini)')]):
        A.paste(Image.open(x).convert('RGB').resize((960, 540)), (i * 980, 60)); d.text((i * 980 + 10, 12), tt, fill=(20, 20, 20), font=f)
    rader.append(A.resize((1500, int(600 * 1500 / A.width))))
O = Image.new('RGB', (1500, sum(r.height for r in rader) + 20), (255, 255, 255)); y = 0
for r in rader: O.paste(r, (0, y)); y += r.height + 10
O.save(os.path.join(H, 'ark', 'lest-oversikt.jpg'), quality=72)
O.save(os.path.expanduser('~/Library/Application Support/Claude/local-agent-mode-sessions/ecf5de5f-1f5e-4b36-a3c1-892af9d8e10e/75677fad-f235-4753-80d7-9294132eaae5/7b5d3789/uploads/lest-oversikt.jpg'), quality=72)
print('ARK FERDIG', flush=True)
