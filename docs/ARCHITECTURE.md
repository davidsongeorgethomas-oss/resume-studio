# Architecture

## Overview

Resume Studio is a static website plus one serverless function.

| Piece | File | Runs where |
|---|---|---|
| Home page | `index.html` | Browser (static) |
| App | `app.html` (built from `src/app.source.html`) | Browser (static) |
| Legal | `privacy.html`, `terms.html` | Browser (static) |
| AI proxy | `api/ask.js` | Vercel Node.js function |
| Model | Claude Opus 5.5 (`claude-opus-5-5`) | Anthropic API |

No framework, no build step beyond a string-replacement script, no database. Plain HTML/CSS/JS is deliberate: it loads fast, is easy to host anywhere, and the same app file also runs as a claude.ai artifact.

## The app file (`src/app.source.html`)

One self-contained HTML document (≈480 lines). Its script is wrapped in a block `{ … }` and organised in sections:

| Section | Responsibility |
|---|---|
| Helpers | `$`, `esc` (HTML escaping), `toast`, `LS` (localStorage with try/catch), `busy` (button spinner wrapper) |
| Claude | `HOSTED` detection, `ask(prompt, tier)`, `parseJSON`; shared prompt blocks `TRUTH`, `RULES`, `SCHEMA`, `job()`, `source()` |
| Truth guard | `corpus()`, `refreshNums()`, `mk()` (marks placeholders and untraceable numbers), `guard()`, `renderGuard()` |
| File reading | `load()` (lazy CDN script loader), `readFile()` for PDF (pdf.js 3.11.174), DOCX (mammoth 1.6.0), TXT/MD |
| ATS engine | `localKw()`, `keywords()`, `has()`, `ats()`, `bar()` |
| Step 1: job | `linkHelp()` (link-only paste handling), `renderDecode()`, Decode button |
| Resume model | `resumeText()`, `renderPaper()` (templates, contenteditable fields), `renderLive()` |
| Step 2: review | `parseTest()`, `quick()`, `renderReview()`, Review, `tailor()` |
| Step 3: build | Interviewer `turn()`, polish, LinkedIn kit, versions, reset |
| Exports | `gate()` (truth gate), PDF (jsPDF 2.5.1), DOCX (JSZip 3.10.1), TXT, Copy |
| Practice | question and feedback |
| Tabs | hash routing `#job`, `#review`, `#build`, `#practice` |

### Two runtime modes

```js
const HOSTED = !window.claude && !/claudeusercontent\.com$|claude\.ai$/.test(location.hostname);
```

- **Hosted (the website):** `ask()` POSTs `{prompt, tier}` to `/api/ask`, then parses the JSON text. Downloads use a normal `<a download>`. The light theme is forced (`data-theme=light`).
- **Artifact (claude.ai):** `ask()` uses `window.claude.use('sample').json(prompt, {modelTier: tier})` (the viewer's own Claude). Downloads go through `window.claude.use('downloads')`.

Tiers map to effort on the server: `quick → low`, `default → medium`, `complex → high`.

## Data model

State is kept in `localStorage` (key prefix `rs2.`):

```js
rs2.state = {
  jd:      "raw job posting text (may include a URL and page clutter)",
  decode:  { title, company, location, workMode, seniority, summary, mustHave[], niceToHave[],
             responsibilities[], hiringGoals[], keywords[], traits[], knockouts[], redFlags[] },
  src:     "the candidate's original resume text (source of truth for facts)",
  resume:  { name, email, phone, location, links[], headline, summary,
             skills:[{group, items[]}],
             experience:[{title, company, location, start, end, bullets[]}],
             projects:[{name, detail, bullets[]}],
             education:[{degree, school, location, end, detail}],
             certifications[] },
  chat:    [{ r: "ai" | "me" | "sys", t: "text" }],
  cov:     0-100,            // interview coverage
  edits:   "text the user typed into the sheet or confirmed as true (counts as source)",
  review:  { ...last full review JSON }
}
rs2.versions = [{ label, state }]     // max 15
rs2.pchat    = [{ r, t, q? }]         // practice chat, max 60
rs2.tpl2     = "t-cyber" | "" | "t-serif"
```

## ATS engine (local, no AI)

`ats(text)` returns a 0–100 score and its parts.

- **Keywords:** the decoded job's `keywords[]`, or a local extractor (word and bigram frequency minus stop words) when there's no decode yet. A keyword counts as matched if any `/`, `or` or bracket variant appears in the text.
- **Impact:** bullets containing a real number (not `[ADD METRIC]`) ÷ all bullets, scaled so 60% earns full marks.
- **Format:** 11 checks: email, phone, LinkedIn URL, Experience, Education, Skills and Summary headings, dates on roles, fewer than 2 first-person pronouns, no weak openers ("responsible for", "helped", …), and 350–900 words.
- **Verbs:** the share of bullets without weak openers.
- **Score:** `keywords×0.45 + impact×0.20 + format×0.25 + verbs×0.10`. Without a job: `impact×0.4 + format×0.4 + verbs×0.2`.

**Parse test** (`parseTest`): shows what a parser would pull out: name (first line), email, phone, LinkedIn, section headings found, date ranges and page count, plus a warning when under 400 characters were extracted (a sign of a scanned or image PDF).

## Truth check (local, no AI)

1. `corpus()` = original resume text + every user chat message + manual edits + facts confirmed as true.
2. `refreshNums()` normalises every number in the corpus (`$4,000,000` becomes `4000000`, `32%` becomes `32`).
3. `mk()` splits each resume string on the token pattern
   `\[[^\]\n]{1,30}\]` (placeholders) | `\$?\d[\d,.]*\s?(%|k|m|b|\+)?` (numbers),
   wrapping placeholders in `<mark>` and untraceable numbers in `<mark class="uv">`.
4. `guard()` counts placeholders, untraceable numbers, and employers, schools, degrees and certifications with no word over 3 letters found in the corpus.
5. `gate()` runs before every export.

Actions: **These are true** appends the flagged values to `edits`; **Replace numbers with [ADD METRIC]** rewrites untraceable numbers everywhere except dates, phone, email and links.

## Templates

| Value | Name | Screen | PDF | DOCX |
|---|---|---|---|---|
| `t-cyber` (default) | Professional (Times) | Times New Roman, uppercase name, `•` contact separators, underlined uppercase headings, justified summary, bulleted skills, bold title and company lines, italic dates | `times` font, drawn bullet circles, underline the width of the heading | Times New Roman 11pt, `<w:u>` headings, justified summary |
| `""` | Modern sans | Arial, ruled headings | `helvetica` | Arial |
| `t-serif` | Classic serif | Georgia | `times` | Georgia |

Section order: Professional uses Summary, Skills, Experience, Education, Projects ("Academic Projects"), Certifications ("Certifications and Achievements"). The others put Projects before Education.

## Exports

- **PDF:** jsPDF, letter size, 54pt margins (Professional), real text (selectable and ATS-readable). Text is converted to Latin-1 (smart quotes → ASCII, en dash → `-`). Bullets and contact separators are drawn as circles. Document properties include title, author and job keywords.
- **DOCX:** a minimal Office Open XML package (`[Content_Types].xml`, `_rels/.rels`, `word/document.xml`) zipped with JSZip; right-aligned tab stops hold the dates.
- **File name:** `First_Last_Resume_<Job_Title>.pdf`.

## Server function (`api/ask.js`)

1. POST only. Returns 503 when `ANTHROPIC_API_KEY` is missing.
2. Origin must equal `ALLOWED_ORIGIN` (if set): otherwise 403.
3. Per-IP rate limit (`RATE_LIMIT_PER_HOUR`, in memory): otherwise 429.
4. `prompt` must be a non-empty string of at most 60,000 characters: otherwise 400 or 413.
5. Calls `client.beta.messages.stream({model, max_tokens: 16000, system, output_config:{effort}, betas:["server-side-fallback-2026-07-01"], fallbacks:"default", messages})`, then `finalMessage()`.
6. Returns 422 on a refusal; otherwise `{text, truncated}`. Errors are logged with `console.error` (visible in `vercel logs`).

The fixed system prompt limits the endpoint to resume, job and interview tasks and requires one JSON value in reply.

## Website pages

- **`index.html`:** a clean, product-led page (see [DESIGN.md](../DESIGN.md)). The hero is an HTML replica of the app (not an image), so it stays sharp and accessible: it has `role="img"` and a text label, and its inner parts are `aria-hidden`. On load it plays once (IntersectionObserver, threshold 0.12): keyword rows go from pending to final, the score counts to 78 with a quartic ease-out (clamped to 0–1), and highlights sweep via `background-size`. A timeout forces the final state after 1.4s in case `requestAnimationFrame` stalls. The finished state is the default HTML, so no-JS and reduced-motion visitors see it immediately.
- **How it works:** a WAI-ARIA tablist (click, arrow keys, Home/End) whose panels crossfade with opacity, a 3px blur and a 6px lift in 220ms; inactive panels get `hidden` after the transition.
- **FAQ:** native `<details>`, with height animation through `interpolate-size` and `::details-content` where supported.
- **Icons:** one inline `<svg>` sprite of `<symbol>`s in the Lucide style (24px grid, 1.75px stroke), used with `<use href>`. No icon font, emoji or glyphs.
- **Fonts:** Geist and Geist Mono from Google Fonts with `display=swap`.
