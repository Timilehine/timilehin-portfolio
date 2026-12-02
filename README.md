# Timilehin Olaitan — portfolio (Version D)

Static site: 16 pages (home, works, about, services, contact, 11 project pages). No framework, no runtime dependencies.

## Structure
- `source/` — the Version D design pages (`*.dc.html`) and all images (`source/assets`, mapped by `source/assets.json`)
- `tools/build.py` — converts the pages into clean static HTML in `public/` (clean URLs, SEO meta, sitemap, robots, 404)
- `site.config.json` — set `siteUrl` to the final domain (used for canonical URLs, social previews, sitemap)
- `static/` — favicon and 404 page
- `vercel.json` — Vercel build + cache/security headers

## Develop
```
python3 tools/build.py
python3 -m http.server 8000 -d public
```

## Deploy on Vercel
1. Push this repo to GitHub.
2. Vercel → Add New Project → import the repo. Framework preset: **Other**. Build command and output directory are read from `vercel.json` (`python3 tools/build.py` → `public`).
3. After the first deploy, edit `siteUrl` in `site.config.json` to the real domain and push again.

## Notes
- Contact form and call booking open the visitor's email app (`mailto:`). To receive submissions directly, connect a form service (e.g. Formspree) in `source/D-Contact.dc.html`.
- To edit a page, change its `source/*.dc.html` file and rebuild. Do not edit `public/`.
