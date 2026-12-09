# Resume Studio

**Live:** https://getresumestudio.com

Resume Studio turns a job posting and a candidate's real experience into a tailored, ATS-ready resume. It reads the job like a recruiter, scores the resume like an applicant tracking system (ATS), interviews the candidate for missing facts, and exports a clean PDF or Word file. It never invents experience: that rule is enforced by the AI instructions *and* by a separate check that runs in the browser.

Visitors need no account and no Claude subscription. AI requests go through a small server function that calls Claude with the site owner's Anthropic API key.

---

## Contents
1. [What it does](#what-it-does)
2. [The truth rule](#the-truth-rule)
3. [How a visitor uses it](#how-a-visitor-uses-it)
4. [Project structure](#project-structure)
5. [How it works](#how-it-works)
6. [Run it locally](#run-it-locally)
7. [Deploy](#deploy)
8. [Configuration](#configuration)
9. [Scripts](#scripts)
10. [Costs](#costs)
11. [Security and privacy](#security-and-privacy)
12. [Design](#design)
13. [Known limits](#known-limits)
14. [Further docs](#further-docs)

---

## What it does

| Area | What the user gets |
|---|---|
| **1. Job decoder** | Paste a LinkedIn, Indeed, Glassdoor or careers-page posting (or a link plus the copied text). Claude returns a recruiter's table: title, company, seniority, must-have skills, nice-to-haves, responsibilities, hiring goals, 20–30 ATS keywords, standout traits, knockout requirements and honest red flags. |
| **2. Resume review** | Upload a PDF, DOCX or TXT, or paste text. The page shows an instant ATS score, an **ATS parse test** (what a parser extracts: name, email, phone, LinkedIn, sections, date ranges, pages) and keyword hits and misses. The full review adds a recruiter's verdict, a "first 7 seconds" read, five sub-scores, knockout checks, top fixes, red flags, 5–8 bullet rewrites and likely interview questions. |
| **3. Fix & tailor** | Rewrites the summary, bullets (action + task + result) and skills for the job using only the candidate's facts. Missing numbers become `[ADD METRIC]`. Claude then asks for the real figures. |
| **Interview builder** | No resume? An AI interviewer asks one question at a time (contact, roles, scope, results, posting keywords, education) and updates the resume live. |
| **Live editor** | The resume is a letter-size sheet: click any line to edit. A live ATS score and the truth check update as you type. |
| **Templates** | **Professional (Times)**, the default (Times New Roman, underlined headings, centred contact line with `•`); **Modern sans** (Arial, ruled headings); **Classic serif** (Georgia). All are single-column, text-based and ATS-safe. |
| **Exports** | Real-text **PDF** (jsPDF), **Word .docx** (generated with JSZip), **TXT** and Copy. Download buttons sit in the top bar on every step. |
| **LinkedIn kit** | Headline (≤220 chars), About section (1,200–1,900 chars with a strong first two lines), 5 skills to pin, "open to work" titles and per-role descriptions. |
| **Mock interviews** | Behavioural, technical, role-specific or curveball questions based on the resume and job. Each answer is scored /10 (STAR structure, specifics, result, fit), with a stronger model answer. |
| **Saved versions** | Up to 15 job-specific versions (job + resume + interview), stored in the browser. |

## The truth rule

> **No fake experience or data. Ever.**

It is enforced in three layers:

1. **Prompts.** Every request carries a `STRICT TRUTH RULE`: use only facts from the candidate's resume and answers, never add employers, titles, dates, tools, numbers or achievements, never copy facts from the job posting, and write `[ADD METRIC]` where a number is missing. Posting keywords the candidate hasn't shown go into a `gaps` list, never into the resume.
2. **A local truth check (no AI).** After every change, the page collects every number on the resume and compares it with the numbers in the candidate's own words (original resume, chat answers, manual edits). It does the same for employers, schools, degrees and certifications. Anything untraceable is highlighted red on the sheet and listed in the Truth check panel, where the user can choose **These are true** or **Replace numbers with [ADD METRIC]**.
3. **An export gate.** PDF, DOCX, TXT and Copy warn the user while placeholders or untraceable facts remain.

## How a visitor uses it

1. **Job:** paste the posting, then **Decode the job**. A link alone shows instructions to copy the posting text, because job sites block automated reading and need sign-in.
2. **Your resume:** upload or paste, read the instant score, then **Review against the job** and/or **Fix & tailor it**.
3. **Build:** answer the interviewer's questions for missing numbers, edit lines directly, and fix anything the truth check flags.
4. **Download PDF / Word**, use the **LinkedIn kit**, and practise in **Practice**.

## Project structure

```
resume-studio-web/
├── index.html              Home page (clean product-led design: Geist, live app replica in the hero)
├── app.html                The app page: GENERATED by scripts/build.py, do not edit by hand
├── privacy.html            Privacy policy
├── terms.html              Terms of use
├── og.png                  1200×630 social share image (LinkedIn, X, etc.)
├── robots.txt
├── vercel.json             Clean URLs, security headers, www/old-domain redirects
├── api/
│   └── ask.js              Vercel serverless function: validates, rate-limits, calls Claude
├── src/
│   └── app.source.html     SINGLE SOURCE OF TRUTH for the app (also the claude.ai artifact)
├── design/
│   └── og-src.html         HTML source of og.png (rendered by scripts/make_og.py)
├── scripts/
│   ├── build.py            src/app.source.html → app.html (adds site links, favicon, noindex)
│   ├── check.py            Pre-deploy checks: JS syntax, leaked keys, required files, placeholders
│   ├── make_og.py          Renders og.png from design/og-src.html with headless Edge/Chrome
│   ├── deploy.sh           build → check → deploy → verify the deploy → smoke test
│   └── smoke.sh            Live checks: pages, hidden files, live = local, AI endpoint, origin lock
├── docs/
│   ├── ARCHITECTURE.md     How the app, engine, prompts and exports work
│   ├── OPERATIONS.md       Deploy, environment, domain, monitoring, costs, runbook
│   ├── PROMPTS.md          Every AI task, its prompt contract and JSON schema
│   └── DESIGN-BRIEF.md     Home page direction contract (why it looks the way it does)
├── DESIGN.md               Design system: tokens, type, components, motion, rules
├── CHANGELOG.md
├── package.json            Node dependency (@anthropic-ai/sdk) and npm scripts
├── .env.example            Environment variables to set (no real values)
├── .gitattributes          LF line endings (keeps the bash scripts working on Windows)
├── .gitignore / .vercelignore
```

## How it works

```
Browser (index.html, app.html)                          Vercel
┌───────────────────────────────────────┐   POST /api/ask   ┌────────────────────────┐   Messages API   ┌──────────────┐
│ UI, state (localStorage), ATS engine,  │ ───────────────▶ │ api/ask.js             │ ───────────────▶ │ Claude        │
│ truth check, PDF/DOCX/TXT exports,     │ {prompt, tier}   │ origin lock, rate limit │                  │ (Opus 5.5)    │
│ PDF/DOCX import (pdf.js, mammoth)      │ ◀─────────────── │ size cap, fixed scope   │ ◀─────────────── │               │
└───────────────────────────────────────┘   {text}          └────────────────────────┘                  └──────────────┘
```

- **One app file, two homes.** `src/app.source.html` detects where it runs. On `claude.ai` (artifact) it uses the viewer's own Claude through `window.claude`. Anywhere else it calls `/api/ask`. On the public site it forces the light theme.
- **Everything except the AI runs in the browser:** file parsing (pdf.js, mammoth), the ATS score, keyword matching, the parse test, the truth check and file generation (jsPDF, JSZip). Libraries load from cdnjs only when needed.
- **No database.** State lives in `localStorage` under `rs2.*` keys: `rs2.state`, `rs2.versions`, `rs2.pchat`, `rs2.tpl2`.
- See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for details.

## Run it locally

Requirements: Node.js 20+, Python 3.9+ (with Pillow for `make_og.py`), Vercel CLI (`npx vercel`).

```bash
npm install
python scripts/build.py          # regenerate app.html after editing src/app.source.html
npx serve .                      # static preview at http://localhost:3000 (AI buttons won't work)
# Full local run with the API function:
echo "ANTHROPIC_API_KEY=sk-ant-..." > .env.local    # never commit this file
npx vercel dev                   # http://localhost:3000 with /api/ask working
```

## Deploy

The site is deployed from this folder with the Vercel CLI (project `resume-studio`):

```bash
npx vercel login                 # once
bash scripts/deploy.sh           # build → check → deploy → verify → smoke test
bash scripts/smoke.sh            # any time: is the live site healthy and up to date?
```

**Always verify a deploy.** When a deploy fails, Vercel keeps serving the previous version, so "the site loads" proves nothing. `deploy.sh` stops on a failed deploy and then runs `smoke.sh`, which checks that the live page's title matches this folder's `index.html` and that the AI endpoint answers.

**Never add a `build` script to `package.json`.** Vercel runs `npm run build` automatically, and `scripts/` isn't uploaded, so the deploy fails (this happened on 2026-12-08/09). The app build is `build:app` and runs locally.

`.vercelignore` keeps `src/`, `scripts/`, `docs/`, `design/`, `DESIGN.md`, `README.md` and `CHANGELOG.md` out of the deployment. Full runbook: [docs/OPERATIONS.md](docs/OPERATIONS.md).

**Updating the claude.ai artifact:** publish `src/app.source.html` as the artifact's `index.html`. The artifact declares the `sample` (ask Claude) and `downloads` capabilities.

## Configuration

Set in Vercel → Project → Settings → Environment Variables (Production):

| Variable | Required | Purpose |
|---|---|---|
| `ANTHROPIC_API_KEY` | yes | Anthropic API key. Set as a **Secret**. Never commit it. |
| `ALLOWED_ORIGIN` | recommended | Only this origin may call `/api/ask`. Currently `https://getresumestudio.com`. |
| `RATE_LIMIT_PER_HOUR` | no | AI requests per visitor IP per hour (default 40). |
| `CLAUDE_MODEL` | no | Defaults to `claude-opus-5-5`. `claude-sonnet-5-5` roughly halves the cost. |

## Scripts

| Command | What it does |
|---|---|
| `npm run build:app` / `python scripts/build.py` | Builds `app.html` from `src/app.source.html` |
| `npm run check` / `python scripts/check.py` | Checks JS syntax (Node), committed keys, required files; warns on placeholders |
| `npm run og` / `python scripts/make_og.py` | Re-renders `og.png` from `design/og-src.html` |
| `npm run deploy` / `bash scripts/deploy.sh` | Build, check, deploy, verify the deploy, smoke test |
| `npm run smoke` / `bash scripts/smoke.sh [url]` | Live checks: pages 200, private files 404, live = local, AI and origin lock |
| `npm run dev` | `vercel dev` local server with the API function |

## Design

The site is a clean, product-led design at the craft level of Stripe and Linear, chosen from four previewed directions (machine-read form, Swiss poster, tailor's pattern, clean SaaS).

- **Type:** Geist for all text; Geist Mono with tabular numerals for scores.
- **Colour carries meaning only:** ink `#0b0d12` for text and primary buttons, green `#16794c` for matched, red `#c2321f` for missing or `[ADD METRIC]`, pale yellow `#fff1a6` for keyword highlights on resume sheets. Grounds are white and `#f6f7f9`.
- **The hero is the product:** a replica of the app where keywords resolve, the score counts to 78 and highlights sweep once on view. The finished state is the default for no-JS and reduced-motion visitors.
- **Interaction details:** buttons press to `scale(.97)`, motion uses `cubic-bezier(.23,1,.32,1)` and stays under 300ms, hover effects only on fine pointers, and an accessible tablist for How it works.
- **Avoided on purpose:** eyebrow labels, offset block shadows, one-sided border bars, gradient text, emoji or glyph icons, and identical icon-card grids.

Tokens and rules: [DESIGN.md](DESIGN.md). Reasoning: [docs/DESIGN-BRIEF.md](docs/DESIGN-BRIEF.md).

## Costs

- **Hosting:** Vercel Hobby (free).
- **Domain:** `getresumestudio.com` costs $11.90 USD a year (registered through Vercel, expires 2027-12-07).
- **AI:** Claude Opus 5.5 at $4 / $20 per million input/output tokens. Rough estimates: a job decode or interview answer costs about $0.02–0.05; a full review or tailor about $0.08–0.15; a user who does everything about $0.50. Set a monthly spend limit in the Anthropic Console.

## Security and privacy

- The API key exists only as a Vercel Secret, server-side. `scripts/check.py` fails if anything that looks like a key is in the repo.
- `/api/ask` checks the origin, rate-limits per IP, caps prompt size at 60,000 characters, and runs under a fixed system prompt that refuses non-resume tasks (`{"error":"off_topic"}`).
- Security headers: `X-Content-Type-Options`, `Referrer-Policy`, `X-Frame-Options: DENY`, `Permissions-Policy`; HSTS from Vercel.
- Resumes are never stored server-side. Text is sent to Anthropic only when the user presses an AI button. Uploaded files are parsed in the browser.

## Known limits

- **Job links:** browsers can't read LinkedIn or Indeed pages for the user (sign-in, anti-scraping, cross-origin rules), so the user copies and pastes the text.
- **Rate limit:** the limit is in-memory per server instance (best effort). Use Upstash or Vercel KV for a hard limit.
- **Truth check:** it checks numbers and names; it can't judge whether reworded claims are fair. The user still reviews every line.
- **PDF import:** it reads text-based PDFs; scanned or image PDFs return almost no text, and the parse test warns about this.
- **Legal pages:** `privacy.html` and `terms.html` still contain a `[your contact email]` placeholder.

## Further docs

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md): code tour, data model, ATS scoring, truth check, exports
- [docs/PROMPTS.md](docs/PROMPTS.md): every AI task and its output contract
- [docs/OPERATIONS.md](docs/OPERATIONS.md): deploy, domain, environment, monitoring, incident runbook
- [DESIGN.md](DESIGN.md): design tokens and rules
- [docs/DESIGN-BRIEF.md](docs/DESIGN-BRIEF.md): the home page direction
- [CHANGELOG.md](CHANGELOG.md)
