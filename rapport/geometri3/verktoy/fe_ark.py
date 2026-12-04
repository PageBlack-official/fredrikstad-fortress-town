# fe_ark.py <id> [merknad]: per retning N/E/S/W: skråfoto 2024 (midtutsnitt) | modell FØR (HEAD) | modell ETTER (sm-foer / sm-etter)
#   -> vinduer-2411/rapport/geometri3/ark/<id>-foer-etter.jpg (lokalt, ikke committet)
import sys, os
from PIL import Image, ImageDraw, ImageFont
V='/Users/vegarbakken/sot-maskin/geometri3-verktoy'; ARK='/Users/vegarbakken/sot-maskin/vinduer-2411/rapport/geometri3/ark'
id_=sys.argv[1]; note=sys.argv[2] if len(sys.argv)>2 else ''
f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',20)
CW,CH=520,390; A=Image.new('RGB',(3*CW+20,4*(CH+34)+40),(250,250,248)); d=ImageDraw.Draw(A)
d.text((8,6),f'{id_}  FØR (HEAD 5e41a3ed) | ETTER (PAG-1976)  {note}'[:150],fill=(0,0,0),font=f)
for i,r in enumerate('NESW'):
    y=40+i*(CH+34)
    p=f'{V}/skraa/{id_}-2024-{r}.png'
    if os.path.exists(p):
        im=Image.open(p).convert('RGB'); w,h=im.size; A.paste(im.crop((w//2-340,h//2-255,w//2+340,h//2+255)).resize((CW,CH)),(0,y+28))
    for k,fase in ((1,'foer'),(2,'etter')):
        q=f'{V}/sm-{fase}/{id_}/{id_}-skraa{r}.png'
        if os.path.exists(q): A.paste(Image.open(q).convert('RGB').resize((CW,CH)),(k*(CW+10),y+28))
    d.text((8,y+4),f'SKRÅFOTO 2024 kamera mot {r}',fill=(20,20,20),font=f)
    d.text((CW+18,y+4),f'MODELL FØR fra {r}',fill=(20,20,20),font=f)
    d.text((2*CW+28,y+4),f'MODELL ETTER fra {r}',fill=(20,20,20),font=f)
os.makedirs(ARK,exist_ok=True); ut=f'{ARK}/{id_}-foer-etter.jpg'; A.save(ut,quality=85); print(ut)
