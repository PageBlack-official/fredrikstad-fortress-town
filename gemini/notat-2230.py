#!/usr/bin/env python3
import re
V = '/Users/vegarbakken/Page Black Dropbox/Page Black Business/20 Paperclip/outputs/teknisk-veikart'

k = V + '/kjerne.md'
s = open(k, encoding='utf-8').read()
ny = ('- 29.11 17:52 • GAMLEBYEN-LEST • åpen • 22:28 natt.sh går (Gemini-sløyfe, maks 12 runder; logg gemini-test/oppdrag/natt.log, arkiv runder/rN). '
      'I morgen: se ark per runde, velg beste. Mangler arker+listverk. Ikke publisert. status/gamlebyen-lest.md')
s2, n = re.subn(r'^- 29\.11 17:52 • GAMLEBYEN-LEST • åpen.*$', ny, s, count=1, flags=re.M)
if n:
    open(k, 'w', encoding='utf-8').write(s2)
print('kjerne', n, len(ny))

d = V + '/dagbok.md'
l = open(d, encoding='utf-8').read().split('\n')
i = next((j for j, x in enumerate(l) if re.match(r'^(- )?29\.11', x)), None)
if i is not None:
    pre = '- ' if l[i].startswith('- ') else ''
    l.insert(i, pre + '29.11 • Gamlebyen-lest: Gemini-sløyfe uten meg • natt.sh: ark-bilde+kode → Gemini svarer med hele filer mellom «# FIL:» og «# SLUTT FIL» '
             '→ 04-bruk.py → omform → bygg → nytt ark; 2 runder ga vindusrytme+buer (22:14–22:22) • FELLE: polling hvert 30 s er tokens for ingenting; '
             'skjult fane = ikke sendt, og jeg kalte årsaken skjermsparer uten å sjekke (pmset: sleep 0, Vegar satt der); write_file-roten er nå ~/Claude • 22:12–22:30')
    open(d, 'w', encoding='utf-8').write('\n'.join(l))
print('dagbok', i)

open(V + '/status/gamlebyen-lest.md', 'a', encoding='utf-8').write('''

## Tillegg 29.11 22:30 (iMac-klokka)
- SLØYFA (Vegars krav: Gemini gjør jobben, jeg ser bare sluttbildet): `nohup sh oppdrag/natt.sh 12 &` i ~/sot-maskin/gemini-test. Per runde: aktiver-fane.applescript (Chrome fram, sjekk document.hidden) → gemini-spor med ark+kode → 04-bruk.py (hele filer mellom # FIL: og # SLUTT FIL, kompileres, backup .forrige) → omform → lest-bygg → arkiv runder/rN/. Stopper på LIGNER, to bom på rad eller N. Holder maskin og skjerm våkne selv (caffeinate -w), slipper når den er ferdig.
- IKKE POLL. Start, sjekk én gang at runde 1 er sendt, si fra til Vegar, les oppdrag/natt.log når han spør.
- RETTET: skjult fane kl. 22:16 skyldtes ikke skjermsparer (pmset: sleep 0; displaysleep 10 holdt av Adobe; Vegar satt ved maskinen). Årsak ukjent [GJETTET: Chrome-vinduet dekket]. Jeg sa det som fakta. Systeminnstillingene trengte ingen endring.
- Filesystem-MCP skriver nå bare til Page Black Business, Downloads, ~/.paperclip, ~/bin, ~/Claude → skriv til ~/Claude og mv derfra.
- STATUS 22:22 (runder/r0): vindusrytme rad 1 og buer rad 2 bra. Mangler arker, hvitt listverk; buevindu rad 3 lite. Arket viser 3 av 7 testbilder: fare for at Gemini tilpasser til de tre → neste: flere testbilder i arket.
- I MORGEN: les oppdrag/natt.log, se runder/rN/lest-oversikt.jpg, velg beste runde (kopier filene tilbake fra runder/rN om siste runde er dårligere), vis Vegar. Publisering til lest/ bare etter hans ja.
''')
print('oppskrift ok')
