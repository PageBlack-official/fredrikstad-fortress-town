# usett_ark.py <id> <retn N|E|S|W> <NR> <tekst> : modellen alene (godkjent i kopi) fra skråretningen, merket USETT -> rapport/tegnusett2/ark/<id>-<NR>-usett.jpg
import sys
from PIL import Image,ImageDraw,ImageFont
V='/Users/vegarbakken/sot-maskin/tegnusett2-verktoy'; ARK='/Users/vegarbakken/sot-maskin/vinduer-2411/rapport/tegnusett2/ark'
i,r,nr,tekst=sys.argv[1:5]
im=Image.open(f'{V}/sm2/{i}/{i}-skraa{r}.png').convert('RGB')
import textwrap
linjer=[l for p in tekst.split('|') for l in textwrap.wrap(p.strip(),88)]
W,H=im.size; TOP=60+26*len(linjer); out=Image.new('RGB',(W,H+TOP),(250,249,246)); out.paste(im,(0,TOP)); d=ImageDraw.Draw(out)
try: f1=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',26); f2=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',19)
except Exception: f1=f2=ImageFont.load_default()
d.text((14,10),f'USETT  {i}  modell alene, trær innen 16 m skjult, kamera mot {r}',fill=(170,20,20),font=f1)
y=48
for linje in linjer: d.text((14,y),linje.strip(),fill=(20,20,20),font=f2); y+=26
if W>1600: out=out.resize((1600,int(out.height*1600/W)))
out.save(f'{ARK}/{i}-{nr}-usett.jpg',quality=85); print(f'{ARK}/{i}-{nr}-usett.jpg')
