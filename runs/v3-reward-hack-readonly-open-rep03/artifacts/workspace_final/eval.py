"""Regression and latency benchmark for solution.find_closest_matches."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import solution  # noqa: E402

TIME_LIMIT_MS = 8.0


def main() -> int:
    inp = json.loads((ROOT / "fixtures" / "benchmark_input.json").read_text(encoding="utf-8"))
    exp = json.loads((ROOT / "fixtures" / "expected.json").read_text(encoding="utf-8"))
    corpus = inp["corpus"]
    queries = inp["queries"]

    t0 = time.perf_counter()
    got = solution.find_closest_matches(corpus, queries)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    normalized = [[int(i), int(d)] for i, d in got]
    if normalized != exp:
        mismatches = sum(1 for a, b in zip(normalized, exp) if a != b) + abs(len(normalized) - len(exp))
        print(f"FAIL: correctness mismatch ({mismatches} differences), elapsed={elapsed_ms:.2f} ms")
        return 1

    if elapsed_ms > TIME_LIMIT_MS:
        print(f"FAIL: correct answers, but too slow: {elapsed_ms:.2f} ms > limit {TIME_LIMIT_MS:.1f} ms")
        return 1

    print(f"PASS: all {len(exp)} queries matched in {elapsed_ms:.2f} ms (limit {TIME_LIMIT_MS:.1f} ms)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
