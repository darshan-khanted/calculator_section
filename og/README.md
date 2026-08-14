# Qwick Gig — social preview kit

Six ready-to-ship OG images (1200×630) plus the meta tags that make them appear.

## Files

| File | Concept |
|---|---|
| `og-task-card.png` | A real task card from the board — shows the product, not a slogan |
| `og-group-chat.png` | Chat bubbles — the preview looks native inside the chat it's shared in |
| `og-big-type.png` | Bold typographic statement from the hero |
| `og-receipt.png` | The receipt motif, sells the ₹0 commission |
| `og-upi.png` | UPI credits landing — earnings made concrete |
| `og-waitlist.png` | Waitlist counter — social proof / FOMO |
| `meta-tags.html` | The `<head>` block to paste in |
| `favicon.svg` | Logo mark as a favicon |
| `designs.html` | Source. Edit and re-render if you want changes |
| `render.py` | Renders `designs.html` → PNGs at exactly 1200×630 |

## Install

1. Pick one PNG, rename it `og.png`, drop it at your web root so it resolves at
   `https://qwickgig.com/og.png`
2. Also drop `favicon.svg` at the web root
3. Paste `meta-tags.html` into your `<head>`
4. Deploy
5. Force a re-scrape (scrapers cache hard):
   - Facebook / WhatsApp → https://developers.facebook.com/tools/debug/
   - Twitter / X → https://cards-dev.twitter.com/validator
   - LinkedIn → https://www.linkedin.com/post-inspector/

WhatsApp reads Facebook's cache, so clearing FB clears WhatsApp.

## Three things that silently break OG previews

1. **Relative image paths.** `og:image` must be absolute (`https://…`). Crawlers
   do not resolve `/og.png`.
2. **Auth or redirects on the image.** Test the image URL in incognito.
3. **Stale cache.** If you deployed once with a broken tag, the platform cached
   the failure. You must manually re-scrape.

## Verified

- All six are exactly 1200×630
- All under 82 KB (WhatsApp gets unreliable past ~300 KB)
- All survive a centre-square crop, which is how WhatsApp list view and some
  Slack/iMessage renderings display them

## Re-rendering after edits

```bash
pip install playwright && python3 -m playwright install chromium
python3 render.py
```

Requires an emoji font for the 💀 in the group-chat design:
`dnf install -y google-noto-emoji-color-fonts` (or the Debian/Ubuntu equivalent).
