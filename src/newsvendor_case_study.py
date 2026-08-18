"""
Stretch goal: small newsvendor-style case study.

Motivating illustration (NOT a rigorous demand model) of how extraction
errors could translate into worse inventory decisions. Takes each method's
already-computed predictions on the full 101-example dataset and asks: if a
retailer set next period's order quantity based on this extracted
direction/magnitude, how much extra expected cost (vs. the oracle, using the
hand-labeled ground truth) would that decision cost?

Classic newsvendor setup: demand D ~ Normal(mu, sigma). Underage cost Cu per
unit short, overage cost Co per unit left over. The cost-minimizing order
quantity is Q* = mu + z*sigma, where z = Phi^-1(Cu / (Cu + Co)) (the
"critical ratio"). Here mu is treated as a baseline demand (100 units)
shifted by a simple, deliberately crude direction/magnitude -> % change
mapping (see `demand_multiplier`) -- e.g. direction=increase,
magnitude=high -> +50% vs. baseline. sigma (demand volatility, 20 units) is
held fixed across all examples, only the mean shifts with the signal.

For each example, "true" demand mean uses the GOLD label's multiplier. The
oracle order quantity computed from the gold label is therefore optimal for
that distribution by construction; every other method's order quantity
(computed from ITS predicted label) can only match or lose to the oracle.
The gap -- "excess expected cost" -- is the case study's headline number.

Usage:
    python src/newsvendor_case_study.py
Requires results/predictions_<method>.jsonl for all 4 methods.
"""

import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from run_extraction import load_dataset, METHODS, RESULTS_DIR
from evaluate import load_predictions

BASELINE_MEAN = 100.0
SIGMA = 20.0
CU = 8.0  # underage (stockout) cost per unit
CO = 2.0  # overage (excess inventory) cost per unit
CRITICAL_RATIO = CU / (CU + CO)


def _phi(z):
    return (1.0 / math.sqrt(2 * math.pi)) * math.exp(-0.5 * z * z)


def _Phi(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2)))


def _inv_Phi(p, tol=1e-8):
    lo, hi = -8.0, 8.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if _Phi(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


Z_STAR = _inv_Phi(CRITICAL_RATIO)


def demand_multiplier(direction, magnitude, numeric_magnitude):
    """Crude, deliberately simple direction/magnitude -> fractional demand
    change mapping. Not a real demand model -- purely illustrative."""
    if direction not in ("increase", "decrease"):
        return 0.0
    sign = 1.0 if direction == "increase" else -1.0

    if magnitude == "explicit_numeric" and isinstance(numeric_magnitude, (int, float)):
        val = float(numeric_magnitude)
        frac = val / 100.0 if val <= 100 else max(val - 1.0, 0.1)
        frac = min(max(frac, 0.05), 3.0)
    elif magnitude == "high":
        frac = 0.5
    elif magnitude == "medium":
        frac = 0.25
    elif magnitude == "low":
        frac = 0.1
    else:  # "none" or missing
        frac = 0.15  # direction known, no magnitude cue -> small default shift

    return sign * frac


def order_quantity(mean):
    return mean + Z_STAR * SIGMA


def expected_cost(order_qty, true_mean):
    """Closed-form expected newsvendor cost for D ~ Normal(true_mean, SIGMA),
    ordering `order_qty` units. Uses the standard normal loss function
    L(z) = phi(z) - z*(1 - Phi(z))."""
    z = (order_qty - true_mean) / SIGMA
    L = _phi(z) - z * (1 - _Phi(z))
    return (CU + CO) * SIGMA * L + CO * (order_qty - true_mean)


def main():
    examples = load_dataset()
    preds_by_method = {m: load_predictions(m) for m in METHODS}

    results = {}
    per_example_detail = []

    for ex in examples:
        gold = ex["label"]
        true_mult = demand_multiplier(gold["direction"], gold["magnitude"], gold.get("numeric_magnitude"))
        true_mean = BASELINE_MEAN * (1 + true_mult)
        oracle_q = order_quantity(true_mean)
        oracle_cost = expected_cost(oracle_q, true_mean)

        row = {"id": ex["id"], "true_mean": round(true_mean, 1), "oracle_cost": round(oracle_cost, 2)}
        for method in METHODS:
            preds = preds_by_method[method]
            pred_row = preds.get(ex["id"]) if preds else None
            record = pred_row["record"] if pred_row else {}
            mult = demand_multiplier(record.get("direction"), record.get("magnitude"), record.get("numeric_magnitude"))
            pred_mean = BASELINE_MEAN * (1 + mult)
            pred_q = order_quantity(pred_mean)
            cost = expected_cost(pred_q, true_mean)
            row[f"{method}_q"] = round(pred_q, 1)
            row[f"{method}_excess_cost"] = round(cost - oracle_cost, 2)
        per_example_detail.append(row)

    for method in METHODS:
        excess_costs = [row[f"{method}_excess_cost"] for row in per_example_detail]
        results[method] = {
            "mean_excess_cost": round(sum(excess_costs) / len(excess_costs), 2),
            "median_excess_cost": round(sorted(excess_costs)[len(excess_costs) // 2], 2),
            "pct_examples_with_meaningful_excess_cost": round(
                sum(1 for c in excess_costs if c > 1.0) / len(excess_costs), 3),
        }

    lines = ["# Newsvendor Case Study (illustrative, not a rigorous demand model)\n"]
    lines.append(
        f"Toy setup: baseline demand mean={BASELINE_MEAN}, sigma={SIGMA}, "
        f"underage cost Cu={CU}/unit, overage cost Co={CO}/unit "
        f"(critical ratio={CRITICAL_RATIO:.2f}, z*={Z_STAR:.2f}). Each "
        f"method's predicted direction/magnitude is mapped to a crude % "
        f"demand shift (see `demand_multiplier` in the script), which sets "
        f"an order quantity Q = mean + z*sigma. The GOLD label sets the "
        f"'true' demand distribution, so the oracle order quantity (using "
        f"gold) is cost-optimal by construction; every method's excess cost "
        f"is measured against that oracle.\n"
    )
    lines.append("| Method | Mean excess cost / example | Median excess cost | % examples with excess cost > 1.0 |")
    lines.append("|---|---|---|---|")
    for method in METHODS:
        r = results[method]
        lines.append(f"| {method} | {r['mean_excess_cost']} | {r['median_excess_cost']} | "
                      f"{r['pct_examples_with_meaningful_excess_cost']} |")

    lines.append(
        "\n**Reading this:** excess cost is the extra expected inventory "
        "cost (per example, in the same units as Cu/Co) from ordering based "
        "on a method's extracted direction/magnitude instead of the correct "
        "one. It compounds two kinds of error at once: getting direction "
        "wrong (ordering for a demand drop when demand actually rose, or "
        "vice versa) and getting magnitude wrong (right direction, wrong "
        "size, so still over/under-ordering). This is a small, illustrative "
        "example, not a claim about real inventory costs -- the "
        "direction/magnitude -> % demand shift mapping is a rough heuristic, "
        "and a real deployment would need an actual calibrated demand model, "
        "not this one.\n"
    )

    out_path = os.path.join(RESULTS_DIR, "newsvendor_case_study.md")
    os.makedirs(RESULTS_DIR, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    json_path = os.path.join(RESULTS_DIR, "newsvendor_case_study.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"summary": results, "per_example": per_example_detail}, f, indent=2)

    print(f"wrote {out_path}")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
