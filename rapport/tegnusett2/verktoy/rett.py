# rett.py: TEGN USETT 2 (PAG-1942) – retter de fire arkene som kan godkjennes (Studio 27.11)
import json, copy
G='/Users/vegarbakken/sot-maskin/vinduer-2411/kilder/husark/'
DOR='dører prøvd: rapport/dorer1/usett.csv (PAG-1917) og rapport/dorer2/usett.csv (PAG-1922)'
AV='Studio etter TEGN USETT 2-regelen (PAG-1942, bestilt av Fable/døgnvakta)'
def last(i): return json.load(open(G+i+'.json'))
def lagre(i,a): json.dump(a,open(G+i+'.json','w'),ensure_ascii=False,indent=1)
def godkjenn(a,grunn):
    g=a['godkjent']; gammel=g.get('grunn') or ''
    g.update(ja=True,av=AV,dato='2026-11-27',forslag=True,grunn=grunn+(' | '+gammel if gammel else ''))
def ut(a,hva,hvorfor): a.setdefault('ikke_uttrykt',[]).append({'hva':hva,'hvorfor':'TEGN USETT 2 (PAG-1942): '+hvorfor})

# ---------- Kabelmagasinet ----------
i='bnr-193867421'; a=last(i); F={f['navn']:f for f in a['fasader']}
so=F['SØ-gavlen']
for e in so['elementer']: e['u']=round(e['u']+0.84,2)
so['bilde']='v2 apr. 2010 (høyder, form) + skråfoto 2024 mot N (u: affin modell fra takfothjørnene og gavlspissen, ark 2-skraaN)'
so['merknad']=('TEGN USETT 2 (PAG-1942): de fire åpningene i v2 apr. 2010 står i skråfoto 02.05.2024 mot N med samme rekkefølge og innbyrdes avstand '
  '(2,42 mot 2,38 m oppe, 5,11 mot 5,55 nede), men hele raden 0,84 m lenger mot NØ (2010-hjørnet til venstre står i vollen). u er flyttet +0,84 etter 2024; '
  'restavvik 0,10–0,35 m. Høydene står fra v2 (nesten rett på); skråfotoet gir ± 0,7 i høyden og brukes ikke til z.')
nv=F['NV-gavlen']
nv['merknad']=(nv.get('merknad','')+' | TEGN USETT 2 (PAG-1942): kontrollert i Commons «Isegran.JPG» 29.08.2006 (nesten rett på, 18 px/m langs, 47 px/m i høyden): '
  'vinduene nede u 3,08 og 8,86, døra 5,94, gavlvinduene 4,51 og 7,03 (arket 2,74/8,97/5,88/4,65/7,11, alle innen 0,34 m); '
  'og i skråfoto 2024 mot S (affin): gavlvinduene 4,67 og 6,90, vinduet nede V 3,04 (innen 0,30 m). Merk: «Isegran.JPG» viser NV-gavlen, ikke SØ-gavlen som DØRER 2 skrev.')
a['behold_ulest']=False
a['hus']['piper']=[{'fasade':'SØ-gavlen','u':6.15,'inn':0.4,'farge':[178,170,156]}]
a['ikke_uttrykt']=[x for x in a['ikke_uttrykt'] if not x['hva'].startswith('pipa står i SØ-gavlen')]
ut(a,'pipa i SØ-gavlen som en pilaster fra bakken til 1,2 m over mønet','pipa over mønet er ført i hus.piper (u 6,15, skråfoto 2024 mot N); pilasteren ned gavlen er ikke en form (veggfarge)')
ut(a,'langveggene 65° (14,7 m) og 245° (14,7 m): USETT, tegnet blanke i husets veggfarge','jordvollen ligger opp mot takfoten på begge (Street View apr. 2010, skråfoto 2024 N/E/W); ingen åpninger gjettet (behold_ulest false). '+DOR)
ut(a,'lykt på armen til venstre for døra i NV-gavlen','sett i Commons 2006 og k0n 2010, ikke en form')
a['felt_kilder']['vinduer_dorer']=('SØ-gavlen: v2 apr. 2010 (høyder) + skråfoto 2024 mot N (u, +0,84); NV-gavlen: k0n apr. 2010, kontrollert i Commons «Isegran.JPG» 2006 og skråfoto 2024 mot S; TEGN USETT 2 (PAG-1942)')
a['felt_kilder']['vegger_ikke_sett']=('TEGN USETT 2 (PAG-1942) / MÅL USETT 2 (PAG-1898): ikke sett, tegnet blanke: langveggene 65° (14,7 m) og 245° (14,7 m); '
  'jordvollen ligger opp mot takfoten langs begge (Street View apr. 2010 k1n/u0, skråfoto 2024 N/E/W)')
godkjenn(a,'USETT-TEGNET: (lest: SØ-gavlen 155° (v2 apr. 2010 + skråfoto 2024 mot N, u flyttet +0,84 etter 2024, restavvik ≤ 0,35 m), NV-gavlen 335° (k0n apr. 2010, kontrollert i Commons «Isegran.JPG» 29.08.2006 innen 0,34 m og skråfoto 2024 mot S innen 0,30 m), tak, takform sal og takfarge (skråfoto 2024 fire retninger, ortofoto, DOM), pipa (skråfoto 2024 N); usett: langveggene 65° og 245° (jordvollen), blanke i veggfargen; dører: dorer1+dorer2). TEGN USETT 2 (PAG-1942): 44, 48, 52 OK og dom_sjekk OPPFYLT med arket godkjent')
lagre(i,a)

# ---------- Kullboden ----------
i='bnr-193867405'; a=last(i)
keep=[f for f in a['fasader'] if f['navn']=='SV-gavlen']; bort=[f for f in a['fasader'] if f['navn']!='SV-gavlen']
for f in bort:
    ut(a,f"{f['navn']} ({f['vender']}): USETT, tegnet blank i husets veggfarge; 2010-lesningen er tatt ut av arket: "+'; '.join(f"{e.get('form') or e.get('type')} u {e['u']} z {e['z']} b {e['b']} h {e['h']}" for e in f['elementer']),
       f"bare sett i Street View apr. 2010 ({f['bilde'][:60]}); skråfoto 2024 viser veggen i slagskygge eller bak trær uten åpninger som kan måles, så ingen senere kilde bekrefter aksene. "+DOR)
a['fasader']=keep
sv=keep[0]; sv['merknad']=(sv.get('merknad','')+' | TEGN USETT 2 (PAG-1942): kontrollert i skråfoto 02.05.2024 mot N (affin modell fra takfothjørnene og gavlspissen): '
  'vinduene nede u 2,54 og 8,56, gavlvinduet 5,16 (arket 2,08/8,12/5,08, innen 0,46 m). Høydene står fra k3n 2010.')
a['behold_ulest']=False
a['felt_kilder']['vinduer_dorer']='SV-gavlen: Street View apr. 2010 k3n, kontrollert i skråfoto 2024 mot N innen 0,46 m (TEGN USETT 2, PAG-1942). De tre andre veggene er usett (ikke_uttrykt)'
a['felt_kilder']['vegger_ikke_sett']=('TEGN USETT 2 (PAG-1942): ikke sett, tegnet blanke: NØ-gavlen 30° (10,4 m), SØ-langveggen 120° (12,1 m) og NV-langveggen 300° (12,1 m). '
  'Bare Street View apr. 2010; skråfoto 2024 viser NØ-gavlen i slagskygge (mot S), SØ-veggen i skygge bak greiner (mot W) og NV-veggen bak trærne (mot E)')
godkjenn(a,'USETT-TEGNET: (lest: SV-gavlen 210° (k3n apr. 2010, kontrollert i skråfoto 2024 mot N innen 0,46 m), tak, takform sal og takfarge (skråfoto 2024, DOM), pipa; usett: NØ-gavlen 30°, SØ-langveggen 120° og NV-langveggen 300° (bare 2010, ikke bekreftet etter 2010), blanke i veggfargen; dører: dorer1+dorer2). TEGN USETT 2 (PAG-1942): 44, 48, 52 OK og dom_sjekk OPPFYLT med arket godkjent')
lagre(i,a)

# ---------- Annekset ----------
i='bnr-193867448'; a=last(i); F={f['navn']:f for f in a['fasader']}
no=F['gavl_no']
for e in no['elementer']:
    if e['z']>4: e['z']=round(e['z']+0.65,2)
no['bilde']='Street View apr. 2010 k1n (u, størrelser) + skråfoto 2024 mot S (kontroll av u, gavlvinduenes høyde)'
no['merknad']=(no.get('merknad','')+' | TEGN USETT 2 (PAG-1942): skråfoto 02.05.2024 mot S (affin modell fra takfothjørnene og gavlspissen) gir de fire vinduene '
  'u 2,13 / 6,06 nede og 3,30 / 6,12 i gavlen (arket 2,44/6,43/3,39/6,22, innen 0,37 m). Gavlvinduene sto under takfoten i 2010-lesningen (z 4,3–4,4 mot takfot 4,5); '
  '2024 setter dem 0,6–0,7 m høyere, så de er løftet 0,65 m. Vinduene nede stemmer innen 0,26 m i høyden.')
a['behold_ulest']=False
a['hus']['piper']=[]
ut(a,'NV-langveggen 300° (11,2 m): USETT, tegnet blank i husets veggfarge','skråfoto 2024 mot E viser to vinduer i dyp skygge ved NØ-enden under takfoten, resten bak trekronene; ikke målbart (ingen hjørner, ± 1 m), så ingen åpninger er tegnet (behold_ulest false), som SØ-veggen på Vollmesterboligen i PAG-1914. '+DOR)
ut(a,'pipe','modellen tegnet en rød pipe; ingen pipe ses i skråfoto 2024 i noen av de fire retningene, så hus.piper er tom')
a['ikke_uttrykt']=[x for x in a['ikke_uttrykt'] if not x['hva'].startswith('høydene i skråfotoet og Street View')]
ut(a,'høydene mellom kildene','gavlvinduene på NØ-gavlen er løftet 0,65 m etter skråfoto 2024 (de sto under takfoten i 2010-lesningen); vinduene på SV- og SØ-siden er lest i skråfoto 2024 med samme metode, ± 0,4 i høyden')
a['felt_kilder']['vinduer_dorer']=('SV-gavlen og SØ-langveggen fra skråfoto 2024 (homografi, H = takfoten 4,5; SV-vinduet i gavlen også i Commons «Isegran.JPG» 2006), '
  'NØ-gavlen fra Street View apr. 2010 k1n kontrollert i skråfoto 2024 mot S innen 0,37 m, gavlvinduene løftet 0,65 m (TEGN USETT 2, PAG-1942)')
a['felt_kilder']['vegger_ikke_sett']=('TEGN USETT 2 (PAG-1942) / MÅL USETT 2 (PAG-1898): ikke sett, tegnet blank: NV-langveggen 300° (11,2 m); i skråfoto 2024 mot E bare to vinduer i skygge ved NØ-enden, ikke målbare; '
  'Street View k0n apr. 2010 viser et annet hus')
godkjenn(a,'USETT-TEGNET: (lest: SV-gavlen 210° (skråfoto 2024 mot N), SØ-langveggen 120° (skråfoto 2024 mot W), NØ-gavlen 30° (k1n apr. 2010, kontrollert i skråfoto 2024 mot S innen 0,37 m, gavlvinduene løftet 0,65 m), tak, takform sal og takfarge (skråfoto 2024, DOM), ingen pipe; usett: NV-langveggen 300° (to vinduer i skygge, ikke målbare), blank i veggfargen; dører: dorer1+dorer2). TEGN USETT 2 (PAG-1942): 44, 48, 52 OK og dom_sjekk OPPFYLT med arket godkjent')
lagre(i,a)

# ---------- Widdingstua ----------
i='bnr-193867480'; a=last(i); f=a['fasader'][0]
f['merknad']=(f.get('merknad','')+' | TEGN USETT 2 (PAG-1942): kontrollert i skråfoto 02.05.2024 mot S og E (u langs takfotlinja): to vinduer står i begge, '
  'u 2,78/3,0 og 7,41/7,6 (arket 3,08 og 7,24, innen 0,36 m). Vinduene u 1,37 og 9,58 og døra u 8,13 ligger i slagskygge i begge retningene: ikke bekreftet, ikke motsagt.')
a['behold_ulest']=False
ut(a,'SØ-langveggen 139° (11,7 m), SV-gavlen 227° (7,5 m) og NØ-gavlen 43° (8,0 m): USETT, tegnet blanke i husets veggfarge',
   'slagskygge under trærne (SØ), fjellknausen og bare skrått i 2010; skråfoto 2024 mot E viser bare de hvite vindskiene i SV-gavltoppen (det MÅL USETT 2 kalte et gavlvindu er ikke målbart og ses som vindskiene), ingen åpninger gjettet (behold_ulest false). '+DOR)
a['felt_kilder']['vegger_ikke_sett']=('TEGN USETT 2 (PAG-1942) / MÅL USETT 2 (PAG-1898): ikke sett, tegnet blanke: SØ-langveggen 139° (11,7 m), SV-gavlen 227° (7,5 m) og NØ-gavlen 43° (8,0 m). '
  'Slagskygge, fjellknausen og trær i skråfoto 2024 og Street View apr. 2010')
godkjenn(a,'USETT-TEGNET: (lest: NV-langveggen 316° (k1n apr. 2010, kontrollert i skråfoto 2024 mot S og E: to av fem akser innen 0,36 m, de tre andre i slagskygge, ikke motsagt), tak, takform sal og takfarge (skråfoto 2024, ortofoto, DOM); usett: SØ 139°, SV-gavlen 227°, NØ-gavlen 43°, blanke i veggfargen; dører: dorer1+dorer2). TEGN USETT 2 (PAG-1942): 44, 48, 52 OK og dom_sjekk OPPFYLT med arket godkjent')
lagre(i,a)
print('ok')
