# Promotional Launch Posters (`3:4` Vertical · Dark & Light · 中文 & English)

All four `1800×2400` (`3:4` portrait Retina) promotional posters are generated deterministically from **[`promo-config.json`](promo-config.json)** via **[`../../scripts/build_promo_card.py`](../../scripts/build_promo_card.py)**:

| Variant | Language | Theme | Output File |
|---|---|---|---|
| Chinese · Dark | `zh-CN` | Dark (`#070e1e`) | [`promo-zh-dark.png`](promo-zh-dark.png) |
| Chinese · Light | `zh-CN` | White (`#ffffff`) | [`promo-zh-light.png`](promo-zh-light.png) |
| English · Dark | `en` | Dark (`#070e1e`) | [`promo-en-dark.png`](promo-en-dark.png) |
| English · Light | `en` | White (`#ffffff`) | [`promo-en-light.png`](promo-en-light.png) |

## How to Customize or Reuse

1. **Edit text, version, project cards, or numbers directly in [`promo-config.json`](promo-config.json)** — no Python changes required.
2. **Regenerate all four `1800×2400` PNGs** (uses `weasyprint + pdftoppm` if installed, or automatically falls back to headless Google Chrome/Chromium with zero third-party Python packages):

```bash
# Regenerate all 4 posters (zh/en × dark/light)
python3 scripts/build_promo_card.py

# Quick version bump override (e.g. v0.3.0) without editing JSON
python3 scripts/build_promo_card.py --set-version v0.3.0

# Render a single variant or export standalone HTML files to tweak live in Chrome DevTools
python3 scripts/build_promo_card.py --lang zh --theme light --export-html
```
