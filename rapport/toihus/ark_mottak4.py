# ark-vegar1 mottak 4 (PAG-1756, 25.11): foto | modell fra samme ståsted som mottak 3; Laboratoriegaten foran Tøihuset er asfalt
from PIL import Image, ImageDraw, ImageFont
import json, sys
M='/Users/vegarbakken/sot-maskin/toihus-verktoy/m4'; UT='/Users/vegarbakken/sot-maskin/toihus/rapport/toihus/'
F=lambda s: ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',s)
sp=json.load(open('/Users/vegarbakken/sot-maskin/toihus-verktoy/m3/sp-vegar1.json'))[0]
foto=Image.open('/Users/vegarbakken/sot-maskin/toihus/kilder/arkiv/pb-69/toihuset-langside-vegar-22112026.jpg').convert('RGB')
m=Image.open(M+'/naa/vegar1.png').convert('RGB').crop((0,0,768,1024))
A=Image.new('RGB',(768*2+20,1024+150),(250,250,248)); d=ImageDraw.Draw(A)
for i,(im,t) in enumerate([(foto,'FOTO Vegar 22.11 (toihuset-langside-vegar-22112026.jpg)'),(m,'MODELL (PAG-1756 mottak 4, 25.11)')]):
    A.paste(im,(i*788,96)); d.text((i*788+8,8),t,fill=(20,20,20),font=F(21))
d.text((8,40),f"Samme ståsted som mottak 3: x {sp['modell'][0]}, y {sp['modell'][1]} ({sp['lat']}, {sp['lon']}), retning {sp['heading']}°, 70° loddrett, øye 1,2 m, blikket 6,4° opp.",fill=(80,80,80),font=F(16))
d.text((8,64),"Laboratoriegaten foran Tøihuset (x −103 til −10) er nå asfalt (veibåndet 128/124/120, flaten fl-821 150/146/140), ikke grus 214/204/182. Fotoet hvitbalansert mot sokkelen: ca. 145/132/124.",fill=(80,80,80),font=F(16))
y=96+1024+8
for s in ["Endret: veibåndet (landskap.veier, delt ved x −103; vest for den står grusen), østdelen av fl-4 er ny flate fl-821 i asfalt, og grusflatene fl-627/fl-631 trukket ut av veikantene (stripene langs veien).",
          "Ikke endret: kirken skala 1,6 (Vegar 30.10), løvet på treet til høyre (kartet har ett løvbilde for hele byen). Hvitt nederst er kartets nærplan."]:
    d.text((8,y),s,fill=(60,60,60),font=F(16)); y+=24
A.save(UT+'ark-vegar1.jpg',quality=88); print(UT+'ark-vegar1.jpg')
