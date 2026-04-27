"""Entry point invoked by GitHub Actions cron.

Runs one iteration of the pipeline. Idempotent: re-running the same day is safe.
"""

from __future__ import annotations

import sys

from passive_income.pipeline import main

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
