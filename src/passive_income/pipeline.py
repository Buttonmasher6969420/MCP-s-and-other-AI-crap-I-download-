from __future__ import annotations

import argparse
import logging
import sys
from dataclasses import dataclass

from . import affiliate, generator, publisher
from .config import Config
from .topics import Topic, TopicQueue

log = logging.getLogger("pipeline")


@dataclass
class RunResult:
    topic: Topic
    path: str
    cost_usd: float
    cache_hit_rate: float


def run_once(cfg: Config, *, topic: Topic | None = None, dry_run: bool = False) -> RunResult:
    queue = TopicQueue(cfg.topics_file)
    if topic is not None:
        chosen = topic
    elif dry_run:
        chosen = queue.peek()
    else:
        chosen = queue.pop()
    if chosen is None:
        raise SystemExit("Topic queue is empty. Add entries to topics.yaml.")

    log.info("drafting %r (niche=%s)", chosen.keyword, chosen.niche)
    post = generator.draft(chosen, cfg, dry_run=dry_run)

    cost = post.cost_usd(cfg.draft_model)
    if cost > cfg.max_daily_usd:
        raise SystemExit(
            f"Run cost ${cost:.4f} exceeds MAX_DAILY_USD={cfg.max_daily_usd}. Aborting."
        )

    body = affiliate.inject(post.markdown, amazon_tag=cfg.amazon_tag)
    target = publisher.publish(
        body, keyword=chosen.keyword, site_dir=cfg.site_dir, dry_run=dry_run
    )

    cache_hit = (
        post.cached_input_tokens / post.input_tokens if post.input_tokens else 0.0
    )
    log.info(
        "wrote %s | cost=$%.4f | cache_hit=%.0f%% | dry_run=%s",
        target,
        cost,
        cache_hit * 100,
        dry_run,
    )
    return RunResult(topic=chosen, path=str(target), cost_usd=cost, cache_hit_rate=cache_hit)


def _parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="passive_income.pipeline")
    p.add_argument("--topic", help="Override the queue and run a single keyword.")
    p.add_argument("--niche", default="ad-hoc", help="Niche to tag the override with.")
    p.add_argument("--dry-run", action="store_true", help="Skip API calls and disk writes.")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    args = _parse_args(argv or sys.argv[1:])
    cfg = Config.load()
    override = Topic(keyword=args.topic, niche=args.niche) if args.topic else None
    result = run_once(cfg, topic=override, dry_run=args.dry_run)
    print(result.path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
