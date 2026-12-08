# Changelog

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
