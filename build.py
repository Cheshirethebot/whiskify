#!/usr/bin/env python3
"""Build the Whiskify static site.

    python3 build.py            -> public/ with clean URLs (for the server)
    python3 build.py --preview  -> preview/ with links to index.html files (for file-by-file hosting)

Settings come from site.json (no hard-coded paths or hosts).
"""
import json, os, re, shutil, sys, datetime
from jinja2 import Environment, FileSystemLoader

ROOT = os.path.dirname(os.path.abspath(__file__))
PREVIEW = '--preview' in sys.argv
OUT = os.path.join(ROOT, 'preview' if PREVIEW else 'public')
cfg = json.load(open(os.path.join(ROOT, 'site.json')))
ingredients = json.load(open(os.path.join(ROOT, 'data/ingredients.json')))
recipes = json.load(open(os.path.join(ROOT, 'data/recipes.json')))
ING = {i['slug']: i for i in ingredients}
reviews = json.load(open(os.path.join(ROOT, 'data/reviews.json')))

CK = os.path.join(ROOT, 'site/assets/img/cocktails')
for r in recipes:
    r['photo'] = os.path.exists(os.path.join(CK, r['slug'] + '-800.webp'))
    r['ing_slugs'] = [s for s, _ in r['infusion']]
    r['ing_names'] = [ING[s]['short'] for s in r['ing_slugs']]
for i in ingredients:
    i['used'] = [r for r in recipes if i['slug'] in r['ing_slugs']]
flavors = []
for r in recipes:
    for f in r['flavors']:
        if f not in flavors: flavors.append(f)
order = ['fruity', 'oaky', 'nutty', 'spicy', 'citrus']
flavors.sort(key=lambda f: order.index(f) if f in order else 99)

def has_img(name):
    return os.path.exists(os.path.join(ROOT, 'site/assets/img', name + '-1400.webp'))

def svg_file(name):
    s = open(os.path.join(ROOT, 'site/assets/logo', name + '.svg')).read()
    return s.replace('<svg ', '<svg aria-hidden="true" focusable="false" ', 1)

GLASS = {
 'mug': '<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round" aria-hidden="true"><path d="M12 18h34v30a8 8 0 0 1-8 8H20a8 8 0 0 1-8-8z"/><path d="M46 24h4a6 6 0 0 1 0 12h-4"/><path d="M22 6c-2 3 2 5 0 8M30 6c-2 3 2 5 0 8M38 6c-2 3 2 5 0 8" stroke-linecap="round"/></svg>',
 'coupe': '<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round" aria-hidden="true"><path d="M8 12h48c0 14-11 22-24 22S8 26 8 12z"/><path d="M12 20h40"/><path d="M32 34v20M20 56h24" stroke-linecap="round"/><circle cx="44" cy="14" r="4"/></svg>',
 'rocks': '<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round" aria-hidden="true"><path d="M12 14h40l-4 40H16z"/><path d="M14.5 34h35"/><rect x="22" y="24" width="12" height="12" rx="2" transform="rotate(-12 28 30)"/><path d="M44 10c4 0 6 3 5 6" stroke-linecap="round"/></svg>',
 'highball': '<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round" aria-hidden="true"><path d="M18 8h28l-3 50H21z"/><path d="M19.5 26h25"/><circle cx="38" cy="16" r="7"/><path d="M38 9v14M31 16h14"/></svg>',
}

env = Environment(loader=FileSystemLoader(os.path.join(ROOT, 'templates')), autoescape=True)

def render(tpl, path, **ctx):
    depth = path.count('/')  # 'recipes/x/' -> 2
    prefix = '../' * depth
    def u(target):
        if target.startswith('http'): return target
        if PREVIEW and (target == '' or target.endswith('/')):
            target = target + 'index.html'
        return (prefix + target) or './'
    base = dict(site=cfg, u=u, has_img=has_img, svg=svg_file, glass=lambda g: GLASS.get(g, GLASS['rocks']),
                year=datetime.date.today().year, canonical='/' + path, section='',
                ingredients=ingredients, recipes=recipes, reviews=reviews, ing=ING, flavors=flavors)
    base.update(ctx)
    html = env.get_template(tpl).render(**base)
    html = re.sub(r'\n\s*\n', '\n', html)
    dest = os.path.join(OUT, path, 'index.html') if not path.endswith('.html') else os.path.join(OUT, path)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, 'w').write(html)

def main():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    shutil.copytree(os.path.join(ROOT, 'site/assets'), os.path.join(OUT, 'assets'))
    # favicon: monogram in copper on teal
    mono = open(os.path.join(ROOT, 'site/assets/logo/monogram.svg')).read()
    vb = re.search(r'viewBox="([^"]+)"', mono).group(1)
    inner = mono[mono.index('>') + 1: mono.rindex('</svg>')].replace('currentColor', '#ECE3D0')
    x, y, w, h = map(float, vb.split())
    open(os.path.join(OUT, 'assets/logo/favicon.svg'), 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"><circle cx="{x+w/2}" cy="{y+h/2}" r="{w/2}" fill="#0D4A43"/>{inner}</svg>')

    render('index.html', '', title='Whiskify — Whiskey Infusion Kit', section='home',
           description='Craft a whiskey that is distinctly yours: a decanter with a built-in infuser, 8 natural woods, fruits and spices, and infusion recipes.',
           featured=[r for r in recipes if r['in_guide']][:4])
    render('recipes.html', 'recipes/', title='Whiskey Infusion Recipes — Whiskify', section='recipes',
           description=f'{len(recipes)} whiskey infusion recipes for the Whiskify kit: grams, days and a cocktail for each. Filter by the jars you have left.')
    for r in recipes:
        related = sorted([x for x in recipes if x is not r],
                         key=lambda x: -len(set(x['ing_slugs']) & set(r['ing_slugs'])))[:3]
        url = cfg['url'] + '/recipes/' + r['slug'] + '/'
        schema = {
            "@context": "https://schema.org", "@type": "Recipe", "name": r['name'],
            "description": r['intro'], "recipeCategory": "Cocktail", "recipeCuisine": "American",
            "image": [cfg['url'] + '/assets/img/jar-' + r['ing_slugs'][0] + '.webp'],
            "author": {"@type": "Organization", "name": "Whiskify"},
            "prepTime": f"P{r['days'][0]}D", "totalTime": f"P{r['days'][1]}D",
            "recipeYield": "1 bottle (700 ml)",
            "keywords": ', '.join(['whiskey infusion'] + r['flavors']),
            "recipeIngredient": [f"{g} g {ING[s]['name'].lower()}" for s, g in r['infusion']] + ['700 ml whiskey'] + [f"{q} {w}" for q, w in r['serve']],
            "recipeInstructions": [{"@type": "HowToStep", "text": t} for t in
                ["Put " + ', '.join(f"{g} g {ING[s]['name'].lower()}" for s, g in r['infusion']) + " in the infuser and attach it to the bottle.",
                 "Fill the bottle with whiskey and close it.",
                 f"Infuse {r['days'][0]}-{r['days'][1]} days, tasting daily from day {r['days'][0]}. Remove the infuser when you like the taste."] + r['method']],
        }
        page_data = json.dumps({"slug": r['slug'], "name": r['name'], "days": r['days'], "url": url})
        render('recipe.html', f"recipes/{r['slug']}/", r=r, related=related, section='recipes',
               title=f"{r['name']} — Whiskey Infusion Recipe | Whiskify",
               description=f"{r['intro']} Infuse {r['days'][0]}–{r['days'][1]} days with " + ', '.join(ING[s]['short'].lower() for s in r['ing_slugs']) + '.',
               schema=json.dumps(schema).replace('</', '<\\/'), page_data=page_data.replace('</', '<\\/'))
    render('flavors.html', 'flavors/', title='The 8 Infusion Ingredients — Whiskify', section='flavors',
           description='Oak, cherry, peach and pecan wood, cherry stones, cinnamon, dried apple and orange peel: what each does to a whiskey and what it pairs with.')
    render('how.html', 'how-it-works/', title='How the Whiskey Infusion Kit Works — Whiskify', section='how',
           description='How to use the Whiskify infusion kit: fill the infuser, add whiskey, taste daily, remove when ready. Tips and FAQ.')
    render('about.html', 'about/', title='About Whiskify', section='about',
           description='Whiskify makes whiskey infusion kits: a decanter with a built-in infuser, eight natural ingredients and tested recipes.')
    render('contact.html', 'contact/', title='Contact Whiskify', section='contact',
           description='Questions about your Whiskify infusion kit, a recipe or an order? Send us a message.')
    render('404.html', '404.html', title='Page not found — Whiskify', description='Page not found.')

    if not PREVIEW:
        pages = ['', 'recipes/', 'flavors/', 'how-it-works/', 'about/', 'contact/'] + [f"recipes/{r['slug']}/" for r in recipes]
        today = datetime.date.today().isoformat()
        open(os.path.join(OUT, 'sitemap.xml'), 'w').write(
            '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
            ''.join(f'  <url><loc>{cfg["url"]}/{p}</loc><lastmod>{today}</lastmod></url>\n' for p in pages) + '</urlset>\n')
        robots = 'User-agent: *\nDisallow: /\n' if cfg.get('noindex') else f'User-agent: *\nAllow: /\nSitemap: {cfg["url"]}/sitemap.xml\n'
        open(os.path.join(OUT, 'robots.txt'), 'w').write(robots)
    print('built', OUT, sum(len(f) for _, _, f in os.walk(OUT)), 'files')

if __name__ == '__main__':
    main()
