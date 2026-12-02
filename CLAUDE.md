# thewhiskify.com — rules for Claude

- Static site. Source: data/, templates/, site/assets/, build.py, site.json. Output: public/ (committed; the server publishes only public/).
- Build: `python3 build.py` before every commit. Never hand-edit public/.
- Design rules: DESIGN.md (brand book: cream #ECE3D0, teal #0D4A43, copper #B47251, Playfair Display SC + Jost).
- Amazon link: https://www.amazon.com/dp/B0F24F17YC (B0DJH3H5R5 is dead). Set in site.json.
- Contact form posts to n8n workflow "Whiskify - website contact form" (webhook /webhook/whiskify/contact), CORS limited to thewhiskify.com.
- Reviews: data/reviews.json only from Amazon review insights or customers who consented. Never use reviews from paid/rebated review programmes.
- Hosting: old VPS (Windows) scheduled task whiskify-site-pull mirrors public/ to C:\apps\whiskify\site every 2 min; Caddy region "# BEGIN whiskify". Canonical host www.thewhiskify.com.
- Push to main = live within ~2 minutes.
