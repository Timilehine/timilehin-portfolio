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
- The project-brief form on the contact page posts to Formspree (form "Portfolio brief", endpoint set in the `FORMSPREE` constant in `source/D-Contact.dc.html`). Submissions are emailed to the account inbox and listed in the Formspree dashboard. If the constant is emptied, the form falls back to opening the visitor's email app.
- Call booking embeds Calendly (event `https://calendly.com/olaitantimilehine1/30min`, set in the `data-url` of `.ct-cly` in `source/D-Contact.dc.html`). The widget script loads only when the "Choose a time" panel is opened.
- To edit a page, change its `source/*.dc.html` file and rebuild. Do not edit `public/`.
