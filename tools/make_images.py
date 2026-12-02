"""Crop and resize source photos into web images (webp + jpg fallback)."""
from PIL import Image
import os, sys
SRC = 'src_img'; OUT = 'site/assets/img'
os.makedirs(OUT, exist_ok=True)
S = 1.5528  # display -> original scale for 3000px listing images

def save(im, name, widths):
    for w in widths:
        r = im if im.width <= w else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        (r if r.mode=='RGBA' else r.convert('RGB')).save(f'{OUT}/{name}-{w}.webp', 'WEBP', quality=80, method=6)
    print(name, im.size)

def crop(path, box):
    return Image.open(f'{SRC}/{path}').crop(tuple(round(v) for v in box))

# hero: infuser spilling chips + recipe cards (text-free top part of 'craft')
save(crop('craft.jpg', (0, 0, 3000, 2250)), 'hero-craft', [800, 1400, 2200])
# bottle + infuser, without the headline
save(crop('infuser.jpg', (0, 1000, 3000, 3000)), 'infuser', [800, 1400, 2000])
# open box on white
save(crop('box-open.jpg', (0, 0, 3000, 3000)), 'box-open', [600, 1000, 1600])
# flat lay right half: bottle + funnel + infuser (no labels crop)
# ingredient jars from the flat lay
jars = {
 'cherry-wood': (928, 233), 'cherry-stones': (1325, 233),
 'cinnamon': (928, 553), 'oak': (1325, 553),
 'dried-apple': (928, 932), 'orange-peel': (1325, 932),
 'peach-wood': (928, 1263), 'pecan-wood': (1325, 1263),
}
half = 92
for k, (x, y) in jars.items():
    im = crop('flatlay.jpg', ((x-half)*S, (y-half)*S, (x+half)*S, (y+half)*S)).convert('RGBA')
    im = im.resize((280, 280), Image.LANCZOS); n = 280; m = Image.new('L', (n*4, n*4), 0)
    from PIL import ImageDraw
    ImageDraw.Draw(m).ellipse((n*4*0.07, n*4*0.05, n*4*0.93, n*4*0.91), fill=255)
    im.putalpha(m.resize((n, n), Image.LANCZOS))
    im.save(f'{OUT}/jar-{k}.webp', 'WEBP', quality=82, method=6); print(k)
# bottle with hang tag from the A+ strip (bottom panel)
save(crop('aplus.jpg', (500, 1800, 970, 2400)), 'hangtag', [470])
