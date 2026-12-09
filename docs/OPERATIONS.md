# Operations runbook

## Accounts and assets

| Thing | Where | Notes |
|---|---|---|
| Hosting | Vercel project `resume-studio` (account `davidsongeorgethomas-oss`, Hobby plan) | Deployed from this folder with the CLI |
| Domain | `getresumestudio.com`, registered through Vercel | Expires **2027-12-07**. Turn on auto-renew under Domains. `www` and `resume-studio-liart.vercel.app` 308-redirect to the apex (see `vercel.json`). |
| AI | Anthropic Console (console.anthropic.com) | API key stored as a Vercel Secret. Set a monthly spend limit. |
| Artifact copy | claude.ai artifact "Resume Studio" | Publish `src/app.source.html` |

Turn on two-factor authentication for Vercel, Anthropic and GitHub.

## Environment variables (Vercel → Settings → Environment Variables, Production)

| Name | Value |
|---|---|
| `ANTHROPIC_API_KEY` | Secret. Copy it with the Console's **Copy** button; the masked preview in the key list is not the key. |
| `ALLOWED_ORIGIN` | `https://getresumestudio.com` |
| `RATE_LIMIT_PER_HOUR` | optional, default 40 |
| `CLAUDE_MODEL` | optional, default `claude-opus-5-5` |

Change a value without the dashboard:
```bash
npx vercel env add ALLOWED_ORIGIN --environment production --value "https://getresumestudio.com" --force --yes
```
Redeploy after changing variables.

## Deploy

```bash
bash scripts/deploy.sh      # build.py → check.py → vercel deploy --prod → stop if it failed → smoke.sh
```

**A deploy isn't done until it's verified.** Vercel keeps the previous version live when a deploy fails, so the site still loads and looks fine. `deploy.sh` checks the CLI result, then `smoke.sh` confirms the live title matches the local `index.html`. To see the history:
```bash
npx vercel ls resume-studio        # every deploy with Ready / Error
```

Smoke test any time (what each check means is in `scripts/smoke.sh`):
```bash
bash scripts/smoke.sh                     # live site
bash scripts/smoke.sh https://<preview-url>   # a preview deploy
```

Rollback: `npx vercel rollback` (or promote an earlier deployment in the dashboard).

## Monitoring

```bash
npx vercel logs --deployment getresumestudio.com --since 30m     # function logs (look for "ask failed:")
```
Anthropic Console → Usage shows spend per day.

## Troubleshooting

| Symptom in the app | Cause | Fix |
|---|---|---|
| "AI isn't set up on this site yet (missing API key)." | `ANTHROPIC_API_KEY` not set for Production | Add it, then redeploy |
| "Server API key is missing or invalid." | Wrong or revoked key | Create a new key, update the variable, redeploy |
| "Unexpected server error." with a log line `Cannot convert argument to a ByteString` | The key value contains non-key characters (for example the masked preview was copied) | Paste the real key copied with the Console's Copy button |
| "Forbidden origin" | The page's origin doesn't match `ALLOWED_ORIGIN` | Update the variable, for example after a domain change |
| "Too many requests…" | Per-IP hourly limit reached | Wait, or raise `RATE_LIMIT_PER_HOUR` |
| "Busy right now…" | Anthropic rate limit (429) | Retry; check Console limits |
| LinkedIn shows an old preview | LinkedIn caches previews | Re-run https://www.linkedin.com/post-inspector/ |
| Vercel email "deployments failed" / deploy shows `Command "npm run build" exited with 2` | A `build` script exists in `package.json`; Vercel runs it, but `scripts/` isn't uploaded | Keep the app build named `build:app`; redeploy |
| Live site didn't change after a deploy | The deploy failed and Vercel kept the old version, or a cached copy | `npx vercel ls resume-studio`, then `bash scripts/smoke.sh`; hard refresh with Ctrl+F5 |

## Changing the app

1. Edit `src/app.source.html` (never `app.html`).
2. `python scripts/build.py && python scripts/check.py`
3. Preview: `npx vercel dev` (needs `.env.local` with a key) or `npx serve .`
4. `bash scripts/deploy.sh`
5. Optionally republish `src/app.source.html` to the claude.ai artifact.

## Incident log

| Date (UTC) | What happened | Impact | Fix |
|---|---|---|---|
| 2026-12-05 | API key saved with a masked preview (`sk-ant-…──`) | AI buttons errored | Re-copied the real key with the Console's Copy button |
| 2026-12-08/09 | Three deploys failed: `npm run build` ran an excluded script | None: the previous version stayed live; the redesign went live on the next deploy | Renamed to `build:app`; `deploy.sh` now verifies and smoke-tests |

## Changing the share image

Edit `design/og-src.html`, run `python scripts/make_og.py`, deploy, then refresh LinkedIn's cache with Post Inspector.

## Before launch checklist

- [ ] Replace `[your contact email]` in `privacy.html` and `terms.html`
- [ ] Domain auto-renew on
- [ ] Anthropic monthly spend limit set
- [ ] 2FA on Vercel, Anthropic and GitHub
- [ ] LinkedIn Post Inspector shows the share image
