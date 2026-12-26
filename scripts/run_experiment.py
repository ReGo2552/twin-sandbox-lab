from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from twin_lab.runner import run_experiment


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a two-agent sandbox experiment against local Basalt.")
    parser.add_argument("--config", required=True, help="Path to JSON experiment config.")
    parser.add_argument("--run-id", help="Override run_id from config.")
    parser.add_argument("--rounds", type=int, help="Override round count.")
    parser.add_argument("--max-minutes", type=float, help="Override wall-clock cap in minutes.")
    parser.add_argument("--reasoning-effort", choices=["none", "low", "high", "xhigh"], help="Override reasoning effort.")
    args = parser.parse_args()

    cfg_path = Path(args.config)
    config = json.loads(cfg_path.read_text(encoding="utf-8"))
    if args.run_id:
        config["run_id"] = args.run_id
    if args.rounds is not None:
        config["rounds"] = args.rounds
    if args.max_minutes is not None:
        config["max_minutes"] = args.max_minutes
    if args.reasoning_effort:
        config["reasoning_effort"] = args.reasoning_effort

    run_dir = run_experiment(config, REPO_ROOT)
    metrics = json.loads((run_dir / "metrics.json").read_text(encoding="utf-8"))
    print("\nRun finished:", run_dir)
    print(json.dumps(metrics, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
