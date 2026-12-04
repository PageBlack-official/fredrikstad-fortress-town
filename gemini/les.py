#!/usr/bin/env python3
# Gemini leser ett fasadebilde og svarer med korte fakta (JSON). Nokkel: ~/.paperclip/secrets/gemini.env (skrives aldri ut).
import json, os, sys, base64, time, urllib.request, urllib.error
key = [l.split('=', 1)[1].strip() for l in open(os.path.expanduser('~/.paperclip/secrets/gemini.env')) if l.startswith('GEMINI_API_KEY=')][0]
B = 'https://generativelanguage.googleapis.com/v1beta'
def kall(url, data=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None, headers={'x-goog-api-key': key, 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, {'feil': e.read().decode()[:500]}
if sys.argv[1] == 'modeller':
    s, d = kall(B + '/models?pageSize=300')
    print('STATUS', s, d.get('feil', ''))
    for m in d.get('models', []):
        if 'generateContent' in m.get('supportedGenerationMethods', []):
            print(m['name'].replace('models/', ''), m.get('inputTokenLimit'))
elif sys.argv[1] == 'les':
    modell, bilde = sys.argv[2], sys.argv[3]
    sporsmal = ('Bildet viser en husfasade fotografert fra gata. Svar bare med JSON med disse feltene: '
                'etasjer (heltall), vinduer_per_etasje (liste med heltall, nederste etasje forst), dorer (heltall), '
                'veggfarge_rgb (liste med tre heltall), takform (ett av: sal, valm, halvvalm, pult, mansard, flatt, ukjent), '
                'usikkert (liste med korte stikkord om det du ikke ser tydelig). Tell bare det du faktisk ser pa huset midt i bildet.')
    data = {'contents': [{'parts': [{'text': sporsmal}, {'inline_data': {'mime_type': 'image/jpeg', 'data': base64.b64encode(open(bilde, 'rb').read()).decode()}}]}],
            'generationConfig': {'temperature': 0, 'responseMimeType': 'application/json'}}
    t = time.time()
    s, d = kall(B + '/models/' + modell + ':generateContent', data)
    print('STATUS', s, 'SEK', round(time.time() - t, 1))
    if s != 200:
        print(d.get('feil')); sys.exit(1)
    print('SVAR', d['candidates'][0]['content']['parts'][0]['text'].strip()[:700])
    print('BRUK', json.dumps(d.get('usageMetadata', {})))
