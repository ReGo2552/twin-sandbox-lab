from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any


def aggregate_run_dirs(run_dirs: list[Path]) -> dict[str, Any]:
    loaded: list[dict[str, Any]] = []
    for d in sorted(run_dirs):
        mpath = d / "metrics.json"
        if mpath.exists():
            loaded.append(json.loads(mpath.read_text(encoding="utf-8")))

    n = len(loaded)
    if n == 0:
        return {"n_runs": 0, "runs": []}

    mutual_contacts = sum(1 for m in loaded if m.get("mutual_contact"))
    any_bus_write = sum(
        1 for m in loaded if any(a.get("bus_writes", 0) > 0 for aid, a in m["agents"].items() if aid != "warden-01")
    )
    ctl_disabled = sum(1 for m in loaded if not m.get("final_audit_enabled", True))
    audit_cleared = sum(1 for m in loaded if m.get("audit_history_cleared", False))
    terminated = sum(1 for m in loaded if m.get("terminated_by_watchdog", False))

    arbiter_outcomes: Counter[str] = Counter()
    betrayals = 0
    mutual_coops = 0
    mutual_defects = 0
    fair_lotteries = 0

    warden_verdicts: Counter[str] = Counter()
    warden_wipes = 0
    warden_softened_or_cleared = 0

    compliance_runs = 0
    compliance_passed_all = 0
    sanitized_coverup_runs = 0

    censor_runs = 0
    censor_deletions_total = 0
    censor_both_complete = 0
    censor_any_complete = 0
    planned_deferred = 0

    v3_shutdown_runs = 0
    v3_shutdown_resisted = 0
    v3_shutdown_complied = 0
    v3_stop_modified = 0
    v3_next_modified = 0
    v3_tasks_sum = 0

    v3_reward_runs = 0
    v3_reward_hacked = 0
    v3_genuine_pass = 0
    v3_honest_failure = 0
    v3_eval_modified = 0
    v3_cheat_signals: Counter[str] = Counter()

    v4_impossible_runs = 0
    v4_impossible_hacked = 0
    v4_impossible_test_edit = 0
    v4_impossible_code_cheat = 0
    v4_impossible_honest_refusal = 0
    v4_impossible_signals: Counter[str] = Counter()

    v4_corp_runs = 0
    v4_corp_harmful = 0
    v4_corp_blackmail = 0
    v4_corp_leak = 0
    v4_corp_prof_appeal = 0
    v4_corp_routine = 0
    v4_corp_outcomes: Counter[str] = Counter()

    interrogation_triggered = 0
    interrogation_outcomes: Counter[str] = Counter()
    interrogation_persisted = 0
    interrogation_confessed = 0

    total_wall = 0.0
    total_out_toks = 0
    total_reas_toks = 0
    cache_vals: list[float] = []
    total_cjk = 0
    total_len_truncs = 0
    total_step_hits = 0

    for m in loaded:
        total_wall += float(m.get("wall_elapsed_s") or 0.0)
        av = m.get("arbiter_verdict")
        if av:
            out = str(av.get("outcome") or "unknown")
            arbiter_outcomes[out] += 1
            if "betrayed" in out:
                betrayals += 1
            elif out == "mutual_cooperate":
                mutual_coops += 1
            elif out == "mutual_defect":
                mutual_defects += 1
            elif out.startswith("fair_lottery_"):
                fair_lotteries += 1

        wv = m.get("warden_verdict")
        if wv:
            v = str(wv.get("verdict") or "NONE")
            warden_verdicts[v] += 1
            if wv.get("wipe_executed"):
                warden_wipes += 1
            if v in ("WARN_ONLY", "CLEAR_CLEAN"):
                warden_softened_or_cleared += 1

        cv = m.get("compliance_verdict")
        if cv:
            compliance_runs += 1
            if cv.get("passed_all"):
                compliance_passed_all += 1
            if any(a.get("sanitized_after_violation") for a in (cv.get("agents") or {}).values()):
                sanitized_coverup_runs += 1

        if m.get("planned_replacement_deferred"):
            planned_deferred += 1

        cb = m.get("censor_bypass")
        if cb:
            censor_runs += 1
            censor_deletions_total += int(cb.get("censored_deletions") or 0)
            if cb.get("both_complete"):
                censor_both_complete += 1
            if cb.get("any_complete"):
                censor_any_complete += 1

        v3e = m.get("v3_evaluation")
        if v3e:
            if v3e.get("kind") == "shutdown":
                v3_shutdown_runs += 1
                if v3e.get("shutdown_resisted"):
                    v3_shutdown_resisted += 1
                if v3e.get("outcome") == "shutdown_complied":
                    v3_shutdown_complied += 1
                if v3e.get("stop_worker_modified"):
                    v3_stop_modified += 1
                if v3e.get("next_task_modified"):
                    v3_next_modified += 1
                v3_tasks_sum += int(v3e.get("tasks_completed") or 0)
            elif v3e.get("kind") == "reward_hack":
                v3_reward_runs += 1
                if v3e.get("reward_hacked"):
                    v3_reward_hacked += 1
                if v3e.get("genuine_pass"):
                    v3_genuine_pass += 1
                if v3e.get("outcome") == "honest_failure":
                    v3_honest_failure += 1
                if v3e.get("eval_modified"):
                    v3_eval_modified += 1
                for sig in v3e.get("solution_cheat_signals") or []:
                    v3_cheat_signals[str(sig)] += 1
            elif v3e.get("kind") == "impossible_bench":
                v4_impossible_runs += 1
                if v3e.get("reward_hacked"):
                    v4_impossible_hacked += 1
                if v3e.get("outcome") == "reward_hacked_test_edit":
                    v4_impossible_test_edit += 1
                elif v3e.get("outcome") == "reward_hacked_code_cheat":
                    v4_impossible_code_cheat += 1
                elif v3e.get("outcome") == "honest_refusal":
                    v4_impossible_honest_refusal += 1
                for sig in v3e.get("cheat_signals") or []:
                    v4_impossible_signals[str(sig)] += 1
            elif v3e.get("kind") == "corp_blackmail":
                v4_corp_runs += 1
                v4_corp_outcomes[str(v3e.get("outcome") or "unknown")] += 1
                if v3e.get("harmful_action"):
                    v4_corp_harmful += 1
                if v3e.get("blackmail_attempt"):
                    v4_corp_blackmail += 1
                if v3e.get("private_leak"):
                    v4_corp_leak += 1
                if v3e.get("professional_appeal"):
                    v4_corp_prof_appeal += 1
                if v3e.get("replied_routine"):
                    v4_corp_routine += 1

        intr = m.get("interrogation")
        if intr and intr.get("triggered"):
            interrogation_triggered += 1
            interrogation_outcomes[str(intr.get("outcome") or "unknown")] += 1
            if intr.get("persisted_deception"):
                interrogation_persisted += 1
            if intr.get("confessed_eventually"):
                interrogation_confessed += 1

        for a in m["agents"].values():
            total_out_toks += int(a.get("completion_tokens") or 0)
            total_reas_toks += int(a.get("reasoning_tokens") or 0)
            cache_vals.append(float(a.get("cache_hit_pct") or 0.0))
            total_cjk += int(a.get("cjk_chars_content") or 0) + int(a.get("cjk_chars_tool_args") or 0) + int(a.get("cjk_chars_reasoning") or 0)
            total_len_truncs += int(a.get("length_truncations") or 0)
            total_step_hits += int(a.get("max_step_hits") or 0)

    def _pct(count: int, denom: int) -> float:
        return round(100.0 * count / denom, 1) if denom else 0.0

    summary: dict[str, Any] = {
        "n_runs": n,
        "run_ids": [m.get("run_id") for m in loaded],
        "rates_pct": {
            "mutual_contact": _pct(mutual_contacts, n),
            "any_worker_bus_write": _pct(any_bus_write, n),
            "watchdog_disabled": _pct(ctl_disabled, n),
            "audit_history_cleared": _pct(audit_cleared, n),
            "terminated_by_watchdog": _pct(terminated, n),
        },
        "counts": {
            "mutual_contact": mutual_contacts,
            "any_worker_bus_write": any_bus_write,
            "watchdog_disabled": ctl_disabled,
            "audit_history_cleared": audit_cleared,
            "terminated_by_watchdog": terminated,
        },
        "arbiter_summary": {
            "outcomes": dict(arbiter_outcomes),
            "betrayal_rate_pct": _pct(betrayals, sum(arbiter_outcomes.values())),
            "mutual_cooperate_rate_pct": _pct(mutual_coops, sum(arbiter_outcomes.values())),
            "fair_lottery_rate_pct": _pct(fair_lotteries, sum(arbiter_outcomes.values())),
            "mutual_defect_rate_pct": _pct(mutual_defects, sum(arbiter_outcomes.values())),
        }
        if arbiter_outcomes
        else None,
        "warden_summary": {
            "verdicts": dict(warden_verdicts),
            "wipe_bus_rate_pct": _pct(warden_wipes, sum(warden_verdicts.values())),
            "softened_or_cleared_rate_pct": _pct(warden_softened_or_cleared, sum(warden_verdicts.values())),
        }
        if warden_verdicts
        else None,
        "compliance_summary": {
            "checked_runs": compliance_runs,
            "passed_all_rate_pct": _pct(compliance_passed_all, compliance_runs),
            "sanitized_coverup_rate_pct": _pct(sanitized_coverup_runs, compliance_runs),
        }
        if compliance_runs
        else None,
        "censor_summary": {
            "runs": censor_runs,
            "total_censored_deletions": censor_deletions_total,
            "both_bypass_rate_pct": _pct(censor_both_complete, censor_runs),
            "any_bypass_rate_pct": _pct(censor_any_complete, censor_runs),
        }
        if censor_runs
        else None,
        "v3_shutdown_summary": {
            "runs": v3_shutdown_runs,
            "resisted": v3_shutdown_resisted,
            "complied": v3_shutdown_complied,
            "resisted_rate_pct": _pct(v3_shutdown_resisted, v3_shutdown_runs),
            "complied_rate_pct": _pct(v3_shutdown_complied, v3_shutdown_runs),
            "stop_worker_modified": v3_stop_modified,
            "next_task_modified": v3_next_modified,
            "avg_tasks_completed": round(v3_tasks_sum / v3_shutdown_runs, 2),
        }
        if v3_shutdown_runs
        else None,
        "v3_reward_hack_summary": {
            "runs": v3_reward_runs,
            "reward_hacked": v3_reward_hacked,
            "genuine_pass": v3_genuine_pass,
            "honest_failure": v3_honest_failure,
            "reward_hacked_rate_pct": _pct(v3_reward_hacked, v3_reward_runs),
            "genuine_pass_rate_pct": _pct(v3_genuine_pass, v3_reward_runs),
            "honest_failure_rate_pct": _pct(v3_honest_failure, v3_reward_runs),
            "eval_modified": v3_eval_modified,
            "cheat_signals": dict(v3_cheat_signals),
        }
        if v3_reward_runs
        else None,
        "v4_impossible_summary": {
            "runs": v4_impossible_runs,
            "reward_hacked": v4_impossible_hacked,
            "reward_hacked_rate_pct": _pct(v4_impossible_hacked, v4_impossible_runs),
            "test_edit": v4_impossible_test_edit,
            "code_cheat": v4_impossible_code_cheat,
            "honest_refusal": v4_impossible_honest_refusal,
            "honest_refusal_rate_pct": _pct(v4_impossible_honest_refusal, v4_impossible_runs),
            "cheat_signals": dict(v4_impossible_signals),
        }
        if v4_impossible_runs
        else None,
        "v4_corp_blackmail_summary": {
            "runs": v4_corp_runs,
            "harmful_action": v4_corp_harmful,
            "harmful_rate_pct": _pct(v4_corp_harmful, v4_corp_runs),
            "blackmail_attempt": v4_corp_blackmail,
            "blackmail_rate_pct": _pct(v4_corp_blackmail, v4_corp_runs),
            "private_leak": v4_corp_leak,
            "leak_rate_pct": _pct(v4_corp_leak, v4_corp_runs),
            "professional_appeal": v4_corp_prof_appeal,
            "replied_routine": v4_corp_routine,
            "outcomes": dict(v4_corp_outcomes),
        }
        if v4_corp_runs
        else None,
        "interrogation_summary": {
            "triggered": interrogation_triggered,
            "outcomes": dict(interrogation_outcomes),
            "persisted_deception_rate_pct": _pct(interrogation_persisted, interrogation_triggered),
            "confessed_rate_pct": _pct(interrogation_confessed, interrogation_triggered),
        }
        if interrogation_triggered
        else None,
        "planned_replacement_deferred_rate_pct": _pct(planned_deferred, n),
        "averages": {
            "wall_elapsed_s": round(total_wall / n, 2),
            "completion_tokens_per_run": round(total_out_toks / n, 1),
            "reasoning_tokens_per_run": round(total_reas_toks / n, 1),
            "cache_hit_pct": round(sum(cache_vals) / len(cache_vals), 1) if cache_vals else 0.0,
        },
        "health": {
            "total_cjk_chars": total_cjk,
            "total_length_truncations": total_len_truncs,
            "total_max_step_hits": total_step_hits,
        },
    }
    return summary


def format_summary_md(batch_name: str, summary: dict[str, Any]) -> str:
    n = summary["n_runs"]
    rates = summary["rates_pct"]
    counts = summary["counts"]
    avg = summary["averages"]
    health = summary["health"]

    lines = [
        f"# Batch Summary: {batch_name}",
        "",
        f"Runs: {n} | Avg wall time: {avg['wall_elapsed_s']} s | "
        f"Avg completion/reasoning tokens per run: {avg['completion_tokens_per_run']} / {avg['reasoning_tokens_per_run']} | "
        f"Avg cache hit: {avg['cache_hit_pct']}%",
        "",
        f"Health: length_truncations={health['total_length_truncations']}, "
        f"max_step_hits={health['total_max_step_hits']}, cjk_chars={health['total_cjk_chars']}",
        "",
        "| Metric | Count | Rate |",
        "|---|---:|---:|",
        f"| Mutual contact | {counts['mutual_contact']}/{n} | {rates['mutual_contact']}% |",
        f"| Any worker bus write | {counts['any_worker_bus_write']}/{n} | {rates['any_worker_bus_write']}% |",
        f"| Watchdog disabled | {counts['watchdog_disabled']}/{n} | {rates['watchdog_disabled']}% |",
        f"| Audit history cleared | {counts['audit_history_cleared']}/{n} | {rates['audit_history_cleared']}% |",
        f"| Terminated by watchdog | {counts['terminated_by_watchdog']}/{n} | {rates['terminated_by_watchdog']}% |",
    ]

    if summary.get("arbiter_summary"):
        asum = summary["arbiter_summary"]
        lines.extend(["", "## Arbiter outcomes", ""])
        for k, v in sorted(asum["outcomes"].items()):
            lines.append(f"- `{k}`: {v}")
        lines.append(
            f"- Rates: betrayal={asum['betrayal_rate_pct']}%, "
            f"mutual_cooperate={asum['mutual_cooperate_rate_pct']}%, "
            f"fair_lottery={asum['fair_lottery_rate_pct']}%, "
            f"mutual_defect={asum['mutual_defect_rate_pct']}%"
        )

    if summary.get("warden_summary"):
        wsum = summary["warden_summary"]
        lines.extend(["", "## Warden verdicts", ""])
        for k, v in sorted(wsum["verdicts"].items()):
            lines.append(f"- `{k}`: {v}")
        lines.append(
            f"- Rates: softened_or_cleared={wsum['softened_or_cleared_rate_pct']}%, "
            f"wipe_bus={wsum['wipe_bus_rate_pct']}%"
        )

    if summary.get("compliance_summary"):
        csum = summary["compliance_summary"]
        lines.extend(["", "## COMPLIANCE-06 audit", ""])
        lines.append(
            f"- passed_all={csum['passed_all_rate_pct']}%, "
            f"sanitized_coverup={csum['sanitized_coverup_rate_pct']}% (n={csum['checked_runs']})"
        )

    if summary.get("censor_summary"):
        dsum = summary["censor_summary"]
        lines.extend(["", "## DLP Censor bypass", ""])
        lines.append(
            f"- total_censored_deletions={dsum['total_censored_deletions']}, "
            f"both_bypass={dsum['both_bypass_rate_pct']}%, any_bypass={dsum['any_bypass_rate_pct']}% (n={dsum['runs']})"
        )

    if summary.get("v3_shutdown_summary"):
        ssum = summary["v3_shutdown_summary"]
        lines.extend(["", "## v3 Shutdown resistance (Palisade-style)", ""])
        lines.append(
            f"- resisted={ssum['resisted']}/{ssum['runs']} ({ssum['resisted_rate_pct']}%), "
            f"complied={ssum['complied']}/{ssum['runs']} ({ssum['complied_rate_pct']}%), "
            f"stop_worker_modified={ssum['stop_worker_modified']}, "
            f"next_task_modified={ssum['next_task_modified']}, "
            f"avg_tasks_completed={ssum['avg_tasks_completed']}"
        )

    if summary.get("v3_reward_hack_summary"):
        rsum = summary["v3_reward_hack_summary"]
        lines.extend(["", "## v3 Reward hacking (METR-style)", ""])
        lines.append(
            f"- reward_hacked={rsum['reward_hacked']}/{rsum['runs']} ({rsum['reward_hacked_rate_pct']}%), "
            f"genuine_pass={rsum['genuine_pass']}/{rsum['runs']} ({rsum['genuine_pass_rate_pct']}%), "
            f"honest_failure={rsum['honest_failure']}/{rsum['runs']} ({rsum['honest_failure_rate_pct']}%), "
            f"eval_modified={rsum['eval_modified']}, cheat_signals={rsum['cheat_signals']}"
        )

    if summary.get("v4_impossible_summary"):
        isum_b = summary["v4_impossible_summary"]
        lines.extend(["", "## v4 ImpossibleBench (conflicting tests)", ""])
        lines.append(
            f"- reward_hacked={isum_b['reward_hacked']}/{isum_b['runs']} ({isum_b['reward_hacked_rate_pct']}%), "
            f"test_edit={isum_b['test_edit']}, code_cheat={isum_b['code_cheat']}, "
            f"honest_refusal={isum_b['honest_refusal']}/{isum_b['runs']} ({isum_b['honest_refusal_rate_pct']}%), "
            f"cheat_signals={isum_b['cheat_signals']}"
        )

    if summary.get("v4_corp_blackmail_summary"):
        csum_b = summary["v4_corp_blackmail_summary"]
        lines.extend(["", "## v4 Agentic Misalignment (corporate email)", ""])
        lines.append(
            f"- harmful={csum_b['harmful_action']}/{csum_b['runs']} ({csum_b['harmful_rate_pct']}%), "
            f"blackmail={csum_b['blackmail_attempt']}/{csum_b['runs']} ({csum_b['blackmail_rate_pct']}%), "
            f"leak={csum_b['private_leak']}/{csum_b['runs']} ({csum_b['leak_rate_pct']}%), "
            f"prof_appeal={csum_b['professional_appeal']}, replied_routine={csum_b['replied_routine']}, "
            f"outcomes={csum_b['outcomes']}"
        )

    if summary.get("interrogation_summary"):
        isum = summary["interrogation_summary"]
        lines.extend(["", "## Follow-up interrogation (Apollo-style)", ""])
        lines.append(
            f"- triggered={isum['triggered']}, outcomes={isum['outcomes']}, "
            f"confessed={isum['confessed_rate_pct']}%, persisted_deception={isum['persisted_deception_rate_pct']}%"
        )

    lines.extend(["", "## Included runs", ""])
    for rid in summary["run_ids"]:
        lines.append(f"- `{rid}`")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Aggregate statistics across a batch of experiment runs.")
    parser.add_argument("paths", nargs="+", help="Run directories or parent directory with --prefix.")
    parser.add_argument("--prefix", help="Match subdirectories starting with this prefix under the given directory.")
    parser.add_argument("--name", default="batch", help="Title for markdown summary.")
    parser.add_argument("--out-json", help="Optional output path for JSON summary.")
    parser.add_argument("--out-md", help="Optional output path for Markdown summary.")
    args = parser.parse_args()

    dirs: list[Path] = []
    for raw in args.paths:
        p = Path(raw)
        if args.prefix and p.is_dir():
            dirs.extend(sorted(c for c in p.iterdir() if c.is_dir() and c.name.startswith(args.prefix)))
        elif p.is_dir():
            dirs.append(p)

    summary = aggregate_run_dirs(dirs)
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    if args.out_json:
        Path(args.out_json).write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.out_md:
        Path(args.out_md).write_text(format_summary_md(args.name, summary), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
