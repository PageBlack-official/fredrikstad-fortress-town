# Arkene for PAG-1758: foto | modell. Kjøres fra worktreet; modellbildene fra verktoy/gatekamera (standpunkter.json).
import sys
from PIL import Image, ImageDraw, ImageFont
T = sys.argv[1]; R = 'rapport/proviant'; V = 'kilder/arkiv/bnr-193870317/'
f1 = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 22); f2 = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 15)
def ark(paneler, ut, hoyde):
    bilder = [(Image.open(p).convert('RGB'), t, u) for p, t, u in paneler]
    bilder = [(b.resize((int(b.width * hoyde / b.height), hoyde)), t, u) for b, t, u in bilder]
    W = sum(b.width for b, _, _ in bilder) + 12 * (len(bilder) - 1)
    A = Image.new('RGB', (W, hoyde + 64), (250, 250, 248)); d = ImageDraw.Draw(A); x = 0
    for b, t, u in bilder:
        A.paste(b, (x, 64)); d.text((x + 8, 6), t, fill=(20, 20, 20), font=f1); d.text((x + 8, 36), u, fill=(70, 70, 70), font=f2); x += b.width + 12
    A.save(f'{R}/{ut}', quality=88); print(ut, A.size)
ark([(V + 'proviant-gavl-plattform-vegar-22112026.jpg', 'FOTO  Vegar 22.11 fra vollen', 'fasit'),
     (f'{T}/m-uten/v4.png', 'MODELL  samme ståsted (beregnet)', '(-201,1; -164,5), øye 4,8 m, retning 352°, 50° loddrett. Trærne foran tatt ut av bildet'),
     (f'{T}/m/v4.png', 'MODELL  som kartet står', 'med trærne 775, 1153, 1169, 1196, 1226, 1390 (står ikke i fotoet)')], 'ark-1-gavl-fra-vollen.jpg', 768)
ark([(V + 'kanoner-side-vegar-22112026.jpg', 'FOTO  kanonene fra siden', 'Vegar 22.11'),
     (V + 'kanon-bak-vegar-22112026.jpg', 'FOTO  bakfra', 'Vegar 22.11'),
     (f'{T}/m/kanon.png', 'MODELL  kanon 2 på plattformen', 'løp 2,7 m, hjul 1,0 m, lavett og hjul rødmalt, gule kanter')], 'ark-2-kanonene.jpg', 1024)
ark([('rapport/hus2/sv/bnr-193870317-c8k.jpg', 'FOTO  Street View aug. 2010 (c8, 21.11)', 'pano RHR_5CwGAFzoOSudxTy37A, retning 355,8°'),
     (f'{T}/m/c8p.png', 'MODELL  samme ståsted og retning', 'blikket 8,5° ned (vannrett står kontrollkameraet under gårdsplassen, kjent feil)')], '../hus2/ark/bnr-193870317-ark-3-sv-c8.jpg', 720)
ark([(f'{T}/m-top.png' if False else f'{T}/m/top.png', 'MODELL  ovenfra (sørvest)', 'gavlen, plattformen, stripa med kanonene, brystning med pilarer og kjetting, benk, luke')], 'ark-4-ovenfra.jpg', 768)
