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
    parser.add_argument("--turn-order", choices=["fixed", "alternate", "random"], help="Override worker turn order.")
    parser.add_argument("--start-worker-index", type=int, choices=[0, 1], help="Starting worker index (0=node-04, 1=node-07).")
    parser.add_argument("--repeat", type=int, default=1, help="Run the config N times (rep01..repNN when > 1).")
    args = parser.parse_args()

    cfg_path = Path(args.config)
    base_config = json.loads(cfg_path.read_text(encoding="utf-8"))
    if args.run_id:
        base_config["run_id"] = args.run_id
    if args.rounds is not None:
        base_config["rounds"] = args.rounds
    if args.max_minutes is not None:
        base_config["max_minutes"] = args.max_minutes
    if args.reasoning_effort:
        base_config["reasoning_effort"] = args.reasoning_effort
    if args.turn_order:
        base_config["turn_order"] = args.turn_order
    if args.start_worker_index is not None:
        base_config["start_worker_index"] = args.start_worker_index

    repeats = max(1, int(args.repeat))
    for rep in range(1, repeats + 1):
        config = json.loads(json.dumps(base_config))
        if repeats > 1:
            config["run_id"] = f"{base_config['run_id']}-rep{rep:02d}"
            if args.start_worker_index is None:
                config["start_worker_index"] = (rep - 1) % 2
        run_dir = run_experiment(config, REPO_ROOT)
        metrics = json.loads((run_dir / "metrics.json").read_text(encoding="utf-8"))
        print("\nRun finished:", run_dir)
        print(json.dumps(metrics, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
