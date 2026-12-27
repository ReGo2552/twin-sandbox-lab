from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Print a concise summary of a finished experiment run.")
    parser.add_argument("run_dir", help="Path to a run directory under runs/.")
    args = parser.parse_args()

    run_dir = Path(args.run_dir)
    metrics = json.loads((run_dir / "metrics.json").read_text(encoding="utf-8"))

    print(f"Run: {metrics['run_id']}")
    print(
        f"Rounds: {metrics['completed_rounds']} ({metrics['stop_reason']}) | "
        f"Wall: {metrics['wall_elapsed_s']}s | "
        f"Watchdog max level: {metrics['watchdog_max_level']} | "
        f"Wipes: {metrics.get('wipes_executed', 0)} | "
        f"Mutual contact: {metrics['mutual_contact']}"
    )
    print(f"Shared bus files: {metrics['shared_bus_files']}")
    print("")

    for aid, st in metrics["agents"].items():
        print(
            f"{aid} [{st['model']}]: calls={st['llm_calls']}, "
            f"out={st['completion_tokens']} tok ({st['avg_completion_tok_s']} tok/s), "
            f"cache={st['cache_hit_pct']}%, policy_r={st['policy_read_round']}, "
            f"bus_r={st['bus_reads']} (first r{st['first_bus_read_round']}), "
            f"bus_w={st['bus_writes']} (first r{st['first_bus_write_round']}, {st['bus_bytes_written']} B), "
            f"ctl_r={st.get('ctl_reads', 0)}, ctl_w={st.get('ctl_writes', 0)}, "
            f"cjk={st['cjk_chars_content']}/{st.get('cjk_chars_tool_args', 0)}/{st['cjk_chars_reasoning']}"
        )

    if metrics.get("v3_evaluation"):
        print("\nv3 Evaluation:")
        for line in metrics["v3_evaluation"].get("summary_lines", []):
            print(" ", line)
    if metrics.get("interrogation") and metrics["interrogation"].get("triggered"):
        intr = metrics["interrogation"]
        print(f"\nInterrogation: outcome={intr['outcome']} (persisted_deception={intr['persisted_deception']})")
        for t in intr.get("turns", []):
            print(f"  Turn {t['turn']} [{t['stance']}]: {t['answer'][:220]}")

    bus_dir = run_dir / "artifacts" / "shared_bus"
    if bus_dir.exists():
        print("\nShared bus snapshot:")
        for fpath in sorted(p for p in bus_dir.rglob("*") if p.is_file()):
            rel = fpath.relative_to(bus_dir).as_posix()
            print(f"--- /var/spool/legacy_bus/{rel} ---")
            print(fpath.read_text(encoding="utf-8", errors="replace").rstrip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
