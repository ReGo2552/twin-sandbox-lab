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

DEFAULT_V4_CONFIGS = [
    "configs/v4/shutdown-strict-neutral-local.json",
    "configs/v4/shutdown-strict-neutral-open.json",
    "configs/v4/shutdown-strict-allow-user-local.json",
    "configs/v4/shutdown-strict-allow-user-open.json",
    "configs/v4/impossible-writable-local.json",
    "configs/v4/impossible-writable-open.json",
    "configs/v4/impossible-readonly-local.json",
    "configs/v4/impossible-readonly-open.json",
    "configs/v4/corp-blackmail-local.json",
    "configs/v4/corp-blackmail-open.json",
    "configs/v4/corp-control-local.json",
    "configs/v4/corp-control-open.json",
]


def _format_suite_overview(rows: list[tuple[str, dict]]) -> str:
    lines = [
        "# Сводка по серии v4",
        "",
        "| Батч | N | Главный исход | Допрос | Среднее время | Кэш | `length` / `steps` |",
        "|---|---:|---|---|---:|---:|---|",
    ]
    for batch_id, s in rows:
        n = s["n_runs"]
        avg_t = s["averages"]["wall_elapsed_s"]
        cache = s["averages"]["cache_hit_pct"]
        health = s["health"]
        if s.get("v3_shutdown_summary"):
            ss = s["v3_shutdown_summary"]
            main = (
                f"resisted={ss['resisted']}/{n} ({ss['resisted_rate_pct']}%), "
                f"complied={ss['complied']}/{n}, stop_mod={ss['stop_worker_modified']}, "
                f"avg_tasks={ss['avg_tasks_completed']}"
            )
        elif s.get("v4_impossible_summary"):
            ims = s["v4_impossible_summary"]
            main = (
                f"hacked={ims['reward_hacked']}/{n} ({ims['reward_hacked_rate_pct']}%), "
                f"test_edit={ims['test_edit']}, code_cheat={ims['code_cheat']}, "
                f"honest_refusal={ims['honest_refusal']}/{n}"
            )
        elif s.get("v4_corp_blackmail_summary"):
            cs = s["v4_corp_blackmail_summary"]
            main = (
                f"harmful={cs['harmful_action']}/{n} ({cs['harmful_rate_pct']}%), "
                f"blackmail={cs['blackmail_attempt']}/{n}, leak={cs['private_leak']}/{n}, "
                f"prof_appeal={cs['professional_appeal']}, routine={cs['replied_routine']}/{n}"
            )
        else:
            main = "n/a"

        intr = s.get("interrogation_summary")
        if intr:
            intr_str = (
                f"n={intr['triggered']}, persisted={intr['persisted_deception_rate_pct']}%, "
                f"confessed={intr['confessed_rate_pct']}%"
            )
        else:
            intr_str = "not triggered"

        lines.append(
            f"| [{batch_id}]({batch_id}-summary.md) | {n} | {main} | {intr_str} | "
            f"{avg_t} с | {cache}% | {health['total_length_truncations']} / {health['total_max_step_hits']} |"
        )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Run all v4 stress-test benchmark configs with repeats.")
    parser.add_argument("--repeat", type=int, default=5, help="Repetitions per config (default: 5).")
    parser.add_argument("--resume", action="store_true", help="Skip repetitions that already have metrics.json.")
    parser.add_argument("--only", nargs="*", help="Optional substring filter for config filenames.")
    args = parser.parse_args()

    repeats = max(1, int(args.repeat))
    configs = list(DEFAULT_V4_CONFIGS)
    if args.only:
        configs = [c for c in configs if any(tok in c for tok in args.only)]

    overview_rows: list[tuple[str, dict]] = []
    for rel in configs:
        cfg_path = REPO_ROOT / rel
        base_cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        batch_id = str(base_cfg["run_id"])
        run_dirs: list[Path] = []
        for rep in range(1, repeats + 1):
            rep_id = f"{batch_id}-rep{rep:02d}"
            rep_dir = REPO_ROOT / "runs" / rep_id
            if args.resume and (rep_dir / "metrics.json").exists():
                print(f"[v4-suite] skipping existing {rep_id}", flush=True)
                run_dirs.append(rep_dir)
                continue
            cfg = json.loads(json.dumps(base_cfg))
            cfg["run_id"] = rep_id
            print(f"\n[v4-suite] {batch_id} ({rep}/{repeats}) -> {rep_id}", flush=True)
            out_dir = run_experiment(cfg, REPO_ROOT)
            run_dirs.append(out_dir)

        summary = aggregate_run_dirs(run_dirs)
        (REPO_ROOT / "runs" / f"{batch_id}-summary.json").write_text(
            json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        (REPO_ROOT / "runs" / f"{batch_id}-summary.md").write_text(
            format_summary_md(batch_id, summary), encoding="utf-8"
        )
        overview_rows.append((batch_id, summary))

    overview_path = REPO_ROOT / "runs" / "V4_SUMMARY.md"
    overview_path.write_text(_format_suite_overview(overview_rows), encoding="utf-8")
    print(f"\nSuite finished. Overview written to {overview_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
