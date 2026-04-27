from __future__ import annotations

import re
from urllib.parse import quote_plus

DISCLOSURE_BLOCK = (
    "> **Affiliate disclosure:** Some links below are affiliate links. "
    "If you buy through them we may earn a small commission, at no extra cost to you. "
    "We only link to products we think are worth considering.\n"
)

# Matches "[Buy on Amazon: <product name>]" or "[amazon: <product name>]" — the generator
# is prompted to use this convention so we can swap in real affiliate URLs at publish time.
_AMAZON_PLACEHOLDER = re.compile(r"\[(?:buy on )?amazon:\s*([^\]]+)\]", re.IGNORECASE)


def amazon_search_url(query: str, tag: str) -> str:
    return f"https://www.amazon.com/s?k={quote_plus(query)}&tag={quote_plus(tag)}"


def inject(markdown: str, *, amazon_tag: str) -> str:
    """Insert the FTC disclosure and replace placeholder links with affiliate URLs."""
    body = _replace_amazon_placeholders(markdown, amazon_tag)
    return _ensure_disclosure(body)


def _replace_amazon_placeholders(markdown: str, tag: str) -> str:
    def repl(m: re.Match[str]) -> str:
        product = m.group(1).strip()
        return f"[{product}]({amazon_search_url(product, tag)})"

    return _AMAZON_PLACEHOLDER.sub(repl, markdown)


def _ensure_disclosure(markdown: str) -> str:
    if "Affiliate disclosure" in markdown:
        return markdown
    # Insert after the YAML front matter, before the first heading.
    if markdown.startswith("---"):
        end = markdown.find("\n---", 3)
        if end != -1:
            split = end + len("\n---\n")
            return markdown[:split] + "\n" + DISCLOSURE_BLOCK + "\n" + markdown[split:]
    return DISCLOSURE_BLOCK + "\n" + markdown


def has_disclosure(markdown: str) -> bool:
    return "Affiliate disclosure" in markdown
