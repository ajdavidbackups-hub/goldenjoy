# GOLDENJOY SOLUTIONS website

Bilingual static site: Chinese at `/`, English at `/en/`.

## Edit
- All text (both languages): `src/content.py`
- Styles: `src/assets/css/style.css`
- Behaviour (menu, animations, enquiry form): `src/assets/js/main.js`
- Images: `src/assets/images/`

## Build
```
python3 src/build.py
```
Writes the finished site to `public/` (10 pages, plus sitemap.xml and robots.txt).

## Preview
```
cd public && python3 -m http.server 8765
```
Then open http://localhost:8765

## Deploy (Cloudflare Pages)
Upload the `public/` folder to the existing `goldenjoy-solutions` Pages project, or:
```
npx wrangler pages deploy public --project-name goldenjoy-solutions
```
If the domain changes, update `SITE_URL` in `src/build.py` and rebuild.
