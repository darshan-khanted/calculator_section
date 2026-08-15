# Qwick Gig — Canva editable template kit

The `#XXX` wall is anonymised waitlist positions. Everyone's number is hidden except
the promise in the middle. That's the whole idea, so the pattern is the one thing you
should never retype by hand — it's ~200 text tokens per canvas.

**So the pattern ships as a flat background image, and only the words stay editable.**

---

## What it looks like

### Link preview / OG · 1200×630
![OG](previews/example-og-1200x630.png)

### Instagram post · 1080×1080
![IG post](previews/example-instagram-post-1080x1080.png)

### Instagram story · 1080×1920
![IG story](previews/example-instagram-story-1080x1920.png)

### X post · 1600×900
![X post](previews/example-x-post-1600x900.png)

---

## Route A — import the PDF (fastest, ~2 minutes)

Canva keeps text editable when you import a PDF. Each file lands as **one background
image + three text layers**, which is exactly what you want.

1. In Canva: **Create a design → Import file** (or Projects → Add new → Upload).
2. Upload from `canva-pdf/`:
   - `og-1200x630.pdf` — WhatsApp / X / LinkedIn / Slack link previews
   - `instagram-post-1080x1080.pdf`
   - `instagram-story-1080x1920.pdf`
   - `x-post-1600x900.pdf`
3. Click the headline and type over it. The lime bar is its own shape — stretch it to
   match your new line length.
4. **Install Archivo Black first** or Canva will substitute a different font.
   Search fonts for "Archivo Black" — it's available on free accounts.

Verified on every PDF: page size correct, all four text strings import as **live text**,
and zero `#XXX` tokens leak in as text (the pattern is a single embedded image).

> One caveat I can't test from here: Canva occasionally converts text to outlines on
> import depending on account type. If your headline won't edit, use Route B — it takes
> five minutes and you own every layer.

---

## Route B — build it yourself (full control)

### 1 · Canvas
Custom size, in pixels — `1200 × 630`, `1080 × 1080`, `1080 × 1920`, or `1600 × 900`.

### 2 · Background
Upload the matching file from `backgrounds/`:

| File | Use |
|---|---|
| `pattern-pink-<size>.png` | done — pink and pattern already baked in |
| `pattern-alpha-<size>.png` | pattern only, transparent — for recolouring |

For a different base colour: drop a rectangle in your colour, then lay the
`pattern-alpha` PNG on top at 100% opacity. The tokens are black at 13%, so they
darken whatever sits behind them and stay legible on any brand colour.

Stretch the image edge to edge. It's built to bleed — tokens are deliberately
sliced off all four sides. Never letterbox it.

### 3 · Colours

| Role | Hex |
|---|---|
| Pink base | `#FB2E7C` |
| Lime highlighter | `#D4FF3D` |
| Ink (headline, outlines) | `#000000` |
| Blue (logo bowl only) | `#5B6BF7` |
| Pattern tokens | black @ 13% opacity |

Add these once under **Brand kit → Colours** so you stop eyedropping them.

### 4 · Type

| Element | Font | Canva fallback |
|---|---|---|
| Headline | **Archivo Black** | Anton, Montserrat ExtraBold |
| URL + pattern | **JetBrains Mono Bold** | Space Mono, Roboto Mono, IBM Plex Mono |
| Wordmark | **Archivo Black** | — |

Exact numbers per canvas:

| Size | Headline px | Letter-spacing | Side margin | Footer margin | Wordmark px | URL px |
|---|---|---|---|---|---|---|
| 1200×630 | 94 | −3.3 | 72 | 54 | 21 | 15 |
| 1080×1080 | 86 | −3.0 | 65 | 49 | 19 | 14 |
| 1080×1920 | 96 | −3.4 | 65 | 49 | 22 | 15 |
| 1600×900 | 124 | −4.3 | 96 | 72 | 28 | 20 |

Headline is **lowercase**, line-height `0.98`, left-aligned, vertically centred.
Lowercase is not a typo — it's the voice. Never sentence-case it.

### 5 · The lime highlighter
Canva has no text-highlight, so fake it:

1. **Elements → Squares** → plain rectangle, no rounded corners, fill `#D4FF3D`.
2. Size it to the second line: roughly line height × 0.9 tall, and ~14px wider than
   the text on each side.
3. Right-click → **Send backward** until it sits behind the text.
4. Group the rectangle with the text so they move together.

Hard edges only. Rounded corners kill it.

### 6 · Footer
- Bottom-left: `logo/lockup-black.png` — transparent, use as-is.
  On dark backgrounds use `logo/lockup-white.png`.
- Bottom-right: `QWICKGIG.COM`, mono bold, uppercase, letter-spacing `0.22em`,
  black at 62% opacity.

---

## Headlines that fit this layout

Two lines, second line highlighted. Keep line two short — it carries the lime bar.

| Line 1 | Line 2 (highlight) |
|---|---|
| the list closes | when we open. |
| your pin code | is filling up. |
| we're not live yet. | you still are. |
| 400 people ahead | of your errand. |
| everyone here | needed a hand. |
| post it. | someone's free. |
| the waitlist is | almost the point. |
| your number | stays hidden. |
| bengaluru first. | then your street. |
| no categories. | no gatekeeping. |
| we take | zero. |
| built for | the group chat. |

Swap the number in `400 people ahead` for your real count. Real numbers beat clever
copy — and it matches the `#XXX` redaction idea already on the canvas.

---

## Files

```
canva/
├── canva-pdf/          <- import these into Canva
├── backgrounds/        pattern-pink-*.png · pattern-alpha-*.png
├── previews/           example-*.png (reference only)
├── logo/               mark.png · mark.svg · lockup-black.png · lockup-white.png
├── src/                the HTML each asset was rendered from
├── make-canva-kit.py   regenerate everything
└── verify-kit.py       check sizes, transparency, live PDF text
```

## Regenerating

Change the headline or add a size in `make-canva-kit.py` (`SIZES`, `HEADLINE`), then:

```bash
cd canva && python3 make-canva-kit.py && python3 verify-kit.py
```

The pattern is seeded (`seed=7`) so it regenerates identically every time. Change the
seed for a different scatter.

## Verification output

```
og-1200x630            pattern-pink ok · pattern-alpha ok · example ok · pdf ok
instagram-post         pattern-pink ok · pattern-alpha ok · example ok · pdf ok
instagram-story        pattern-pink ok · pattern-alpha ok · example ok · pdf ok
x-post-1600x900        pattern-pink ok · pattern-alpha ok · example ok · pdf ok
logo: mark.png · lockup-black.png · lockup-white.png all transparent
KIT: all checks passed
```
