#!/usr/bin/env python3
"""Dirigentens taktstokk: gir Gemini-appen en oppgave (tekstfil) med vedlegg og lagrer hele svaret.

Bruk:  python3 gemini-spor.py <oppgave.txt> <svar.md> [vedlegg ...]
Vedlegg: bilder (jpg/png), pdf, og alt annet som tekst (kodefiler faar .txt bak navnet).
Bruker en egen fane (.fane-id-spor), saa leseloekka i sin fane ikke forstyrres.
"""
import base64, importlib.util, json, os, sys, time

HER = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('les', os.path.join(HER, 'gemini-les.py'))
L = importlib.util.module_from_spec(_s); _s.loader.exec_module(L)
L.FANE = os.path.join(HER, '.fane-id-spor')
MIME = {'.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.pdf': 'application/pdf'}


def fest(filer):
    deler = []
    for f in filer:
        ext = os.path.splitext(f)[1].lower()
        mime = MIME.get(ext, 'text/plain')
        navn = os.path.basename(f) if ext in MIME else os.path.basename(f) + '.txt'
        b64 = base64.b64encode(open(f, 'rb').read()).decode()
        deler.append('(function(){var b=atob("' + b64 + '"),u=new Uint8Array(b.length);'
                     'for(var i=0;i<b.length;i++)u[i]=b.charCodeAt(i);'
                     'dt.items.add(new File([u],' + json.dumps(navn) + ',{type:"' + mime + '"}));})();')
    return L.js('(function(){var dt=new DataTransfer();' + ''.join(deler) + 'var ed=' + L.EDITOR + ';'
                'if(!ed)return "INGEN_EDITOR";ed.focus();'
                'ed.dispatchEvent(new ClipboardEvent("paste",{clipboardData:dt,bubbles:true,cancelable:true}));'
                'return "LIMT "+dt.items.length;})()')


def send(tekst):
    L.js('(function(){var ed=' + L.EDITOR + ';ed.focus();document.execCommand("insertText",false,' + json.dumps(tekst) + ');return "OK";})()')
    for _ in range(40):
        time.sleep(2)
        r = L.js('(function(){var b=document.querySelector(\'button[aria-label*="Send"]\')||document.querySelector("button.send-button");'
                 'if(b&&!b.disabled&&b.getAttribute("aria-disabled")!=="true"){b.click();return "SENDT";}return "VENT";})()')
        if r == 'SENDT':
            return True
    return False


def svar(maks=600):
    forrige, like, t0 = '', 0, time.time()
    while time.time() - t0 < maks:
        time.sleep(4)
        raa = L.js('(function(){var r=document.querySelectorAll("message-content");'
                   'return JSON.stringify({n:r.length,t:r.length?r[r.length-1].textContent:""});})()')
        try:
            t = json.loads(raa).get('t', '')
        except Exception:
            continue
        if len(t) > 20 and t == forrige:
            like += 1
            if like >= 3:
                return t
        else:
            like = 0
        forrige = t
    return forrige or None


def main(oppgave, ut, vedlegg):
    t0 = time.time()
    if not L.ny_chat():
        print('INGEN EDITOR'); sys.exit(1)
    if vedlegg:
        print(fest(vedlegg), flush=True)
        time.sleep(4 + 2 * len(vedlegg))
    if not send(open(oppgave, encoding='utf-8').read()):
        print('FIKK IKKE SENDT'); sys.exit(1)
    t = svar()
    if not t:
        print('UTEN SVAR'); sys.exit(1)
    open(ut, 'w', encoding='utf-8').write(t)
    print('SVAR', len(t), 'tegn |', round(time.time() - t0), 's |', ut, flush=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
