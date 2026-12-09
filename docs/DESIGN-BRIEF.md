# Home page design brief (development only, not deployed)

Scope: `index.html` (Persuade). The app (`src/app.source.html`) and legal pages share the tokens.

## Direction contract

**THESIS.** A clean, product-led SaaS page played straight at Stripe/Linear craft. The product UI is the hero and the proof. It refuses the cream background with a split hero, eyebrow labels, and rows of identical icon cards.

**OWN-WORLD.** White and `#f6f7f9` bands; ink `#0b0d12`; hairlines `#e6e8eb`. Black primary buttons. Colour carries meaning only: green `#16794c` = matched or passed, red `#c2321f` = missing or `[ADD METRIC]`, pale yellow `#fff1a6` = keyword highlight on the resume. Geist (text), Geist Mono (scores, counts). Radius 10/14/16; layered soft shadows; lucide-style 1.75px icons.

**STORY.** The visitor understands that software reads resumes first, sees the product score and fix a real-looking resume without inventing anything, then starts with a job posting.

**FIRST VIEWPORT.** Nav. Centred two-line headline at 64–72px, a one-paragraph subhead, two CTAs (Tailor my resume / Check my ATS score) with a small trust line below. Under them, a wide product frame that replicates the app (Build tab active): left, job match panel (score 78, keyword rows, truth check); right, the resume sheet in the Professional template. The frame's top edge is visible above the fold.

**FORM.** Canon (the user picked the clean standard SaaS direction from four previews). `seed: none (pinned)` — "D. Clean standard SaaS"; benchmarks: Stripe and Linear (chosen for the user).

**SIGNATURE.** On load, keyword rows resolve to matched in sequence, the score counts to 78 (tabular numerals), highlights sweep across the resume and the `[ADD METRIC]` underline draws. The final state is the default with no JS or with reduced motion. Second interaction: the How it works tabs swap a product panel (200ms crossfade with a slight blur).

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
