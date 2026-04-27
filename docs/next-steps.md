# Next steps — resume here

Picking up where the previous session left off. This file is the handoff: read it first, then open the linked docs as needed.

## Where we are right now

- Branch `claude/passive-income-research-GlebU` on the original `MCP-s-and-other-AI-crap-I-download-` repo holds the entire scaffold. One commit: `Bootstrap automated AI-content + affiliate pipeline`.
- The user created a new private repo: **`Buttonmasher6969420/passive-income-pipeline`** (empty).
- The previous (sandboxed) session could not push to the new repo because the local git proxy is restricted to the original repo. That's why the move stalled.
- Tests pass, ruff clean, `python scripts/run_daily.py --dry-run` works without an API key and does not mutate `topics.yaml`.

## Immediate next actions (in order)

### 1. Move this code into the new repo

From a local clone (run once, locally — should now work since you're outside the sandbox):

```bash
git fetch origin claude/passive-income-research-GlebU
git remote add pipeline https://github.com/Buttonmasher6969420/passive-income-pipeline.git
git push pipeline origin/claude/passive-income-research-GlebU:main
```

### 2. Wire up secrets on the new repo

Settings → Secrets and variables → Actions → New repository secret:

- `ANTHROPIC_API_KEY` — your Claude key
- `AMAZON_ASSOCIATE_TAG` — your Amazon Associates tag (only required once you're approved; the cron will still run dry-run-ish without it but won't produce monetized posts)

### 3. Verify the cron works (without spending money)

In the new repo: Actions tab → "Daily content" workflow → "Run workflow" → set `dry_run: true`. Confirm it goes green end-to-end. Then run a real one and inspect the resulting Markdown in `site/content/posts/` before letting it run unattended.

### 4. Decide on cleanup

- Delete the `claude/passive-income-research-GlebU` branch from the old repo once the move is verified.
- Decide whether to keep the old `MCP-s-and-other-AI-crap` repo at all (it was a junk drawer; this project no longer needs it).

## Then move into Phase 1 (from `storyboard.md`)

Goal: site is live on a real domain, one real post is indexed.

Concrete first issues to file in the new repo:

1. **Initialize Hugo site** under `site/`. Theme: PaperMod or similar fast affiliate-friendly theme. Add the FTC disclosure component to the theme footer + post template.
2. **Buy a domain** (~$12/yr at Cloudflare Registrar — at-cost, no markup).
3. **Wire Cloudflare Pages** to deploy on push to `main`.
4. **Publish one hand-curated post** end-to-end. Hand-edit it before it goes live so we know what "good" looks like before automating quality control.
5. **Submit sitemap to Google Search Console + Bing Webmaster.**

## Open questions for the user

These weren't answered yet — pick one approach so the build doesn't stall:

- **Niche commitment.** `topics.yaml` seeds three niches (home-office, hobby pens, kitchen, cycling). Phase 1 asks us to commit to one niche first to focus the domain name + Search Console authority. Which one feels right?
- **Amazon Associates approval.** Has the user signed up + been approved? Amazon requires an active site with content before they keep your tag live. We may need 1–3 hand-published posts before automation can use real affiliate links.
- **Domain.** Once a niche is picked, decide on a name. Avoid keyword-stuffed exact-match domains (Google penalizes them); pick something short, brandable, and broad enough to expand within the niche.

## Things NOT to do without explicit approval

- Don't enable display ads (AdSense, Ezoic) before the site has ≥10k pageviews/mo — they cannibalize affiliate clicks for almost nothing.
- Don't add a database, custom CMS, or any infrastructure that costs money. Static + free CDN until traffic justifies otherwise.
- Don't bump the default model from Haiku to Sonnet without an A/B test showing ≥20% lift on real metrics.
- Don't pursue a second niche until the first one is producing ≥$50/mo.

## Quick reference

- Project memory: [`CLAUDE.md`](../CLAUDE.md)
- Why this business shape: [`docs/business-plan.md`](./business-plan.md)
- Phased rollout + reasoning: [`docs/storyboard.md`](./storyboard.md)
- Topic queue: [`topics.yaml`](../topics.yaml)
- Daily cron: [`.github/workflows/daily-content.yml`](../.github/workflows/daily-content.yml)
