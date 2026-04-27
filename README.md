# Passive Income Generator

Automated AI-content + affiliate site. Python pipeline drafts long-form articles with Claude, injects affiliate links, and publishes Markdown to a static site that auto-deploys for free. Operating cost target: **under $50/month.**

> Read [`CLAUDE.md`](./CLAUDE.md) first if you're using Claude Code in this repo.

## Docs

- [`CLAUDE.md`](./CLAUDE.md) — project memory and conventions
- [`docs/business-plan.md`](./docs/business-plan.md) — market, monetization, costs, KPIs, risks
- [`docs/storyboard.md`](./docs/storyboard.md) — phased build plan + reasoning chain

## Quickstart

```bash
pip install -e ".[dev]"
cp .env.example .env   # then fill in ANTHROPIC_API_KEY and AMAZON_ASSOCIATE_TAG

# safe, no API calls, no writes
python scripts/run_daily.py --dry-run

# real run
python scripts/run_daily.py

# tests
pytest -q
```

## How it works

```
topics.yaml ─▶ pipeline.run_once
                  ├─ generator.draft   (Claude Haiku, prompt-cached)
                  ├─ affiliate.inject  (FTC disclosure + Amazon links)
                  └─ publisher.publish (Markdown → site/content/posts/)
                          │
                          ▼
              GitHub Actions commits & pushes
                          │
                          ▼
              Cloudflare Pages auto-deploys
```

Daily cron is in `.github/workflows/daily-content.yml`. Required secrets: `ANTHROPIC_API_KEY`, `AMAZON_ASSOCIATE_TAG`.

## Status

Phase 0 (foundations) complete. Next: stand up Hugo site, deploy to Cloudflare Pages, ship the first real post. See `docs/storyboard.md`.
