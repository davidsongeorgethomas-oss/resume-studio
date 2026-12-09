# Changelog

## 1.1.1 (2026-12-09)

### Operations
- `scripts/smoke.sh`: checks that every page returns 200, that private files return 404, that the live title matches the local `index.html`, that `/api/ask` answers, and that other origins are refused.
- `scripts/deploy.sh` now stops when a Vercel deploy fails and runs the smoke test afterwards, because a failed deploy leaves the old version live and looks fine.
- Docs: README design section and deploy rules, ARCHITECTURE updated for the new home page, OPERATIONS troubleshooting rows and an incident log.

## 1.1.0 (2026-12-08)

### Redesign
- New clean, product-led design at Stripe/Linear craft, chosen by the owner from four previewed directions.
- Geist and Geist Mono replace Schibsted Grotesk and Inter across the home page, app, legal pages and share image.
- Colour carries meaning only: ink primary buttons, green = matched, red = missing, yellow = keyword highlight on resumes.
- The hero is a faithful replica of the app: keywords resolve, the score counts to 78 and highlights sweep once on view. The finished state is the default.
- "How it works" is an accessible tablist that swaps product panels; the truth rule is shown as a before/after diff; features are a two-column spec list.
- Removed eyebrow labels, hard offset shadows, one-sided border bars, glyph icons and icon-card grids. Selection, caret, focus and scrollbar are themed.
- New `og.png`. Added `DESIGN.md` (tokens and rules) and `docs/DESIGN-BRIEF.md`.

### Fixes
- `npm run build` renamed to `build:app` so Vercel doesn't try to run the excluded build script.

## 1.0.0 (2026-12-08)

First public release at https://getresumestudio.com.

### App
- Four-step flow: Job decoder → Resume review → Build → Practice.
- Job decoder: a recruiter table of must-haves, hiring goals, ATS keywords, standout traits, knockouts and red flags. Pasting a link alone shows copy-and-paste instructions.
- Review: an instant local ATS score, an ATS parse test, keyword hits and misses, and a full AI review with rewrites and interview risks.
- Fix & tailor: a rewrite using the candidate's facts only, with `[ADD METRIC]` placeholders and follow-up questions.
- Interview-style builder with live coverage.
- Strict truth rule, enforced by prompts, a local truth check that highlights untraceable numbers and names, and an export gate.
- Templates: Professional (Times, default), Modern sans, Classic serif.
- Exports: text-based PDF (jsPDF), DOCX (JSZip), TXT, Copy; download buttons on every step.
- LinkedIn kit, mock interviews with scoring, and up to 15 saved versions.
- Runs both as a claude.ai artifact (the viewer's Claude) and on the website (`/api/ask`).

### Website
- Light "recruiter's desk" design: manila, highlighter yellow and red pen.
- Home page with how it works, template previews, features, the truth rule, an ATS explainer and FAQ.
- Privacy policy and terms, a 1200×630 share image, SEO and Open Graph tags, JSON-LD.
- Security headers; `www` and the old Vercel address redirect to the apex domain.

### Server
- `api/ask.js`: origin lock, per-IP rate limit, 60,000-character cap, fixed resume-only system prompt, Claude Opus 5.5 with server-side refusal fallback, and logged errors.
