# SkyDeal Finder

Flight comparison affiliate site. Live at https://maliknasir851-bot.github.io/skydeal-finder/

## How it works
- `build.py` holds all routes (`ROUTES`) and travel guides (`GUIDES`) and generates every page, the sitemap and robots.txt into `site/`.
- Every push to `main` rebuilds and redeploys the site automatically (GitHub Actions → GitHub Pages).

## Settings
Edit `assets/config.js`:
- `marker`: your Travelpayouts partner ID (required to earn commission)
- `widgetSrc`: optional Travelpayouts price-calendar widget script URL

## Adding content
- New route: add a line to `ROUTES` (and the airport to `AIRPORTS` if new).
- New guide: add an entry to `GUIDES` with slug, title, desc, body (HTML) and faq.
