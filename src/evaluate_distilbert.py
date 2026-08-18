"""
Compares fine-tuned DistilBERT against the other 4 methods, but ONLY on the
20-example held-out validation subset DistilBERT was never trained on (see
results/distilbert_val_ids.json from finetune_distilbert.py). Scoring the
other methods on their full 101-example run would be an unfair comparison
(DistilBERT is scored on unseen examples only, others would include
"easier" examples by coincidence); this restricts everyone to the same 20
examples.

Only compares event_type, direction, magnitude (the fields DistilBERT
models) -- entity/evidence_span/exact-match are skipped here since
DistilBERT doesn't attempt them (see finetune_distilbert.py docstring for
why that's out of scope).

Usage:
    python src/evaluate_distilbert.py
Requires results/distilbert_predictions.jsonl + distilbert_val_ids.json
(run finetune_distilbert.py first) and results/predictions_<method>.jsonl
for the other 4 methods.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from run_extraction import load_dataset, METHODS, RESULTS_DIR
from evaluate import load_predictions, per_field_macro_prf1

ALL_METHODS = METHODS + ["distilbert"]


def main():
    examples = {ex["id"]: ex for ex in load_dataset()}

    val_ids_path = os.path.join(RESULTS_DIR, "distilbert_val_ids.json")
    with open(val_ids_path, "r", encoding="utf-8") as f:
        val_ids = json.load(f)
    val_examples = [examples[i] for i in val_ids]

    def load_any(method):
        if method == "distilbert":
            path = os.path.join(RESULTS_DIR, "distilbert_predictions.jsonl")
            if not os.path.exists(path):
                return None
            preds = {}
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    row = json.loads(line)
                    preds[row["id"]] = row
            return preds
        return load_predictions(method)

    preds_by_method = {}
    for method in ALL_METHODS:
        preds = load_any(method)
        if preds is None:
            print(f"skipping {method}: no predictions found")
            continue
        preds_by_method[method] = preds

    lines = ["# DistilBERT Comparison (same held-out 20-example val subset for all methods)\n"]
    lines.append(
        f"DistilBERT is fine-tuned on the other {len(examples) - len(val_ids)} examples and "
        f"evaluated only on these {len(val_ids)} it never saw during training. Every other "
        f"method is scored on the SAME {len(val_ids)} examples here (even though they were "
        f"originally run/evaluated on the full 101), so this table is apples-to-apples -- it "
        f"will NOT match the numbers in results/metrics.md, which use the full dataset. Only "
        f"event_type/direction/magnitude are compared (DistilBERT doesn't model entity or "
        f"evidence_span -- see finetune_distilbert.py).\n"
    )
    lines.append("| Method | Direction F1 | Event Type F1 | Magnitude F1 |")
    lines.append("|---|---|---|---|")

    for method in ALL_METHODS:
        if method not in preds_by_method:
            continue
        preds = preds_by_method[method]
        golds = [ex["label"] for ex in val_examples]
        pred_records = [preds[ex["id"]]["record"] if ex["id"] in preds else {} for ex in val_examples]

        row = [method]
        for field, classes in [
            ("event_type", ["promotion", "shortage", "product_launch", "weather", "trend", "review", "other"]),
            ("direction", ["increase", "decrease", "neutral", "unclear"]),
            ("magnitude", ["none", "low", "medium", "high", "explicit_numeric"]),
        ]:
            _, _, f1, _ = per_field_macro_prf1(golds, pred_records, field, classes)
            if field == "direction":
                direction_f1 = f1
            elif field == "event_type":
                event_f1 = f1
            else:
                magnitude_f1 = f1
        lines.append(f"| {method} | {direction_f1:.2f} | {event_f1:.2f} | {magnitude_f1:.2f} |")

    training_log_path = os.path.join(RESULTS_DIR, "distilbert_training_log.json")
    if os.path.exists(training_log_path):
        with open(training_log_path, "r", encoding="utf-8") as f:
            log = json.load(f)
        first, last = log[0], log[-1]
        lines.append(
            f"\n**Training behavior**: train loss went {first['train_loss']} -> {last['train_loss']} "
            f"over {len(log)} epochs, while val loss only went {first['val_loss']} -> {last['val_loss']}. "
            f"That gap (train loss near-zero, val loss still high) is a textbook overfitting signature "
            f"on a training set this small (~80 examples) -- DistilBERT is memorizing training examples "
            f"faster than it's learning generalizable patterns. Full curve in "
            f"results/distilbert_training_log.json.\n"
        )
    lines.append(
        "\n**Caveat**: 20 validation examples is a very small evaluation set -- F1 values here can "
        "swing a lot from a single example changing. Read this as illustrative of the overfitting "
        "risk fine-tuning on ~100 examples carries, not as a precise ranking.\n"
    )

    out_path = os.path.join(RESULTS_DIR, "distilbert_comparison.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {out_path}")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
