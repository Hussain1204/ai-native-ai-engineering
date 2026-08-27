"""
Runs the secret-detection agent over a set of simulated test cases,
comparing two policies against a baseline, and saving results + metrics.

Usage: python3 run_experiment.py
Requires: agent.py in ../src (added to path below)
"""
import csv
import random
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import agent  # noqa: E402

random.seed(7)  # reproducible

FORMATS = ["exact_provider_pattern", "generic_high_entropy", "placeholder_pattern"]
PATHS = ["prod_or_config", "test_or_fixture", "docs_or_readme"]
RECENCIES = ["under_24h", "1_to_30_days", "over_30_days"]

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "results")
os.makedirs(OUT_DIR, exist_ok=True)


def build_cases():
    cases = []
    case_id = 1
    # full 3x3x3 grid = 27 cases
    for fmt in FORMATS:
        for path in PATHS:
            for rec in RECENCIES:
                cases.append({"id": case_id, "format": fmt, "path": path, "recency": rec})
                case_id += 1
    # 5 extra hand-picked edge cases (repeats with different random draws stress
    # the borderline cases near the 15% / 60% thresholds)
    edge_combos = [
        ("exact_provider_pattern", "test_or_fixture", "over_30_days"),  # conflicting evidence
        ("placeholder_pattern", "prod_or_config", "under_24h"),         # conflicting evidence
        ("generic_high_entropy", "prod_or_config", "1_to_30_days"),     # near boundary
        ("generic_high_entropy", "test_or_fixture", "under_24h"),       # near boundary
        ("exact_provider_pattern", "prod_or_config", "under_24h"),      # clear-cut live case
    ]
    for fmt, path, rec in edge_combos:
        cases.append({"id": case_id, "format": fmt, "path": path, "recency": rec})
        case_id += 1
    return cases


def run():
    cases = build_cases()
    rows = []
    for c in cases:
        p_live = agent.posterior_p_live(c["format"], c["path"], c["recency"])
        # Simulate the "true" hidden state stochastically using the model's own
        # probability as the generating process (standard for a synthetic test
        # set when no real labeled data exists yet — see limitations).
        true_state = "live" if random.random() < p_live else "not_live"

        act_standard = agent.policy_standard(p_live)
        act_conservative = agent.policy_conservative(p_live)
        act_baseline = agent.baseline_always_verify(p_live)
        ideal = agent.ideal_action(true_state)

        rows.append({
            "id": c["id"],
            "format": c["format"],
            "path": c["path"],
            "recency": c["recency"],
            "p_live": round(p_live, 4),
            "true_state": true_state,
            "ideal_action": ideal,
            "action_policy_standard": act_standard,
            "action_policy_conservative": act_conservative,
            "action_baseline_always_verify": act_baseline,
            "cost_standard": agent.ACTION_COST[(act_standard, true_state)],
            "cost_conservative": agent.ACTION_COST[(act_conservative, true_state)],
            "cost_baseline": agent.ACTION_COST[(act_baseline, true_state)],
        })

    # write predictions.csv
    with open(os.path.join(OUT_DIR, "predictions.csv"), "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    # metrics
    def summarize(action_key, cost_key):
        total_cost = sum(r[cost_key] for r in rows)
        missed_live = sum(1 for r in rows if r["true_state"] == "live" and r[action_key] == "ignore")
        wasted_remove = sum(1 for r in rows if r["true_state"] == "not_live" and r[action_key] == "remove")
        n_ignore = sum(1 for r in rows if r[action_key] == "ignore")
        n_verify = sum(1 for r in rows if r[action_key] == "verify")
        n_remove = sum(1 for r in rows if r[action_key] == "remove")
        exact_match = sum(1 for r in rows if r[action_key] == r["ideal_action"] or r[action_key] == "verify")
        return {
            "total_cost": total_cost,
            "missed_live_secrets": missed_live,
            "wasted_removes_on_false_positive": wasted_remove,
            "n_ignore": n_ignore, "n_verify": n_verify, "n_remove": n_remove,
            "n_cases": len(rows),
        }

    m_standard = summarize("action_policy_standard", "cost_standard")
    m_conservative = summarize("action_policy_conservative", "cost_conservative")
    m_baseline = summarize("action_baseline_always_verify", "cost_baseline")

    with open(os.path.join(OUT_DIR, "metrics.md"), "w") as f:
        f.write("# Results — 32 simulated test cases\n\n")
        f.write("Cost model: missed live secret = 10, wasted remove on false positive = 3, "
                "verify = 1 (always costs a bit of analyst time), correct ignore/remove = 0.\n\n")
        f.write("| Policy | Total cost | Missed live secrets | Wasted removes | Ignore / Verify / Remove counts |\n")
        f.write("|---|---|---|---|---|\n")
        for name, m in [("Standard (15%/60%)", m_standard),
                        ("Conservative (8%/45%)", m_conservative),
                        ("Baseline: always verify", m_baseline)]:
            f.write(f"| {name} | {m['total_cost']} | {m['missed_live_secrets']} | "
                    f"{m['wasted_removes_on_false_positive']} | "
                    f"{m['n_ignore']} / {m['n_verify']} / {m['n_remove']} |\n")
        f.write(f"\nTotal cases: {m_standard['n_cases']}\n")

    # failure analysis: top 5 highest-cost cases under the standard policy
    failures = sorted(rows, key=lambda r: -r["cost_standard"])[:5]
    with open(os.path.join(OUT_DIR, "failure_analysis.md"), "w") as f:
        f.write("# Failure Analysis (Standard Policy) — 5 worst cases\n\n")
        names = {
            (True, "ignore"): "Missed-Leak Failure — agent ignored a live secret",
            (False, "remove"): "Wasted-Remove Failure — agent flagged a false positive as urgent",
        }
        for r in failures:
            is_live = r["true_state"] == "live"
            failure_name = names.get((is_live, r["action_policy_standard"]), "Borderline / Verify Outcome")
            f.write(f"## Case {r['id']}: {failure_name}\n")
            f.write(f"- Evidence: format={r['format']}, path={r['path']}, recency={r['recency']}\n")
            f.write(f"- Model's belief P(live) = {r['p_live']}\n")
            f.write(f"- True (simulated) state: {r['true_state']}\n")
            f.write(f"- Agent action: {r['action_policy_standard']}\n")
            f.write(f"- Cost incurred: {r['cost_standard']}\n\n")

    print("Wrote predictions.csv, metrics.md, failure_analysis.md to results/")
    print(m_standard, m_conservative, m_baseline)


if __name__ == "__main__":
    run()
