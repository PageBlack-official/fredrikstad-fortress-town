# grid.py <bilde> x0,y0,x1,y1 skala ut : utsnitt med pikselrutenett (hver 10 px, tall hver 50) i originalkoordinater
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
im=Image.open(sys.argv[1]).convert('RGB'); x0,y0,x1,y1=map(int,sys.argv[2].split(',')); s=float(sys.argv[3])
c=im.crop((x0,y0,x1,y1)); 
if len(sys.argv)>5: c=ImageOps.autocontrast(c,cutoff=1)
c=c.resize((int((x1-x0)*s),int((y1-y0)*s)),Image.LANCZOS); d=ImageDraw.Draw(c); f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',14)
for x in range((x0//10+1)*10,x1,10):
    X=(x-x0)*s; d.line([(X,0),(X,c.height)],fill=(255,255,0) if x%50==0 else (90,90,90),width=1)
    if x%50==0: d.text((X+2,2),str(x),fill=(255,255,0),font=f)
for y in range((y0//10+1)*10,y1,10):
    Y=(y-y0)*s; d.line([(0,Y),(c.width,Y)],fill=(255,255,0) if y%50==0 else (90,90,90),width=1)
    if y%50==0: d.text((2,Y+2),str(y),fill=(255,255,0),font=f)
c.save(sys.argv[4],quality=90)
