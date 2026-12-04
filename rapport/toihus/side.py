# side.py: foto | modell side om side (Vegars foto venstre, modellen høyre), ett ark per ståsted
import sys, json
from PIL import Image, ImageDraw, ImageFont
F={'vegar1':'toihuset-langside-vegar-22112026.jpg','vegar2':'toihuset-port-valm-vegar-22112026.jpg','vegar3':'toihuset-gavl-ramper-vegar-22112026.jpg'}
mappe=sys.argv[1]; ut=sys.argv[2]; tittel=sys.argv[3] if len(sys.argv)>3 else ''
f1=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',22)
S=json.load(open('standpunkter.json'))
for p in S:
    n=p['navn']; a=Image.open('/Users/vegarbakken/sot-maskin/hus-2011/rapport/vegar-foto/'+F[n]).convert('RGB').resize((768,1024))
    b=Image.open(f'{mappe}/{n}.png').convert('RGB').resize((768,1024))
    A=Image.new('RGB',(1556,1090),(250,250,248)); A.paste(a,(0,66)); A.paste(b,(788,66)); d=ImageDraw.Draw(A)
    d.text((10,6),f'FOTO Vegar 22.11 ({F[n]})',fill=(20,20,20),font=f1)
    d.text((798,6),f'MODELL {tittel}',fill=(20,20,20),font=f1)
    d.text((10,36),f"ståsted modell x {p['modell'][0]}, y {p['modell'][1]} ({p['lat']}, {p['lon']}), retning {p['heading']}°, synsvinkel {p['fov']}° loddrett, øye {p['oye']} m",fill=(90,90,90),font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',16))
    A.save(f'{ut}-{n}.jpg',quality=88); print(f'{ut}-{n}.jpg')
