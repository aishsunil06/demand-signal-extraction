"""
Qualitative error analysis: buckets each method's mistakes into categories
and dumps concrete examples for the report's error-analysis section.

Buckets:
  - negation_missed: gold direction is neutral/unclear via negation, method
    predicted increase/decrease
  - implicit_signal_missed: gold direction is increase/decrease, method
    predicted unclear/neutral (method missed an indirect signal)
  - hallucinated_magnitude: method predicted explicit_numeric but gold
    magnitude is not explicit_numeric
  - entity_confusion: direction+event_type correct but entity wrong
  - sarcasm_misread: adversarial-category example with wrong direction
  - other_direction_error: any other direction mismatch

Usage:
    python src/error_analysis.py [--method zero_shot]
"""

import argparse
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(__file__))

from run_extraction import load_dataset, METHODS, RESULTS_DIR
from evaluate import load_predictions, entity_match


def categorize_error(ex, gold, pred):
    direction_wrong = pred.get("direction") != gold.get("direction")
    magnitude_wrong = pred.get("magnitude") != gold.get("magnitude")
    entity_wrong = not entity_match(pred.get("entity"), gold.get("entity"))

    buckets = []
    if direction_wrong and gold.get("direction") in ("neutral", "unclear") and \
            pred.get("direction") in ("increase", "decrease"):
        buckets.append("negation_or_ambiguity_missed")
    if direction_wrong and gold.get("direction") in ("increase", "decrease") and \
            pred.get("direction") in ("unclear", "neutral"):
        buckets.append("implicit_signal_missed")
    if pred.get("magnitude") == "explicit_numeric" and gold.get("magnitude") != "explicit_numeric":
        buckets.append("hallucinated_magnitude")
    if not direction_wrong and entity_wrong:
        buckets.append("entity_confusion")
    if ex["category"] == "adversarial" and direction_wrong:
        buckets.append("adversarial_case_missed")
    if direction_wrong and not buckets:
        buckets.append("other_direction_error")
    return buckets


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--method", default=None, help="limit to one method")
    parser.add_argument("--max-examples-per-bucket", type=int, default=5)
    args = parser.parse_args()

    examples = load_dataset()
    methods = [args.method] if args.method else METHODS

    report_lines = ["# Error Analysis\n"]

    for method in methods:
        preds = load_predictions(method)
        if preds is None:
            continue
        buckets = defaultdict(list)
        for ex in examples:
            row = preds.get(ex["id"])
            if not row:
                continue
            pred = row["record"]
            gold = ex["label"]
            for b in categorize_error(ex, gold, pred):
                buckets[b].append((ex, gold, pred))

        report_lines.append(f"\n## {method}\n")
        if not buckets:
            report_lines.append("No categorized errors (either perfect, or all errors fell outside the defined buckets).\n")
            continue
        for bucket, items in sorted(buckets.items(), key=lambda kv: -len(kv[1])):
            report_lines.append(f"\n### {bucket} ({len(items)} cases)\n")
            for ex, gold, pred in items[: args.max_examples_per_bucket]:
                report_lines.append(f"- **Text**: {ex['text']}")
                report_lines.append(
                    f"  - gold: direction={gold.get('direction')}, event_type={gold.get('event_type')}, "
                    f"magnitude={gold.get('magnitude')}, entity={gold.get('entity')}"
                )
                report_lines.append(
                    f"  - pred: direction={pred.get('direction')}, event_type={pred.get('event_type')}, "
                    f"magnitude={pred.get('magnitude')}, entity={pred.get('entity')}, "
                    f"evidence_span={pred.get('evidence_span')!r}"
                )

    out_path = os.path.join(RESULTS_DIR, "error_analysis.md")
    os.makedirs(RESULTS_DIR, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines) + "\n")
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
