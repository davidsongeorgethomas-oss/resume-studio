# Resume Studio design system

Clean, product-led and light, at the craft level of Stripe and Linear. The product UI is the illustration. Colour only carries meaning.

## Tokens

| Token | Value | Use |
|---|---|---|
| `--bg` | `#ffffff` | Page |
| `--bg2` | `#f6f7f9` | Alternate bands, app ground, panels |
| `--ink` | `#0b0d12` | Text, primary buttons, selected states |
| `--ink2` | `#3c4049` | Secondary text |
| `--mut` | `#6b717c` | Muted text, labels (4.6:1 on white) |
| `--line` / `--line2` | `#e6e8eb` / `#eff1f3` | Borders, hairlines |
| `--ok` / `--okbg` | `#16794c` / `#e9f6ef` | Matched, passed, truth check OK |
| `--bad` / `--badbg` | `#c2321f` / `#fdeeec` | Missing, `[ADD METRIC]`, removed lines |
| `--hl` | `#fff1a6` | Keyword highlight on resume sheets only |
| Radius | 10 / 14 / 18px | Buttons and inputs / cards / frames |
| `--sh1` | `0 1px 2px rgba(15,23,42,.06), 0 1px 1px rgba(15,23,42,.04)` | Resting controls |
| `--sh2` | layered 1px / 12–32px / 40–80px soft shadows | Product frames, panels |
| `--ease-out` | `cubic-bezier(.23,1,.32,1)` | All UI motion |

## Type
- **Geist** 400–700 for everything. Headings are weight 600, tracking -0.035 to -0.045em, line-height 1.0–1.05; h1 runs 42–76px (clamp), h2 32–48px.
- **Geist Mono** with tabular numerals for scores, counts and step numbers only.
- Resume sheets use the templates' own faces (Times New Roman, Arial, Georgia).

## Components
- **Buttons:** primary is ink with an inset highlight; secondary is white with a hairline and `--sh1`. Both are 46px tall (36px in the nav), press to `scale(.97)` in 160ms, and change on hover only on devices with a fine pointer.
- **Product frame:** a white panel with an 18px radius, `--sh2`, a 52px tab bar with numbered steps, and a job panel beside a resume sheet.
- **Keyword row:** a status dot (filled green check = matched; dashed ring = to confirm) with a right-aligned status label.
- **Diff block:** − removed line (red tint), + added line (green tint), ⊘ "won't write" line.
- **Spec list:** two columns, hairline rows, a 20px icon, title and description. It replaces card grids.
- **Tabs:** vertical tablist (WAI-ARIA, arrow keys); panels crossfade in 220ms with a 3px blur.
- **Icons:** inline SVG symbols in the Lucide style, 1.75px stroke, no emoji or glyph icons.

## Motion
One authored moment: the hero demo resolves keywords, counts the score to 78 and sweeps the highlights once, when it comes into view. The finished state is the default (no JS or reduced motion). Everything else is state feedback under 300ms. `prefers-reduced-motion` removes all transitions.

## Rules
No eyebrow labels above headings, no hard offset shadows, no one-sided border bars, no gradient text, no same-size icon-card grids. Selection, caret, focus ring and scrollbar are themed from the palette.
