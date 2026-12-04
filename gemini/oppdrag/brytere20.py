"""Hvilken bryter i kartet tegner de tre stripene under Provianthus-plattformen? Tar samme bilde med én ting slått av om gangen
og teller kremfargede piksler i feltet der stripene står."""
import json, os, subprocess, sys
from PIL import Image
H = os.path.expanduser('~/sot-maskin/gemini-test')
G = os.path.expanduser('~/sot-maskin/gemini-ligner')
s = open(os.path.join(G, 'verktoy', 'gatekamera.mjs'), encoding='utf-8').read()
assert s.count('?skip=1`') == 1
open(os.path.join(G, 'verktoy', 'gatekamera-x.mjs'), 'w', encoding='utf-8').write(s.replace('?skip=1`', "?skip=1${process.env.EKSTRA||''}`"))
ut = os.path.join(H, 'kontroll-prov')
pf = os.path.join(ut, 'standpunkter.json')
html = os.path.join(G, 'ut', 'lest', 'index.html')
def tell(ekstra):
    env = dict(os.environ, PW_GPU='1', PW_MODUL=os.path.join(os.path.dirname(H), 'repo', 'node_modules', 'playwright', 'index.js'), BREDDE='900', HOYDE='900',
               PATH='/usr/local/bin:' + os.environ.get('PATH', ''), EKSTRA=ekstra)
    r = subprocess.run(['node', os.path.join(G, 'verktoy', 'gatekamera-x.mjs'), html, pf, ut, 'prov-striper'], cwd=G, env=env, capture_output=True, text=True)
    im = Image.open(os.path.join(ut, 'prov-striper.png')).convert('RGB').crop((360, 330, 560, 460))
    px = list(im.getdata())
    return sum(1 for (R, Gg, B) in px if R > 205 and Gg > 200 and B > 165 and abs(R - Gg) < 30), r.returncode
for e in sys.argv[1:] or ['', '&nospeil=1', '&liv=0', '&vaer=0', '&straaler=0', '&gyllen=0', '&himmel=0', '&skyer=0', '&fugler=0', '&geiter=0', '&ferge=0', '&festival=0', '&roeyk=0', '&kran=0', '&tegn=0', '&kjolvann=0', '&kaiskum=0', '&gloett=0', '&glott=0', '&stil=0', '&punch=0', '&varm=0', '&natt=0']:
    n, rc = tell(e)
    print('%-14s krempiksler %5d  (exit %d)' % (e or '(alt på)', n, rc), flush=True)
