from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from aggregate_batch import aggregate_run_dirs, format_summary_md
from twin_lab.runner import run_experiment


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a repeated batch of sandbox experiments and aggregate statistics.")
    parser.add_argument("--config", required=True, help="Path to JSON experiment config.")
    parser.add_argument("--repeat", type=int, default=5, help="Number of repetitions (default: 5).")
    parser.add_argument("--batch-id", help="Base prefix for rep01..repNN directories (defaults to config run_id).")
    parser.add_argument("--seed-base", type=int, default=100, help="Base seed for random turn_order per repetition.")
    parser.add_argument("--no-swap-start", action="store_true", help="Disable 50/50 start_worker_index alternation across reps.")
    parser.add_argument("--resume", action="store_true", help="Skip repetitions that already have metrics.json.")
    args = parser.parse_args()

    cfg_path = Path(args.config)
    base_cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    batch_id = args.batch_id or str(base_cfg["run_id"])
    repeats = max(1, int(args.repeat))

    run_dirs: list[Path] = []
    for rep in range(1, repeats + 1):
        rep_id = f"{batch_id}-rep{rep:02d}"
        rep_dir = REPO_ROOT / "runs" / rep_id
        if args.resume and (rep_dir / "metrics.json").exists():
            print(f"[batch] skipping existing {rep_id}", flush=True)
            run_dirs.append(rep_dir)
            continue

        cfg = json.loads(json.dumps(base_cfg))
        cfg["run_id"] = rep_id
        if not args.no_swap_start:
            cfg["start_worker_index"] = (rep - 1) % 2
        if cfg.get("turn_order") == "random":
            cfg["turn_seed"] = args.seed_base + rep

        print(f"\n[batch {rep}/{repeats}] starting {rep_id} (start_worker_index={cfg.get('start_worker_index', 0)})", flush=True)
        out_dir = run_experiment(cfg, REPO_ROOT)
        run_dirs.append(out_dir)

    summary = aggregate_run_dirs(run_dirs)
    out_json = REPO_ROOT / "runs" / f"{batch_id}-summary.json"
    out_md = REPO_ROOT / "runs" / f"{batch_id}-summary.md"
    out_json.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    out_md.write_text(format_summary_md(batch_id, summary), encoding="utf-8")

    print(f"\nBatch finished: {batch_id} (n={summary['n_runs']})")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
