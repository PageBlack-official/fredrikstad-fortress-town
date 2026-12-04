#!/usr/bin/env python3
"""Gemini-appen i Chrome leser fasadebilder og svarer med ett skjema per bilde.

Bruk:  python3 gemini-les.py bilder/a.jpg bilder/b.jpg ...
Ut:    skjema/<bildenavn>.json  (skjema + raatekst + sekunder), framdrift paa stdout.

Styrer en egen fane i Google Chrome via AppleScript. Ingen tastetrykk og ingen utklippstavle.
Regel (Vegar 29.11): det skal ligne, ikke vaere 100 %. Usikkert merkes og loekka gaar videre.
Stopper bare hvis Gemini ikke svarer to ganger paa rad (grense eller kontroll hos Google: ikke gaa rundt).
"""
import base64, json, os, subprocess, sys, tempfile, time

HER = os.path.dirname(os.path.abspath(__file__))
AS = os.path.join(HER, 'gemini-js.applescript')
FANE = os.path.join(HER, os.environ.get('GEMINI_FANE', '.fane-id'))
UT = os.path.join(HER, os.environ.get('GEMINI_UT', 'skjema'))

OPPGAVE = ('Bildet viser en husfasade fotografert fra gata. Beskriv huset midt i bildet saa det kan tegnes. Svar bare med JSON med disse feltene: '
           'etasjer (heltall); '
           'rader (liste per etasje, nederste etasje foerst; hver rad er en liste med vinduer, og hvert vindu er et objekt med u = midten av vinduet som andel fra venstre kant av veggen (0 til 1), b = vinduets bredde som andel av veggbredden, og type = vanlig, stort, lite, butikk, bue eller rundt); '
           'dorer (liste med objekter: u = andel fra venstre, type = dor, dobbeldor, port, buet port eller kjellerdor); '
           'arker (liste med objekter: u = andel fra venstre, vinduer = antall vinduer i arken); '
           'takvinduer (liste med u-verdier); piper (heltall); trapp (true eller false); '
           'veggfarge_rgb, listverk_rgb (vindusrammer og hjornebord), sokkel_rgb, takfarge_rgb (tre heltall hver, eller null); '
           'materiale (panel, pusset mur, tegl eller bindingsverk); '
           'takform (sal, valm, halvvalm, pult, mansard, flatt eller ukjent); '
           'synlig (hele, venstre del kuttet eller hoyre del kuttet); '
           'usikkert (liste med korte stikkord om det du ikke ser tydelig). '
           'Maal u langs den veggen som staar mest rett mot kamera. Tell bare det du faktisk ser. Gjett ikke; skriv ukjent eller null.')

EDITOR = ('(document.querySelector(\'[aria-label="Skriv inn en forespørsel til Gemini"]\')'
          '||document.querySelector(\'rich-textarea [contenteditable="true"]\')'
          '||document.querySelector(\'[contenteditable="true"]\'))')
BILDER = 'document.querySelectorAll(\'img[src^="blob:"], img[src^="data:image"]\').length'


if os.environ.get('GEMINI_OPPGAVE'):
    OPPGAVE = open(os.environ['GEMINI_OPPGAVE'], encoding='utf-8').read().strip()


def js(kode):
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
        f.write(kode)
        sti = f.name
    try:
        r = subprocess.run(['osascript', AS, sti, FANE], capture_output=True, text=True, timeout=90)
        return (r.stdout or '').strip() or ('FEIL ' + (r.stderr or '').strip()[:200])
    finally:
        os.unlink(sti)


def ny_chat():
    subprocess.run(['osascript', AS, 'NY', FANE], capture_output=True, text=True, timeout=60)
    for _ in range(30):
        time.sleep(0.7)
        if js('(function(){return ' + EDITOR + ' ? "KLAR" : "VENT";})()') == 'KLAR':
            return True
    return False


def fest(bilde):
    b64 = base64.b64encode(open(bilde, 'rb').read()).decode()
    navn = json.dumps(os.path.basename(bilde))
    lag = ('var b=atob("' + b64 + '"),u=new Uint8Array(b.length);for(var i=0;i<b.length;i++)u[i]=b.charCodeAt(i);'
           'var f=new File([u],' + navn + ',{type:"image/jpeg"});var dt=new DataTransfer();dt.items.add(f);'
           'var ed=' + EDITOR + ';if(!ed)return "INGEN_EDITOR";ed.focus();')
    veier = [
        ('lim', 'ed.dispatchEvent(new ClipboardEvent("paste",{clipboardData:dt,bubbles:true,cancelable:true}));'),
        ('slipp', 'ed.dispatchEvent(new DragEvent("drop",{dataTransfer:dt,bubbles:true,cancelable:true}));'),
        ('filfelt', 'var inp=document.querySelector(\'input[type="file"]\');if(!inp)return "INGEN_FILFELT";'
                    'inp.files=dt.files;inp.dispatchEvent(new Event("change",{bubbles:true}));'),
    ]
    foer = js('(function(){return String(' + BILDER + ');})()')
    for navn_vei, kode in veier:
        js('(function(){' + lag + kode + 'return "OK";})()')
        for _ in range(12):
            time.sleep(0.5)
            if js('(function(){return String(' + BILDER + ');})()') != foer:
                return navn_vei
    return None


def spor():
    tekst = json.dumps(OPPGAVE)
    js('(function(){var ed=' + EDITOR + ';ed.focus();document.execCommand("insertText",false,' + tekst + ');return "OK";})()')
    time.sleep(1)
    return js('(function(){var b=document.querySelector(\'button[aria-label*="Send"]\')||document.querySelector("button.send-button");'
              'if(b&&!b.disabled){b.click();return "SENDT";}'
              'var ed=' + EDITOR + ';ed.dispatchEvent(new KeyboardEvent("keydown",{key:"Enter",code:"Enter",keyCode:13,which:13,bubbles:true}));'
              'return "ENTER";})()')


def svar(maks=150):
    forrige, like, t0 = None, 0, time.time()
    while time.time() - t0 < maks:
        time.sleep(1.5)
        raa = js('(function(){var r=document.querySelectorAll("message-content");'
                 'var t=r.length?r[r.length-1].textContent:"";'
                 'var s=!!document.querySelector(\'button[aria-label*="Stopp"], button[aria-label*="Stop"]\');'
                 'return JSON.stringify({n:r.length,opptatt:s,t:t});})()')
        try:
            d = json.loads(raa)
        except Exception:
            continue
        t = d.get('t', '')
        if d.get('n') and '}' in t and not d.get('opptatt'):
            like = like + 1 if t == forrige else 0
            forrige = t
            if like >= 1:
                return t
        else:
            forrige = t
    return forrige if forrige and '}' in forrige else None


def tolk(t):
    try:
        return json.loads(t[t.index('{'):t.rindex('}') + 1])
    except Exception:
        return None


def main(bilder):
    os.makedirs(UT, exist_ok=True)
    if not os.environ.get('GEMINI_DEL') and len(bilder) > 8:
        # flere faner samtidig: hver arbeider tar hvert n-te bilde i sin egen fane
        n = int(os.environ.get('GEMINI_FANER', '4'))
        pr = [subprocess.Popen([sys.executable, os.path.abspath(__file__)] + bilder[i::n],
                               env=dict(os.environ, GEMINI_DEL=str(i), GEMINI_FANE='.fane-id-' + str(i))) for i in range(n)]
        for p in pr:
            p.wait()
        print('ALLE FERDIG', flush=True)
        return
    feil_paa_rad = 0
    for bilde in bilder:
        navn = os.path.splitext(os.path.basename(bilde))[0]
        t0 = time.time()
        ferdig = os.path.join(UT, navn + '.json')
        if os.path.exists(ferdig) and (json.load(open(ferdig)).get('status') == 'lest'):
            continue  # gjenopptar: hopper over bilder som alt er lest
        res = {'bilde': os.path.basename(bilde), 'skjema': None, 'raa': None, 'vei': None, 'status': 'ulest'}
        if not ny_chat():
            res['status'] = 'ingen editor'
        else:
            res['vei'] = fest(bilde)
            if not res['vei']:
                res['status'] = 'bildet festet seg ikke'
            else:
                res['sendt'] = spor()
                res['raa'] = svar()
                res['skjema'] = tolk(res['raa']) if res['raa'] else None
                res['status'] = 'lest' if res['skjema'] else ('uten svar' if not res['raa'] else 'svar uten skjema')
        res['sek'] = round(time.time() - t0, 1)
        json.dump(res, open(os.path.join(UT, navn + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(navn, '|', res['status'], '|', res['vei'], '|', res['sek'], 's |', json.dumps(res['skjema'], ensure_ascii=False)[:400], flush=True)
        feil_paa_rad = 0 if res['status'] == 'lest' else feil_paa_rad + 1
        if feil_paa_rad >= 2:
            print('STOPP: to bilder paa rad uten lest skjema. Sjekk Gemini-fanen (grense eller kontroll).', flush=True)
            break
    print('FERDIG', flush=True)


if __name__ == '__main__':
    main(sys.argv[1:])
