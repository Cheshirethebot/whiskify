# Whiskify web design system

Source: brand book "logobook" (Drive > 4. Whiskify Infusion Kit > Design > brand book), packaging and Amazon images. This file is the single reference for the site; change values here first, then in `site/assets/css/site.css`.

## Personality
Warm, crafted, a little theatrical. Deco label ornaments, wood, copper and glass. A bar shelf at night, not a tech product. Confident and short in copy.

## Colour
| Token | Hex | Role |
| --- | --- | --- |
| `--teal-900` | #0A3833 | Deepest background (footer, photo frames) |
| `--teal` | #0D4A43 | Brand teal. Main dark canvas, headings on cream |
| `--teal-700` | #155E55 | Hover, raised panels on teal |
| `--cream` | #ECE3D0 | Brand cream. Reading surface, text on teal |
| `--cream-100` | #F6F1E6 | Lightest surface (cards on cream) |
| `--copper` | #B47251 | Brand copper. Buttons, accents, the W mark, rules |
| `--copper-700` | #8E5538 | Copper text on cream (passes AA for body text) |
| `--ink` | #1E2422 | Body text on cream |
| `--ink-soft` | #4A524F | Secondary text on cream |

Rules
- Teal and cream carry the page; copper is the accent (at most one copper button per view).
- Copper #B47251 on cream is for large text and graphics only (3.0:1); use `--copper-700` for small copper text.
- Cream on teal: 9.6:1. Ink on cream: 12:1.
- The light orange #F49B66 from the old site is retired.

## Type
| Role | Font | Notes |
| --- | --- | --- |
| Display / headings | Playfair Display SC 400/700 | Brand logo font. Letter-spacing +0.02em. Never below 18 px. |
| Body / UI | Jost (variable 300-700) | Brand description font. 17-18 px body, line-height 1.6. |
| Packaging accent | none on web for now | Six Caps stays on packaging and Amazon images only. |

Scale (fluid): h1 clamp(2.4rem, 6vw, 4.6rem) · h2 clamp(1.8rem, 3.6vw, 2.8rem) · h3 1.35rem · body 1.0625rem · small 0.875rem. Labels: Jost 600, uppercase, letter-spacing 0.14em, 0.75rem.

Fonts are self-hosted (`site/assets/fonts`), no third-party font requests.

## Logo
Files in `site/assets/logo` (vectors traced from the logobook, colour = currentColor):
- `wordmark.svg` WHISKIFY
- `lockup.svg` monogram + WHISKIFY + "infusion kit" (stacked)
- `monogram-kit.svg` monogram + "infusion kit"
- `monogram.svg` W in double ring (favicon, header on small screens)
- `badge.svg` circular WHISKIFY badge (footer, stamps)

Clear space at least the size of the monogram. Logo colours: teal on cream, cream on teal, cream on copper. Never on photos without a solid panel.

## Shape, space, depth
- Spacing scale 4 / 8 / 12 / 16 / 24 / 32 / 48 / 72 / 112 px. Section padding 72-112 px desktop, 48 px phone.
- Max text width 68ch; page width 1200 px.
- Radius: 4 px on buttons and inputs, 10 px on cards, full circle for ingredient jars. Deco frames use a double 1 px rule (copper) with 6 px gap, like the box labels.
- Shadow: only on cards over photos: 0 10px 30px rgba(10,56,51,.25).
- Ornament: the arrow rule from the logo lockup (`.rule`) as section divider.

## Components
- Button primary: copper fill, cream text, Jost 600 uppercase. Hover: copper-700.
- Button secondary: 1 px cream (on teal) or teal (on cream) outline.
- Chip (filters): pill, 1 px outline; selected = filled teal (on cream).
- Recipe card: cream-100 card, jar thumbnails of its ingredients, name in Playfair SC, days + flavour tags.
- Ingredient jar: real jar photo cut to a circle, name below.
- Infusion card: ingredient grams, day range, start date → tasting and ready dates, calendar reminder, bottle-tag text.

## Imagery
Own product photography only (Drive: Listing Images, A+). Dark, warm, low-key. Crop out baked-in Amazon headlines. No stock cut-outs. People shots only from the owner's licensed shoots.

## Motion
Short fades and 150 ms colour transitions. Respect prefers-reduced-motion.
