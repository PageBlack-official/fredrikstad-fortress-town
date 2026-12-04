# ark3.py: ark-vegar1 (foto | modell slik kartet tegner | modell med kirken i målt høyde) og ark-vegar3 (foto | modell), mottak 3
from PIL import Image, ImageDraw, ImageFont
import json
M='/Users/vegarbakken/sot-maskin/toihus-verktoy/m3'; VF='/Users/vegarbakken/sot-maskin/hus-2011/rapport/vegar-foto/'; UT='/Users/vegarbakken/sot-maskin/toihus/rapport/toihus/'
F=lambda s: ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',s)
sp=json.load(open(M+'/sp-vegar1.json'))[0]
foto=Image.open(VF+'toihuset-langside-vegar-22112026.jpg').convert('RGB')
a=Image.open(M+'/foer-ny/vegar1-k.png').convert('RGB'); b=Image.open(M+'/kirke1/vegar1-k.png').convert('RGB')
A=Image.new('RGB',(768*3+40,1024+150),(250,250,248)); d=ImageDraw.Draw(A)
for i,(im,t) in enumerate([(foto,'FOTO Vegar 22.11 (toihuset-langside-vegar-22112026.jpg)'),(a,'MODELL slik kartet tegner nå (kirken skala 1,6)'),(b,'MODELL med kirken i målt høyde (skala 1,0)')]):
    A.paste(im,(i*788,96)); d.text((i*788+8,8),t,fill=(20,20,20),font=F(21))
d.text((8,40),f"Samme ståsted i begge modellbildene: x {sp['modell'][0]}, y {sp['modell'][1]} ({sp['lat']}, {sp['lon']}), retning {sp['heading']}°, synsvinkel 70° loddrett, øye 1,2 m, blikket 6,4° opp (tilpasset fotoet; før: øye 2,6 m, 66°, 1,5° ned).",fill=(80,80,80),font=F(16))
d.text((8,64),"Kupelen med spir er tårnet på Gamlebyen kirke (bnr-193867529), 137 m bak Tøihuset i retning 17°. Kartet tegner det 1,6 ganger målt høyde («landemerke: dramatisk, ikke korrekt», Vegar 30.10).",fill=(80,80,80),font=F(16))
y=96+1024+8
for s in ["Målt høyde: spiret 36,7 m over bakken (kirke.ai), DOM 32 m. Fra ståstedet ligger toppen 14,4° over vannrett, mønet på Tøihuset 15,7° (mønet 12,3 m over bakken i kartet og i DOM). Tårnet skjules da helt, som i fotoet.",
          "Bakken: kartet har gress langs veggen (ca. 6 m), grusveien (ca. 10,5 m) og gressbakken; ortofoto 2024 gir 7 m og 9,3 m. Den store sandflaten kom av at kameraet sto for høyt. Hvitt nederst er kartets nærplan (ca. 3 m), ikke bakken."]:
    d.text((8,y),s,fill=(60,60,60),font=F(16)); y+=24
A.save(UT+'ark-vegar1.jpg',quality=88); print(UT+'ark-vegar1.jpg')
# ark-vegar3: foto | modell (samme ståsted som mottak 2)
s3=[p for p in json.load(open('/Users/vegarbakken/sot-maskin/toihus-verktoy/standpunkter.json')) if p['navn']=='vegar3'][0]
f3=Image.open(VF+'toihuset-gavl-ramper-vegar-22112026.jpg').convert('RGB'); m3=Image.open(M+'/naa/vegar3.png').convert('RGB').resize((768,1024))
B=Image.new('RGB',(1556,1090),(250,250,248)); B.paste(f3,(0,66)); B.paste(m3,(788,66)); d=ImageDraw.Draw(B)
d.text((10,6),'FOTO Vegar 22.11 (toihuset-gavl-ramper-vegar-22112026.jpg)',fill=(20,20,20),font=F(22)); d.text((798,6),'MODELL (PAG-1756, mottak 3, 23.11)',fill=(20,20,20),font=F(22))
d.text((10,36),f"ståsted modell x {s3['modell'][0]}, y {s3['modell'][1]} ({s3['lat']}, {s3['lon']}), retning {s3['heading']}°, synsvinkel {s3['fov']}° loddrett, øye {s3['oye']} m",fill=(90,90,90),font=F(16))
B.save(UT+'ark-vegar3.jpg',quality=88); print(UT+'ark-vegar3.jpg')
