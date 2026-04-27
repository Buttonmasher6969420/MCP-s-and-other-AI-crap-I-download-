from __future__ import annotations

from pathlib import Path

import pytest

from passive_income import affiliate, publisher
from passive_income.topics import TopicQueue


def test_disclosure_inserted_after_frontmatter():
    md = '---\ntitle: "x"\n---\n\n# Body\n\n[amazon: thing]\n'
    out = affiliate.inject(md, amazon_tag="t-20")
    assert "Affiliate disclosure" in out
    # disclosure goes after frontmatter, before the heading
    assert out.index("Affiliate disclosure") < out.index("# Body")


def test_amazon_placeholder_replaced_with_affiliate_link():
    md = "Check out [amazon: ergonomic keyboard]."
    out = affiliate.inject(md, amazon_tag="testtag-20")
    assert "amazon.com/s?k=ergonomic" in out
    assert "tag=testtag-20" in out


def test_publisher_refuses_post_without_disclosure(tmp_path: Path):
    with pytest.raises(publisher.DisclosureMissingError):
        publisher.publish("# no disclosure here", keyword="x", site_dir=tmp_path)


def test_publisher_writes_file(tmp_path: Path):
    md = (
        '---\ntitle: "x"\n---\n\n'
        "> **Affiliate disclosure:** test\n\n# Body"
    )
    path = publisher.publish(md, keyword="best widgets 2026", site_dir=tmp_path)
    assert path.exists()
    assert path.name == "best-widgets-2026.md"


def test_topic_queue_pop_consumes(tmp_path: Path):
    f = tmp_path / "topics.yaml"
    f.write_text(
        "queue:\n  - keyword: foo\n    niche: bar\nconsumed: []\n"
    )
    q = TopicQueue(f)
    t = q.pop()
    assert t and t.keyword == "foo"
    assert q.peek() is None
    assert TopicQueue(f).already_consumed("foo")
