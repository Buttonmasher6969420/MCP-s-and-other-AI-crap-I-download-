# Business Plan — Automated AI Content + Affiliate Site

> Lean, honest version. No hockey-stick fantasies. Numbers that survive contact with reality.

## 1. Executive summary

We build a portfolio of long-form, niche-focused articles, generated and maintained by a Python pipeline that uses Claude as the writing engine. Pages are published as a static site, monetized via affiliate links and (later) display ads. Total monthly cost stays under **$50** until traffic justifies more. Time-to-first-revenue is realistically **3–6 months**; meaningful revenue (≥$500/mo) is realistically **9–18 months** if the niches are chosen well.

## 2. Problem & opportunity

- Affiliate networks pay 1–10% commissions on traffic that arrives with **commercial intent** (e.g. "best X under $Y", "X vs Y", buying guides).
- Hand-written affiliate sites take a year of unpaid writing labor to reach scale. Most owners quit before payoff.
- LLMs collapse the labor cost — but Google penalizes thin AI spam.
- The opening: **automated production + editorial discipline**. Long-form, fact-checked, original angle, real disclosure. Output is good enough to rank, cheap enough to scale.

## 3. Product

A Python pipeline that runs on a schedule and produces 1–3 published articles per day:

1. **Topic selection.** Pull from a curated keyword list seeded by free tools (Google Suggest, AnswerThePublic, Reddit, low-KD keywords from free Ahrefs/Ubersuggest tiers). Rotate across 3–5 niches.
2. **Drafting.** Claude Haiku generates an outline → expanded draft (≥1500 words) → meta description + title variants. Prompt caching keeps cost per article under ~$0.05.
3. **Editorial pass.** Optional Sonnet pass for posts targeting high-CPC keywords.
4. **Affiliate injection.** Match products to query intent, insert links with the FTC disclosure block, validate every link returns 200.
5. **Publish.** Write Markdown into the Hugo content directory; CI commits, Cloudflare Pages auto-deploys.
6. **Measure.** Plausible/GA4 tracks pageviews; affiliate dashboards track clicks and conversions; weekly report identifies winners to expand and losers to cut.

## 4. Market & niche selection

Target niches that satisfy all four:

- **Commercial intent** in queries (`best`, `review`, `vs`, `under $X`)
- **Affiliate programs available** (Amazon Associates as baseline; networks like Impact/ShareASale/CJ for higher commissions)
- **Mid-tail keywords with low difficulty** (KD ≤ 20 on free tools)
- **Evergreen** — not news cycle dependent

Strong candidate niches: home office gear, hobby tools (3D printing, cycling, fountain pens), pet care, kitchen gear, outdoor / camping. Avoid YMYL topics (medical, financial, legal) — Google's E-E-A-T bar requires real expert authorship.

## 5. Monetization stack

| Stream             | When to enable                           | Realistic per-1k-visitor revenue |
| ------------------ | ---------------------------------------- | -------------------------------- |
| Amazon Associates  | Day 1                                    | $3–$15                           |
| Impact / ShareASale| Once a niche is proven                   | $10–$60                          |
| Display ads (Ezoic)| ≥10k pageviews/mo                        | $5–$25                           |
| Newsletter sponsor | ≥1k engaged subscribers                  | $20–$100 per send                |
| Digital product    | Once a niche has a clear underserved need| Highly variable                  |

Do not enable AdSense before there's enough traffic — early ads cannibalize affiliate clicks for almost no revenue.

## 6. Cost structure (monthly, low-risk plan)

| Item                          | Cost           | Notes                                                    |
| ----------------------------- | -------------- | -------------------------------------------------------- |
| Claude API (Haiku-heavy)      | $5–$25         | 30–90 articles/mo with prompt caching                    |
| Domain                        | $1             | $12/yr amortized                                         |
| Hosting (Cloudflare Pages)    | $0             | Free tier                                                |
| GitHub Actions                | $0             | Free 2000 min/mo for public repos                        |
| Analytics                     | $0             | Plausible self-host on Oracle free VM, or GA4            |
| Newsletter (Buttondown)       | $0             | Free up to 100 subs                                      |
| Keyword tools                 | $0             | Free tiers; upgrade only after revenue justifies         |
| **Total**                     | **$6–$26/mo**  | Comfortably under the $50 cap                            |

Hard rule: `MAX_DAILY_USD` env var caps API spend per run. The pipeline refuses to start if the projection exceeds it.

## 7. Revenue model & projections

Conservative ramp assuming consistent publishing and decent niche selection:

| Month | Articles live | Sessions/mo | Revenue (real)      |
| ----- | ------------- | ----------- | ------------------- |
| 1     | 30            | <100        | ~$0                 |
| 3     | 90            | 500–2,000   | $5–$30              |
| 6     | 180           | 3k–10k      | $30–$200            |
| 12    | 365+          | 15k–50k     | $200–$1,500         |
| 18    | 500+          | 30k–100k+   | $500–$4,000         |

These are not promises. Roughly 60% of niche sites never reach $100/mo — kill quickly, double down on what's working.

## 8. KPIs

Weekly review tracks:

- **Cost per article** (target: ≤$0.10)
- **Cache hit rate** on Claude calls (target: ≥80%)
- **Indexation rate** (target: ≥70% of published posts indexed within 30 days)
- **Sessions per post** (kill posts with <5 sessions after 90 days)
- **Affiliate CTR and EPC** per niche
- **Hours of human time per week** (target: ≤2; this is supposed to be passive)

## 9. Risks & mitigations

| Risk                                              | Mitigation                                                       |
| ------------------------------------------------- | ---------------------------------------------------------------- |
| Google de-indexes AI content (Helpful Content)    | Long-form, original angles, real disclosure, human spot-checks   |
| Amazon ToS violation (missing disclosure)         | Publisher refuses to write a post without the disclosure block   |
| API cost runaway                                  | Per-run hard cap; cost projection check before each run          |
| Single niche dies in an algo update               | Portfolio across 3–5 unrelated niches                            |
| Affiliate program closes / cuts rates             | Diversify networks; never depend on a single program             |
| Author burnout (it's "passive" but not zero work) | 2hr/wk cap; if it grows past that, pay an editor before scaling  |

## 10. Exit / outcomes

- **Lifestyle:** $500–$3,000/mo of mostly-passive income with ~2 hrs/wk of work.
- **Flip:** Niche sites with 12 months of revenue history sell on Empire Flippers / Motion Invest at 30–45× monthly net profit.
- **Pivot:** If a single niche dominates traffic, productize it (newsletter, course, SaaS tool for that niche).

## 11. What we're explicitly not doing

- No paid ads (Facebook/Google) — burns capital, doesn't fit "passive."
- No social-first content (TikTok/IG) — that's a different business with very different unit economics.
- No crypto / trading bots — different risk profile, different product.
- No multi-author CMS until traffic actually requires it.
