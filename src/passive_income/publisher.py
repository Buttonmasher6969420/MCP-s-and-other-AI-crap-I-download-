from __future__ import annotations

from pathlib import Path

from slugify import slugify

from .affiliate import has_disclosure


class DisclosureMissingError(RuntimeError):
    """Raised when a post is missing the FTC affiliate disclosure block."""


def publish(markdown: str, *, keyword: str, site_dir: Path, dry_run: bool = False) -> Path:
    if not has_disclosure(markdown):
        raise DisclosureMissingError(
            f"Refusing to publish {keyword!r}: no affiliate disclosure found."
        )

    posts_dir = site_dir / "content" / "posts"
    target = posts_dir / f"{slugify(keyword)}.md"

    if dry_run:
        return target

    posts_dir.mkdir(parents=True, exist_ok=True)
    if target.exists():
        # idempotent: don't overwrite an existing post
        return target
    target.write_text(markdown)
    return target
