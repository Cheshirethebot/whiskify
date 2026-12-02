"""Import OpenArt downloads into site images.

    python3 tools/import_openart.py <folder with downloaded images> <map.json: filename -> name>
Cocktails (recipe slugs) -> site/assets/img/cocktails/<slug>-{480,800}.webp
Lifestyle (life-*)       -> site/assets/img/<name>-{800,1400}.webp
"""
import json, os, sys
from PIL import Image
src, mp = sys.argv[1], json.load(open(sys.argv[2]))
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for fn, name in mp.items():
    im = Image.open(os.path.join(src, fn)).convert('RGB')
    if name.startswith('life-'):
        out, widths = os.path.join(root, 'site/assets/img'), [800, 1400]
    else:
        out, widths = os.path.join(root, 'site/assets/img/cocktails'), [480, 800]
    os.makedirs(out, exist_ok=True)
    for w in widths:
        r = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS) if im.width > w else im
        r.save(os.path.join(out, f'{name}-{w}.webp'), 'WEBP', quality=78, method=6)
    print(name, im.size)
