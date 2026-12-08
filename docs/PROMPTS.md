# AI tasks and prompt contracts

Every task is a single request: the page builds one prompt and expects **one JSON value** back. Shared blocks are defined once in `src/app.source.html`:

- **`TRUTH`:** the strict truth rule. Use only facts from SOURCE; never add or alter employers, titles, dates, degrees, schools, certifications, tools, skills, team sizes, numbers, money, scope or achievements; never copy facts from the posting; insert `[ADD METRIC]` where a number is missing; put unshown posting keywords in `gaps`.
- **`RULES`:** ATS and recruiter style. Single column, standard headings, reverse chronological order, `Mon YYYY` dates, action + task + result bullets of at most 2 lines, no pronouns or clichés, the posting's exact keyword spelling where truthful, a 2–3 line summary, grouped concrete skills, 1 page under about 8 years of experience.
- **`SCHEMA`:** the resume JSON shape (see ARCHITECTURE.md, Data model).
- **`job()`:** the posting (first 10,000 characters) plus a compact decode (title, company, must-haves, keywords, hiring goals).
- **`source()`:** the candidate's original resume (first 14,000 characters), every chat answer and their edits.

On the server, every request also carries a fixed system prompt that limits the endpoint to resume and job tasks and requires one JSON value in reply.

| Task | Trigger | Tier | Returns |
|---|---|---|---|
| **Decode** | Step 1, *Decode the job* | complex | `{title, company, location, workMode, seniority, summary, mustHave[], niceToHave[], responsibilities[], hiringGoals[], keywords[], traits[], knockouts[], redFlags[]}` |
| **Review** | Step 2, *Review against the job* | complex | `{score, verdict, sevenSecond, sub:{Keyword match, Impact & metrics, Relevance to role, Clarity & brevity, ATS format}, keywords:{matched[], missing[]}, knockouts:[{req, met: yes/no/unclear, note}], topFixes[], redFlags[], rewrites:[{before, after, why}], interviewRisks[]}` |
| **Tailor** | Step 2, *Fix & tailor it* | complex | `{resume, changes[], questions[] (up to 6, asking for real numbers and missing keywords), gaps[]}` |
| **Interview turn** | Step 3, *Send* or *Don't know* | default | `{reply (under 70 words, one question), resume, coverage}` |
| **Tailor & strengthen** | Step 3, Finish | complex | `{resume, changes[], gaps[]}` |
| **LinkedIn kit** | Step 3, Finish | complex | `{headline (≤220 chars), about (1,200–1,900 chars), skills[5], titles[5], experience:[{role, text}], tips[]}` |
| **Practice question** | Practice, *New question* | quick | `{question}` |
| **Practice feedback** | Practice, *Get feedback* | default | `{score 1–10, sub:{Structure (STAR), Specifics & ownership, Result & impact, Role fit}, strengths[], improve[], better (≤150 words, only the user's facts), followUp}` |

## Interview order

The interviewer works through these in order: contact → each role (title, company, dates, scope) → real results ("how many / how much / how fast / compared to what?") → posting keywords the candidate may have (asked honestly; "no" is fine) → projects, certifications and education. If the candidate gives a real number, `[ADD METRIC]` is replaced. If they say they don't know, the bullet is rewritten without a number and the placeholder removed.

## Parsing answers

`parseJSON` strips code fences and, if needed, takes the text between the first `{`/`[` and the last `}`/`]`. A reply of `{"error":"off_topic"}` shows "Resume Studio only handles resume and job tasks."
