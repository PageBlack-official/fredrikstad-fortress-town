#!/usr/bin/env python3
"""Stort før/etter for rad 1 og 2: FOTO | lest 20:53 | lest nå. Bruk: for-etter-rad.py <ark-før> <ark-etter> <ut.jpg> <etikett-før> <etikett-etter>"""
import sys
from PIL import Image, ImageDraw, ImageFont

foer, etter, ut, e1, e2 = sys.argv[1:6]
A, B = Image.open(foer).convert('RGB'), Image.open(etter).convert('RGB')
w, h = A.size
k = w / 1800.0
kol = [(0, 592), (1208, 1800)]
rad = [(37, 370), (419, 752)]
f = ImageFont.load_default(size=30)
pw, ph, topp = 900, int(900 * 333 / 592), 46
ark = Image.new('RGB', (pw * 3 + 20, (ph + topp) * 2 + 10), (250, 250, 248))
d = ImageDraw.Draw(ark)
for r, (y0, y1) in enumerate(rad):
    biter = [(A, kol[0], 'FOTO'), (A, kol[1], e1), (B, kol[1], e2)]
    for c, (bilde, (x0, x1), tekst) in enumerate(biter):
        b = bilde.crop((int(x0 * k), int(y0 * k), int(x1 * k), int(y1 * k))).resize((pw, ph), Image.LANCZOS)
        x, y = c * (pw + 10), r * (ph + topp + 10)
        d.text((x + 6, y + 6), tekst, fill=(20, 20, 20), font=f)
        ark.paste(b, (x, y + topp))
ark.save(ut, quality=88)
print(ark.size)
