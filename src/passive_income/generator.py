from __future__ import annotations

from dataclasses import dataclass

from anthropic import Anthropic

from .config import Config
from .topics import Topic

SYSTEM_PROMPT = """You are a senior editor writing long-form, buyer-intent product guides.

Hard requirements for every article you produce:
- Length: at least 1500 words.
- Open with a 2-3 sentence summary that directly answers the search query.
- Include a comparison table when the topic is "best X" or "X vs Y".
- Each product recommendation needs: who it's for, the trade-off, and an honest weakness.
- Use H2/H3 structure. No filler subheads ("In conclusion", "Final thoughts" is fine).
- No hallucinated specs. If unsure about a number, use the qualitative claim instead.
- End with a short FAQ (3-5 questions) targeting related long-tail queries.
- Write in second person, plain language, no marketing fluff.

Output format: Markdown only. Begin with YAML front matter:
---
title: "..."
description: "..."   # 140-160 chars, includes the primary keyword
date: <ISO 8601>
niche: "..."
keyword: "..."
---

Then the article body."""


@dataclass
class GeneratedPost:
    markdown: str
    input_tokens: int
    cached_input_tokens: int
    output_tokens: int

    def cost_usd(self, model: str) -> float:
        # Rough Haiku 4.5 pricing; update if the model changes.
        if "haiku" in model:
            in_rate, cached_rate, out_rate = 1.0, 0.10, 5.0  # $ per 1M
        else:
            in_rate, cached_rate, out_rate = 3.0, 0.30, 15.0
        billed_input = self.input_tokens - self.cached_input_tokens
        return (
            billed_input * in_rate
            + self.cached_input_tokens * cached_rate
            + self.output_tokens * out_rate
        ) / 1_000_000


def draft(topic: Topic, cfg: Config, *, dry_run: bool = False) -> GeneratedPost:
    if dry_run:
        return GeneratedPost(
            markdown=_dry_run_markdown(topic),
            input_tokens=0,
            cached_input_tokens=0,
            output_tokens=0,
        )

    if not cfg.anthropic_api_key:
        raise RuntimeError("ANTHROPIC_API_KEY not set")

    client = Anthropic(api_key=cfg.anthropic_api_key)
    user_msg = (
        f"Write the article for the keyword: {topic.keyword!r}\n"
        f"Niche: {topic.niche}\n"
        f"Notes: {topic.notes or 'none'}"
    )

    resp = client.messages.create(
        model=cfg.draft_model,
        max_tokens=8000,
        system=[
            {
                "type": "text",
                "text": SYSTEM_PROMPT,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[{"role": "user", "content": user_msg}],
    )

    body = "".join(b.text for b in resp.content if b.type == "text")
    usage = resp.usage
    return GeneratedPost(
        markdown=body,
        input_tokens=usage.input_tokens,
        cached_input_tokens=getattr(usage, "cache_read_input_tokens", 0) or 0,
        output_tokens=usage.output_tokens,
    )


def _dry_run_markdown(topic: Topic) -> str:
    return (
        "---\n"
        f'title: "DRY RUN — {topic.keyword}"\n'
        f'description: "Stub article for {topic.keyword}."\n'
        'date: 2026-01-01T00:00:00Z\n'
        f'niche: "{topic.niche}"\n'
        f'keyword: "{topic.keyword}"\n'
        "---\n\n"
        f"# {topic.keyword.title()}\n\n"
        "_This is a dry-run placeholder. No API call was made._\n"
    )
