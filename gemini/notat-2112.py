#!/usr/bin/env python3
import glob, json, os, re

V = '/Users/vegarbakken/Page Black Dropbox/Page Black Business/20 Paperclip/outputs/teknisk-veikart'
T = os.path.expanduser('~/sot-maskin/gemini-test')

lest = sum(1 for f in glob.glob(T + '/skjema/*.json') if json.load(open(f)).get('status') == 'lest')
alle = len(glob.glob(T + '/skjema/*.json'))
hus = len(json.load(open(T + '/merknader-gemini.json')))

# kjerne: sporlinja
k = V + '/kjerne.md'
s = open(k, encoding='utf-8').read()
ny = ('- 29.11 17:52 • GAMLEBYEN-LEST • åpen • siste 21:12: hele byen lest (%d/%d), %d hus i lest; tegning svakere enn gammelt kart '
      '(vindushøyde, arker, lange vegger) → oppdrag 04 til Gemini; ikke publisert; status/gamlebyen-lest.md' % (lest, alle, hus))
s2, n = re.subn(r'^- 29\.11 17:52 • GAMLEBYEN-LEST • åpen.*$', ny, s, count=1, flags=re.M)
if n:
    open(k, 'w', encoding='utf-8').write(s2)
print('kjerne', n, len(ny))

# dagbok: én linje øverst i lista
d = V + '/dagbok.md'
linjer = open(d, encoding='utf-8').read().split('\n')
i = next((j for j, l in enumerate(linjer) if re.match(r'^(- )?29\.11', l)), None)
if i is not None:
    pre = '- ' if linjer[i].startswith('- ') else ''
    linjer.insert(i, pre + '29.11 • Gamlebyen-lest, hele byen • hele-byen.sh: 756 bilder hentet+lest i 4 faner 19:04–20:53; '
                  'oppdrag 03 (Gemini som kontrollør, ark-bilde+kode) 80 s; 03-bruk.py+03-bygg.sh: svar→bygg 36 s • '
                  'FELLE: vedlegg sendes ikke når Gemini-fanen er skjult (klikk gir SENDT, ingen melding) → gjør fanen aktiv før fest; '
                  'osascript viser linjeskift som CR, fila er hel • 20:42–21:12 (iMac-klokka)')
    open(d, 'w', encoding='utf-8').write('\n'.join(linjer))
print('dagbok', i)

# oppskriften
r = V + '/status/gamlebyen-lest.md'
tillegg = '''

## Tillegg 29.11 21:12 (iMac-klokka)
- FELLE BAKGRUNNSFANE: gemini-spor.py med vedlegg sender ikke når fanen er skjult (document.hidden). Chips vises, klikk gir SENDT, ingen melding. Gjør fanen aktiv (set active tab index) FØR fest. Uten vedlegg går det skjult. gemini-les (ett bilde) gikk skjult.
- FØRSTE STEG NESTE GANG: legg aktiveringen inn i gemini-spor.py (før fest), så fellen er borte for godt.
- HELE BYEN: %d av %d bilder lest, %d hus omformet. Hent+les 19:04:21–20:52:52. etter-lesing.sh = les rest → omform → bygg.
- OPPDRAG 03 (kontrollør: ark/lest-oversikt.jpg + kode), 80 s: vindusbredden var fast (R['vb'] i etter_u). Nå brukes b fra lesingen: RETTELSE i gemini-ligner/verktoy/bygg_merknader.py (backup .bak-*) + ny omformer (281 linjer). oppdrag/03-bruk.py tar et svar i bruk, oppdrag/03-bygg.sh kjører bruk → omform → bygg.
- STÅR IGJEN (sett 21:11, ark/lest-oversikt.jpg mot ark/lest-oversikt-2053.jpg): vindushøyden er fast (brede, lave vinduer), arkene vises ikke på Voldgata 11, lange vegger på skrå gir for få vinduer, Laboratoriet har små vinduer uten bue. Gammelt kart ligner mer i 2 av 3 testbilder. IKKE VIS SOM FERDIG.
- GEMINIS FORSLAG TIL OPPGAVE (ikke innført, krever ny lesing): b = andel av hele vegglengden; type segmentbue; skrå/delvis vegg → u langs veggen + nevn i usikkert.
- VEGAR 20:42–20:56: spurte «er du ferdig» to ganger. Si status fra kilden med klokkeslett, vis bildet, stopp ved 20 min.
''' % (lest, alle, hus)
open(r, 'a', encoding='utf-8').write(tillegg)
print('oppskrift ok', lest, alle, hus)
