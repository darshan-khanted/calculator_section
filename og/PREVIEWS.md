# Qwick Gig — social preview, built on the finalised Q

Two directions. Both are exactly 1200×630 and use only the finalised mark's colours:
blue `#5B6BF7`, pink `#FB2E7C`, ink `#1B1B1B`, paper `#EBE1CC`.

---

## Concept A — "the box that accepts anything"

![Concept A](og-type-anything.png)

The input field is the hero, caught mid-typing. Whoever sees this in a group chat
reads the text *inside the box* and instantly substitutes their own errand.
The chip row ends in `+ literally anything`, which proves "no categories"
without ever using the phrase.

- 1200×630 · 69,837 bytes
- Headline: **someone 2 streets away does it.**
- Footer: `no categories · no fixed rates · ₹0 commission`

---

## Concept B — "a gig just walked out of the Q"

![Concept B](og-walked-out.png)

The tail on your logo stops being decoration. A pink trail runs from the tail lobe
into a live gig ticket, so the mark becomes the mechanism the gig came through.

- 1200×630 · 88,791 bytes
- Ticket: *hold my spot at the sneaker drop till i reach* · ₹250 · sector 2, HSR
- Handwritten line: *a gig just walked out of the Q.*

---

## The logo, traced

The mark is a reusable `<symbol>` in [`final.html`](final.html) — solid blue bowl,
beige doorway cut through it, pink tail pushing out of the bottom right.
`verify-mark.py` pixel-probes the render to confirm the trace:

```
aperture / the doorway    paper   yes
blue bowl, left side      blue    yes
blue bowl, right side     blue    yes
blue bowl, top            blue    yes
ink outline, top edge     ink     yes
pink tail lobe            pink    yes
pink tail, upper sweep    pink    yes
outside the mark          paper   yes

blue 23.3%   pink 11.7%   ink 13.3%   paper 50.0%
```

## Layout checks

`render-final.py` renders and validates both frames:

```
=== og-type-anything.png ===   1200x630   69,837 bytes
  overflow: none    overlaps: none    text clip: none
=== og-walked-out.png ===      1200x630   88,791 bytes
  overflow: none    overlaps: none    text clip: none
glyph probe: clean        (₹ and · confirmed present, no tofu boxes)
```

## Caveat

Built for the 1.91:1 ratio used by WhatsApp, LinkedIn, Slack and X. In a square
crop the outer edges clip. A 1:1 companion can be produced if needed.

## Nothing is live yet

The live site and the existing `meta-tags.html` are untouched. Once a direction is
picked, the image ships as `og.png` and only the alt text needs updating.
