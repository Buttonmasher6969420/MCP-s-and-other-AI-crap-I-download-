# CLAUDE.md

Project memory for Claude Code. Read this first whenever you open a new session in this repo.

## What this project is

An automated, mostly-passive income generator built around an **AI content + affiliate/ads** model. A scheduled Python pipeline researches niche keywords, drafts SEO-optimized articles with Claude, injects affiliate links, and publishes Markdown to a static site that auto-deploys to free hosting. Revenue comes from affiliate clicks (Amazon Associates, Impact, ShareASale), display ads (Ezoic/AdSense once eligible), and an opt-in newsletter.

The system targets a `$0–50/month` operating cost. Everything not strictly necessary is deferred until traffic justifies it.

## Tech stack

- **Language:** Python 3.11+
- **AI:** `anthropic` SDK. Default model `claude-haiku-4-5-20251001` for drafting (cheap, fast). Promote to `claude-sonnet-4-6` only for editorial passes when quality lifts conversion.
- **Static site:** Hugo (single binary, fastest builds). Output Markdown into `site/content/posts/`.
- **Hosting:** Cloudflare Pages (free tier, unlimited bandwidth). GitHub Pages is a fallback.
- **Scheduling:** GitHub Actions cron (2000 free minutes/mo is more than enough).
- **Storage:** Plain files in git. No database until we need one.
- **Analytics:** Plausible (self-hosted on a free Oracle VM) or GA4 free tier.
- **Newsletter:** Buttondown free tier (≤100 subs) → Beehiiv when we outgrow it.

## Repo layout

```
.
├── CLAUDE.md                      # this file
├── README.md                      # human-facing overview
├── pyproject.toml                 # deps + tooling config
├── .env.example                   # required env vars
├── .github/workflows/             # cron + CI
├── docs/
│   ├── business-plan.md
│   └── storyboard.md
├── scripts/
│   └── run_daily.py               # entry point invoked by cron
├── src/passive_income/
│   ├── config.py                  # env loading, model IDs, paths
│   ├── topics.py                  # keyword/topic selection
│   ├── generator.py               # Claude article drafting
│   ├── affiliate.py               # affiliate link injection
│   ├── publisher.py               # write Markdown to site/content/
│   └── pipeline.py                # orchestrates the daily run
├── site/                          # Hugo site (added when we wire deploy)
└── tests/
    └── test_smoke.py
```

## Conventions

- **No premature abstraction.** Three similar lines beats a generic helper. Add structure when a third caller appears, not before.
- **Prompt caching is mandatory.** Every Claude call uses `cache_control` on the system prompt and any large context block. Target ≥80% cache hit rate; log the ratio.
- **Models:** default to Haiku 4.5. Only escalate to Sonnet 4.6 if A/B testing shows ≥20% lift in click-through or dwell time on the more expensive output.
- **Idempotent pipeline.** `run_daily.py` must be safe to re-run. Use deterministic slugs and skip-if-exists checks.
- **Dry runs.** Every script accepts `--dry-run` and prints what it would do without calling paid APIs or writing files.
- **Cost ceiling.** Hard-cap each run at `MAX_DAILY_USD` (default $1.50). Refuse to start if the projection exceeds it.
- **Affiliate disclosures.** Every published post must include the FTC affiliate disclosure block. The publisher rejects posts missing it.
- **No PII, no secrets in git.** `.env` is gitignored; CI uses repo secrets.

## Common commands

```bash
# install
pip install -e ".[dev]"

# run the daily pipeline once, locally, without spending money
python scripts/run_daily.py --dry-run

# real run (uses ANTHROPIC_API_KEY)
python scripts/run_daily.py

# generate a single post for a specific topic
python -m passive_income.pipeline --topic "best ergonomic keyboards under 100"

# tests
pytest -q

# lint + format
ruff check . && ruff format .
```

## Required env vars

See `.env.example`. Minimum to run:

- `ANTHROPIC_API_KEY` — Claude API key
- `AMAZON_ASSOCIATE_TAG` — your Amazon affiliate tag (e.g. `yoursite-20`)
- `SITE_DIR` — path to the Hugo site (default `./site`)
- `MAX_DAILY_USD` — hard cost cap per run (default `1.50`)

## Things that will bite you

- **Amazon Associates ToS.** Disclosure must appear before any affiliate link, not just in the footer. The publisher enforces this — don't silence the check.
- **Google "Helpful Content" updates.** Thin AI spam gets de-indexed. The generator targets long-form (≥1500 words), genuine utility, and original angles. Don't shorten it to save tokens.
- **Niche concentration risk.** Don't put all posts in one niche. `topics.py` rotates across a configured list so a single Google update can't kill the whole site.
- **Cache invalidation.** Changing the system prompt invalidates the prefix cache and spikes cost. Edit prompts deliberately and batch changes.
- **Action minutes.** A runaway loop in cron burns the free GHA budget fast. The workflow has a 15-minute job timeout.

## What "done" looks like for a task

- Code: `pytest -q` passes, `ruff check` is clean, `--dry-run` works without an API key.
- Content task: at least one post lands in `site/content/posts/`, passes the disclosure check, and the Hugo build succeeds locally (`hugo --minify`).
- Cost task: a real run completes for `< MAX_DAILY_USD` and logs the cache hit rate.

## Out of scope (don't build these unless asked)

- Custom CMS / admin UI
- Database-backed analytics
- Paid ad spend / SEM
- Trading, dropshipping, or any other monetization model — that's a different product
- Multi-tenant / SaaS features

## Resuming a session

If you're picking this project up after a break, **read [`docs/next-steps.md`](./docs/next-steps.md) first.** It captures the current state, the immediate blocking action, and the open questions waiting on the user.
