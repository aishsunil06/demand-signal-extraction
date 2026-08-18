"""
Computes paraphrase-robustness metrics for each method: given a base example
and its 2 hand-written paraphrases (same meaning, same gold label, different
wording), does the method give the SAME prediction across all 3 variants?

Two things are reported per method:
  - group_consistency_rate: fraction of the 20 base-example groups where all
    3 variants got the identical (event_type, direction, magnitude) triple.
    This measures "does the method understand the content, or does it
    pattern-match surface wording" -- a method could score this at 100% by
    always predicting the same thing regardless of input, so it's read
    ALONGSIDE accuracy, not instead of it.
  - accuracy_original / accuracy_paraphrase: direction accuracy vs gold,
    split by whether the text was the original or a paraphrase, to check
    whether accuracy itself drops on reworded text.

Usage:
    python src/paraphrase_consistency.py
Requires results/paraphrase_predictions_<method>.jsonl for whichever methods
have been run (rule_based/sentiment always available; zero_shot/few_shot
need the manual ChatGPT batch round-trip first).
"""

import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(__file__))

from run_paraphrase_extraction import load_paraphrase_dataset, RESULTS_DIR

METHODS = ["rule_based", "sentiment", "zero_shot", "few_shot"]
FIELDS_FOR_CONSISTENCY = ["event_type", "direction", "magnitude"]


def load_predictions(method):
    path = os.path.join(RESULTS_DIR, f"paraphrase_predictions_{method}.jsonl")
    if not os.path.exists(path):
        return None
    preds = {}
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            preds[row["id"]] = row
    return preds


def evaluate_method(method, examples):
    preds = load_predictions(method)
    if preds is None:
        return None

    by_base = defaultdict(list)
    for ex in examples:
        by_base[ex["base_id"]].append(ex)

    n_groups = 0
    consistent_groups = 0
    field_consistent_groups = defaultdict(int)

    correct_orig, n_orig = 0, 0
    correct_para, n_para = 0, 0

    for base_id, group in by_base.items():
        n_groups += 1
        signatures = []
        for ex in group:
            row = preds.get(ex["id"])
            record = row["record"] if row else {}
            sig = tuple(record.get(f) for f in FIELDS_FOR_CONSISTENCY)
            signatures.append(sig)

            direction_correct = record.get("direction") == ex["label"].get("direction")
            if ex["variant"] == "original":
                n_orig += 1
                correct_orig += int(direction_correct)
            else:
                n_para += 1
                correct_para += int(direction_correct)

        if len(set(signatures)) == 1:
            consistent_groups += 1
        for i, field in enumerate(FIELDS_FOR_CONSISTENCY):
            field_vals = [sig[i] for sig in signatures]
            if len(set(field_vals)) == 1:
                field_consistent_groups[field] += 1

    return {
        "method": method,
        "n_groups": n_groups,
        "group_consistency_rate": round(consistent_groups / n_groups, 3) if n_groups else None,
        "field_consistency_rate": {
            f: round(field_consistent_groups[f] / n_groups, 3) for f in FIELDS_FOR_CONSISTENCY
        },
        "direction_accuracy_original": round(correct_orig / n_orig, 3) if n_orig else None,
        "direction_accuracy_paraphrase": round(correct_para / n_para, 3) if n_para else None,
    }


def main():
    examples = load_paraphrase_dataset()
    results = []
    for method in METHODS:
        r = evaluate_method(method, examples)
        if r is None:
            print(f"skipping {method}: no paraphrase predictions found")
            continue
        results.append(r)

    lines = ["# Paraphrase Robustness\n"]
    lines.append(
        "20 base examples, each with 2 hand-written paraphrases (same meaning, "
        "same gold label, different wording) -- 60 texts total. "
        "`group_consistency_rate` = fraction of the 20 groups where all 3 "
        "variants got the identical (event_type, direction, magnitude) prediction. "
        "High consistency with LOW accuracy just means the method is stubbornly "
        "wrong in the same way every time, not that it understands the text -- "
        "read this next to the accuracy columns, not instead of them.\n"
    )
    lines.append("| Method | Group consistency | Direction accuracy (original) | Direction accuracy (paraphrases) |")
    lines.append("|---|---|---|---|")
    for r in results:
        lines.append(
            f"| {r['method']} | {r['group_consistency_rate']} | "
            f"{r['direction_accuracy_original']} | {r['direction_accuracy_paraphrase']} |"
        )

    lines.append("\n## Per-field consistency\n")
    lines.append("| Method | event_type | direction | magnitude |")
    lines.append("|---|---|---|---|")
    for r in results:
        fc = r["field_consistency_rate"]
        lines.append(f"| {r['method']} | {fc['event_type']} | {fc['direction']} | {fc['magnitude']} |")

    out_path = os.path.join(RESULTS_DIR, "paraphrase_robustness.md")
    os.makedirs(RESULTS_DIR, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    json_path = os.path.join(RESULTS_DIR, "paraphrase_robustness.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print(f"wrote {out_path}")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
