# thewhiskify.com — static site

Build: `pip install jinja2` then `python3 build.py` (output in `public/`, clean URLs, sitemap, robots).
`python3 build.py --preview` makes `preview/` with explicit index.html links for file-by-file hosting.

- Settings: `site.json` (site URL, Amazon link, noindex switch).
- Content: `data/recipes.json`, `data/ingredients.json`. Add a recipe = add one object, rebuild.
- Templates: `templates/` (Jinja2). Styles/scripts: `site/assets/`.
- Design rules: `DESIGN.md` (from the brand book logobook.pdf).
- Images: `tools/make_images.py` crops Drive listing photos (put them in `src_img/`) into `site/assets/img/`.
- Fonts self-hosted from npm @fontsource (Playfair Display SC, Jost).

Hosting plan: same as thekiwiboxx.com — GitHub repo, the VPS pulls `public/`, Caddy serves it. Keep `noindex: true` until launch.
