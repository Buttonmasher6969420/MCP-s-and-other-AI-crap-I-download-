# Storyboard — Reasoning & Phased Strategy

A scene-by-scene walkthrough of how the system gets built and why each step happens in this order. If you only have 5 minutes, read the **Reasoning chain** at the top.

---

## Reasoning chain (the "why")

1. **Affiliate revenue is unlocked by commercial-intent traffic.** So the unit of value is *one ranked article on a buyer-intent keyword.*
2. **An article ranks if (a) it's indexed and (b) it satisfies the query better than competitors.** Length, structure, and originality matter more than volume.
3. **LLMs make production cheap; Google penalizes thin output.** The arbitrage isn't "write more" — it's "write good cheaply."
4. **Cost per article must stay below expected lifetime revenue per article.** With prompt caching + Haiku, $0.05/article is achievable. Median niche article earns $0.50–$5 lifetime, so the math works only if we maintain quality.
5. **The bottleneck for a solo operator is not writing — it's everything around it.** Topic research, link maintenance, deploys, monitoring. The pipeline automates those, not just the prose.
6. **Distribution has to be free or near-free.** Static site → free CDN → free cron. Paid infra waits for revenue.
7. **Risk lives in concentration.** One niche, one network, one algo update — any of those can zero the business. Diversify cheaply from day one.

Everything in the phased plan below is downstream of those seven points.

---

## Phase 0 — Foundations (Day 0 → Day 7)

**Goal:** ship a repo that can produce one article end-to-end, even if it's rough.

```
[ idea ] → [ repo + CLAUDE.md ] → [ Python pkg ] → [ generator stub ] → [ markdown out ]
```

- Set up `pyproject.toml`, `src/passive_income/`, `tests/`.
- Write `generator.py` with a single Claude call producing a Markdown article from a topic string.
- Write `publisher.py` that drops the result into `site/content/posts/<slug>.md` with front matter.
- Add `--dry-run` to every script.
- One pytest smoke test.

**Exit criteria:** `python scripts/run_daily.py --dry-run` prints a sensible plan; with a real key, it writes one Markdown file.

---

## Phase 1 — First publish (Week 2)

**Goal:** site is live on a real domain, one real post is indexed.

```
[ markdown ] → [ Hugo build ] → [ Cloudflare Pages ] → [ Google Search Console ] → [ indexed ]
```

- Buy a domain ($12/yr). Pick a name that fits the broadest niche we plan to target.
- Initialize Hugo with a fast, clean theme (PaperMod or Hugo-Anubis2).
- Wire Cloudflare Pages to deploy on push to `main`.
- Add the FTC disclosure component to the theme.
- Submit sitemap to Google Search Console + Bing Webmaster.
- Manually trigger one post through the pipeline. Hand-edit it before publishing — we need to know what "good output" looks like before automating quality control.

**Exit criteria:** one post is live, indexed, and includes a working affiliate link.

---

## Phase 2 — Automation (Weeks 3–4)

**Goal:** unattended daily publishing.

```
[ topic queue ] → [ generator ] → [ affiliate inject ] → [ publish ] → [ git commit ] → [ deploy ]
        ↑                                                                        │
        └─────────────── GitHub Actions cron (1x/day) ──────────────────────────┘
```

- Implement `topics.py`: read from `topics.yaml`, pop the next topic, mark consumed.
- Implement `affiliate.py`: regex-based product mention detection → Amazon PA-API or simple search-link template with affiliate tag.
- Add `MAX_DAILY_USD` cost projection check.
- GitHub Actions workflow on cron, with `ANTHROPIC_API_KEY` and `AMAZON_ASSOCIATE_TAG` as secrets.
- Job timeout: 15 min. Concurrency: 1 (so a slow run doesn't stack).

**Exit criteria:** 7 days of unattended runs, no manual intervention, all posts pass the disclosure check, total spend < $5.

---

## Phase 3 — Quality & SEO (Month 2)

**Goal:** posts start ranking, not just publishing.

```
                ┌─→ outline pass (Haiku) ─┐
[ topic ] ──────┤                         ├──→ draft ──→ editorial pass (Sonnet on high-CPC) ──→ publish
                └─→ SERP analysis stub ───┘
```

- Add a SERP analysis step: scrape top 3 results (free), feed structure into the outline prompt.
- Add internal linking: when publishing, scan existing posts for relevant anchors.
- A/B test Haiku-only vs. Haiku-draft + Sonnet-edit on a 50/50 split. Compare CTR after 30 days.
- Plug in Plausible / GA4. Wire affiliate click tracking via outbound link events.

**Exit criteria:** ≥30% of posts ≥30 days old have at least one Search Console impression. ≥10% have at least one click.

---

## Phase 4 — Scale what works, kill what doesn't (Month 3+)

**Goal:** stop publishing into the void.

```
weekly:  [ pull GSC + affiliate data ] → [ winners list ] → [ losers list ]
                                                ↓                  ↓
                                       expand cluster        cut from queue
```

- Weekly cron job (Sundays) generates a report:
  - Top 10 posts by clicks, top 10 by affiliate revenue, bottom 10 by impressions.
  - Suggests cluster expansions for winners (related long-tail keywords).
  - Suggests deletions for posts with <5 sessions after 90 days.
- Human reviews the report (15 min/week). Approves expansions and deletions.
- Add a second niche. Don't add a third until the first two are profitable.

**Exit criteria:** at least one niche is producing ≥$50/mo. Weekly human time is still ≤2 hrs.

---

## Phase 5 — Diversify revenue (Month 6+)

**Goal:** don't be one Amazon policy change away from zero.

- Apply to Impact / ShareASale for higher-paying programs in proven niches.
- Add an email capture (single best post per niche → newsletter signup).
- Once a niche hits 10k pageviews/mo, apply to Ezoic for display ads.
- Once newsletter ≥1k engaged subs, sell sponsor slots.

**Exit criteria:** Amazon is <50% of revenue. At least 3 active revenue streams.

---

## Storyboard — daily run (the loop)

```
                 ┌──────────────────────────────────┐
                 │         GitHub Actions cron       │
                 │          (06:00 UTC daily)        │
                 └──────────────┬───────────────────┘
                                │
                                ▼
        ┌────────────────────────────────────────────┐
        │  scripts/run_daily.py                      │
        │  1. load config, check MAX_DAILY_USD       │
        │  2. topics.next()  →  one topic            │
        │  3. generator.draft(topic)                 │
        │     ├── system prompt (cached)             │
        │     ├── Haiku 4.5                          │
        │     └── outline → sections → assemble      │
        │  4. affiliate.inject(draft)                │
        │     └── enforce FTC disclosure block       │
        │  5. publisher.write(post)                  │
        │     └── site/content/posts/<slug>.md       │
        │  6. log cost + cache_hit_rate              │
        └──────────────┬─────────────────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────┐
        │  git commit + push (by Action)   │
        └──────────────┬───────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────┐
        │  Cloudflare Pages auto-deploy    │
        └──────────────┬───────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────┐
        │  Google indexes (eventually)     │
        └──────────────────────────────────┘
```

---

## Decision log (the "why not")

- **Why static site, not WordPress?** Free hosting, no plugin attack surface, no DB, builds are deterministic from source. WordPress only wins if non-technical authors are involved.
- **Why Hugo, not Astro/Next?** Single binary, fastest builds, plenty of affiliate-friendly themes. Astro is fine if you want React components in posts; we don't.
- **Why Haiku 4.5, not Sonnet by default?** Cost. At ~$0.05/article we can publish 30/month for the price of a sandwich. Sonnet only justifies its cost on already-ranking, high-CPC posts.
- **Why GitHub Actions, not a VPS?** Free, no patching, no uptime ops. The job runs once a day for <2 minutes — paying for an always-on box is silly.
- **Why no AdSense early?** Display ads kill affiliate CTR and pay almost nothing under 10k pageviews. Wasted real estate.
- **Why no paid ads?** "Mostly passive income" and "running paid ads" are mutually exclusive. Paid ads is a different business.
- **Why a `MAX_DAILY_USD` check?** A bug in the prompt loop or cache miss cascade can 10× cost overnight. The check is the difference between "oops, $1.50 wasted" and "oops, rent."
