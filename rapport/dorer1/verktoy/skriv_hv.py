# skriv_hv.py: DØRER 1 (PAG-1917) Hovedvakten bnr-193870325, fire fasader lest
import json
F='/Users/vegarbakken/sot-maskin/vinduer-2411/kilder/husark/bnr-193870325.json'
a=json.load(open(F))
p0,p1,p2,p3=[-182.64,-151.1],[-172.51,-119.66],[-160.09,-123.95],[-170.22,-155.39]
K=1.0543  # V-kjeden 31,33 m strukket til omrisset 33,03
def vi(u,b,z,h,m,us=None,typ='sprosser',**kw):
    e=dict(form='vindu',type=typ,u=round(u,2),z=round(z,2),b=round(b,2),h=round(h,2),merknad=m); 
    if us: e['usikker']=us
    e.update(kw); return e
def el(form,u,b,z,h,m,us=None,**kw):
    e=dict(form=form,u=round(u,2),z=round(z,2),b=round(b,2),h=round(h,2),merknad=m)
    if us: e['usikker']=us
    e.update(kw); return e
UO='u ± 0,25 m (to bilder mai 2024: d2b og d2a stemmer innen 0,25), høyder ± 0,15'
ost=dict(navn='ost',vender='Ø, mot Toldbodgaten/Laboratoriegaten',venstre=p3,hoyre=p2,lengde=33.03,
 bilde='d2b mai 2024 (pano 6mAbEzjV0-ry2AUOmZoYJw, 23 m, 31° på veggen; hele veggen i ett bilde), kontroll d2a mai 2024 (KIc5229Amkk93mcvgz4wGw, 33 m, 22°)',
 maalt_mot='homografi fra de fire veggjørnene i d2b (S-hjørnet x 175, fot y 422, takrenne y 305; N-hjørnet x 877, takrenne y 320, fot y 392), L = 33,03 (omrisset), takfot 3,5 (DOM)',
 merknad='DØRER 1 (PAG-1917): hele Ø-veggen lest i mai 2024 (før: bare u 8–28 i k2i nov. 2020). Høyder for port og vinduene 2–6 fra k2i nov. 2020 (4,55 m unna, ± 0,1); u og bredder fra d2b. Den gamle lesningen satte porten 9,8 og første vindu 11,88, kant i kant; begge 2024-bildene viser en glippe på 0,7 m.',
 elementer=[
  el('port_rund',0.94,1.96,0.0,1.55,'lav rundbuet åpning med mørk plankeport i S-enden (portrom; samme bue i V-veggen i S-enden), d2b x 207–270',UO,farge=[62,56,58]),
  el('aapning',2.97,0.75,0.0,0.99,'lav mørk åpning med jernrist ved siden av buen, d2b x 272–295',UO,type='luke',farge=[45,43,50]),
  vi(6.21,1.18,1.0,1.44,'oliven karm og sprosser, d2b x 367–399',UO),
  el('port_rund',8.86,2.2,0.05,2.1,'rundbuet tofløyet plankeport (beige-oliven planker, sorte jernbånd) i steinomramming; d2b x 437–492, høyden snitt av d2b (1,94) og k2i (2,21)',UO,farge=[130,114,82]),
  vi(11.79,1.24,1.07,1.58,'d2b x 508–536; høyde fra k2i',UO),
  vi(15.36,1.13,1.13,1.52,'d2b x 586–609; høyde fra k2i',UO),
  vi(19.18,1.09,1.21,1.44,'d2b x 661–681; høyde fra k2i',UO),
  vi(22.21,1.67,1.24,1.59,'bredt vindu i teglomramming, d2b x 715–743; høyde fra k2i',UO),
  vi(26.01,1.18,1.3,1.53,'teglomramming, d2b x 777–795; høyde fra k2i',UO),
  vi(30.22,1.01,1.11,1.56,'teglomramming, d2b x 839–853',UO),
 ])
UV='u ± 0,5 m (fire bilder aug. 2010 kjedet, kjeden 31,3 m strukket ×1,054 til omrisset; Googles posisjon), høyder ± 0,2'
def dn(a,b): return (a*K,(b-a)*K)
vest=dict(navn='vest',vender='V, mot plassen foran Slaveriet',venstre=p1,hoyre=p0,lengde=33.03,
 bilde='L0_03, L0_02, L0_01, L0_00 aug. 2010 (pano Nd40SCJodmFER-EbNUXTig, KN3FXIBHu8ZP3wiqAASGgA, RHR_5CwGAFzoOSudxTy37A, Ie0E0HkBz8jd2_krIaHVpQ; 2,8–4,4 m, vinkelrett)',
 maalt_mot='per bilde: takrenne → fot = takfot 3,5 (DOM), N-hjørnet x 90 i L0_03, S-hjørnet x 1132 i L0_01 og x 697 i L0_00; bildene lenket på felles vinduer/dører (buet dør L0_03/L0_02, vindu L0_02/L0_01)',
 merknad='DØRER 1 (PAG-1917): hele V-veggen lest i fire panoramaer fra aug. 2010 (det finnes ingen nyere fri linje innen 40 m: 2019 bare over 50°). Skråfoto mai 2024 mot E viser veggen i skygge med serveringen foran, dørene og vinduene på samme plass. Biler skjuler nedre del av tre vinduer; sålbenken er da satt som nabovinduet.',
 elementer=[
  vi(3.44*K,1.36*K,0.64,2.16,'stort vindu med losholt, oliven karm, L0_03 x 360–467',UV),
  el('port_rund',7.19*K,1.61*K,0.0,2.8,'rundbuet tofløyet dør med glassfelt øverst, mørk oliven (ført som port_rund: dor_rund tegnes hvit med glass), L0_03 x 655–782 og L0_02 x 135–240',UV,farge=[78,70,58]),
  el('lykt',10.56*K,0.5,2.4,0.6,'grønn vegglykt, L0_03',UV,ut=True,farge=[60,90,60]),
  el('dor',11.31*K,1.29*K,0.0,2.9,'tofløyet mørk plankedør (står åpen) med overlys, hvit innerdør; inngangen til Slaveriet, L0_03 x 962–1052 og L0_02 x 410–500',UV,type='tofloyet',farge=[70,55,45]),
  el('lykt',13.1*K,0.5,2.4,0.6,'grønn vegglykt, L0_03/L0_02',UV,ut=True,farge=[60,90,60]),
  vi(17.92*K,1.02*K,1.03,1.89,'oliven karm, L0_02 x 815–880 = L0_01 x 282–348',UV),
  vi(21.64*K,1.0*K,1.1,1.9,'oliven karm, L0_02 x 1042–1105 = L0_01 x 527–590; sålbenken bak bilen',UV),
  vi(24.6*K,1.0*K,1.37,1.74,'jernrist og teglomramming, L0_01 x 748–800 og L0_00 x 220–298 (plassen avviker 0,6 m mellom bildene; snitt)',UV),
  el('port_rund',29.12*K,1.55*K,0.0,1.48,'lav rundbuet åpning med mørk port i teglbue i S-enden (portrommet gjennom huset; samme bue i Ø-veggen), L0_00 x 555–655',UV,farge=[60,52,48]),
 ])
UN='u ± 0,3 m (frontalt aug. 2010, venstre 2,9 m bak nabohuset; oppsettet kontrollert i okt. 2019 på 48°), høyder ± 0,2'
nord=dict(navn='nord',vender='N, mot Toldbodgaten',venstre=p2,hoyre=p1,lengde=13.1,
 bilde='d1b aug. 2010 (pano 7PPb4oFfnlu9wNvGxHJPsg, 16,7 m, 5° på gavlen), kontroll d1a okt. 2019 (Mo8SWylQ4nPNMw3Hsz2bcg, 9 m, 48°) og skråfoto mai 2024 mot S',
 maalt_mot='homografi: gavlens hjørner x 341 (venstre, fra symmetri om spissen x 588) og 835, takfot y 245, fot y 398, L 13,1, takfot 3,5 (DOM)',
 merknad='DØRER 1 (PAG-1917): steinetasje med teglgavl. Tre vinduer i gavlen og to i steinetasjen; det samme i okt. 2019 og i skråfoto mai 2024. Venstre 2,9 m skjules i 2010 av nabohuset; i 2019 er den blank (første vindu 2,8 m fra hjørnet).',
 elementer=[
  vi(4.22,1.14,1.1,1.53,'d1b x 500–543 (2019: u 3,2)',UN),
  vi(9.15,1.25,1.1,1.6,'d1b x 686–733 (2019: u 9,1)',UN),
  vi(3.69,1.27,4.53,1.3,'gavlvindu i teglgavlen, d1b x 480–528',UN),
  vi(6.02,1.33,4.53,1.37,'gavlvindu, d1b x 568–618',UN),
  vi(8.25,1.22,4.58,1.37,'gavlvindu, d1b x 652–698',UN),
 ])
US='u ± 0,3 m (apr. 2010, 12 m, 17° på gavlen; bekreftet i d3b/d3c 2010 og skråfoto mai 2024 mot N), høyder ± 0,3 over takfoten'
sor=dict(navn='sor',vender='S, mot plassen',venstre=p0,hoyre=p3,lengde=13.1,
 bilde='d3a apr. 2010 (pano p4I5IYpt7G1NQRvLeBeIKw, 12 m, 17°), kontroll d3b apr. 2010 og d3c aug. 2010, skråfoto mai 2024 mot N (samme gavl: steinfot, lys grå-brun bordkledning, tre vinduer og luke)',
 maalt_mot='homografi fra hjørnene (x 372 og 877, fot y 480/455, takfot y 312/318), L 13,1, takfot 3,5 (DOM)',
 merknad='DØRER 1 (PAG-1917): steinetasje uten åpninger unntatt en lav luke ved Ø-hjørnet; bordkledd gavl over takfoten med to vinduer og en tofløyet luke i midten, og et vindu under mønet.',
 elementer=[
  el('aapning',10.88,1.31,0.0,0.83,'lav oliven luke i steinfoten ved Ø-hjørnet, d3a x 805–848',US,type='luke',farge=[123,117,77]),
  vi(5.51,0.9,4.41,1.64,'gavlvindu, d3a x 610–645',US),
  el('aapning',6.86,1.43,3.63,2.28,'tofløyet oliven luke midt i gavlen rett over takfoten, d3a x 662–715',US,type='luke',farge=[139,134,103]),
  vi(8.85,0.91,4.37,1.68,'gavlvindu, d3a x 735–767',US),
  vi(6.86,1.43,6.66,1.6,'vindu under mønet, d3a x 662–715',US),
 ])
a['fasader']=[ost,vest,nord,sor]
fk=a['felt_kilder']
fk['vinduer_dorer']='DØRER 1 (PAG-1917): Ø hele veggen Street View d2b/d2a mai 2024 (+ høyder k2i nov. 2020); V fire panoramaer aug. 2010 (L0_00–03); N d1b aug. 2010 + d1a okt. 2019; S d3a apr. 2010 + skråfoto mai 2024 mot N'
fk.pop('vegger_ikke_sett',None)
fk['dorer_provd']='DØRER 1 (PAG-1917): Street View alle år 2009–2024 og alle standpunkter innen 40 m (dorer.py: Ø 36 frie linjer 2010–2024, V 4 (2010, 2019), N 7 (2010–2024), S 6 (bare 2010)); langs V-veggen alle panoramaer innen 20 m (fem, aug. 2010); skråfoto 2024 fire retninger; DOM/DTM langs alle fire vegger (bakken 0,2–0,7, lik på begge langsider); Vegars bilder (rapport/vegar-foto, Dropbox-indeksen: ingen av Hovedvakten); SEFRAK og registerarkets dokumentasjon'
iu=[x for x in a.get('ikke_uttrykt',[]) if not str(x.get('hva','')).startswith('Ø-veggen utenfor')]
iu=[x for x in iu if 'teglomrammingen' not in str(x.get('hva',''))]
iu+= [dict(hva='teglomrammingen rundt tre vinduer på Ø-veggen (u 22–31) og rundt vinduet med jernrist på V-veggen',hvorfor='husarket har ingen omramming for vinduer'),
      dict(hva='S-gavlen er bordkledd over takfoten (grå-brun, stående) og N-gavlen er tegl over takfoten; steinetasjen under',hvorfor='arket har én veggfarge'),
      dict(hva='jernrista i den lave åpningen ved S-hjørnet på Ø-veggen og de grønne lyktene som form',hvorfor='rista er ført som luke; lyktene som lykt'),
      dict(hva='pipene: kartet tegner modellens fire piper langs mønet (én i S-enden); fotoene viser to på V-siden og ingen i S-enden',hvorfor='pipene er ikke målt i DØRER 1'),
      dict(hva='takfoten leses 3,9–4,1 over bakken på gavlene i 2010-bildene, DOM gir 3,5',hvorfor='arket bruker DOM; gavlelementene er målt relativt til takfoten')]
a['ikke_uttrykt']=iu
a['behold_ulest']=False
json.dump(a,open(F,'w'),ensure_ascii=False,indent=1)
print('skrevet', [ (f['navn'],len(f['elementer'])) for f in a['fasader']])
