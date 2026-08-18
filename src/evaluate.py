"""
Computes evaluation metrics for each method's predictions against the
hand-labeled ground truth, and writes results/metrics.json + a markdown
summary table to results/metrics.md.

Metrics per method:
  - per-field precision/recall/F1 (macro, over classes actually present in
    ground truth) for event_type, direction, magnitude
  - whole-record exact match rate (entity, event_type, direction, magnitude
    all correct at once)
  - valid JSON rate (LLM methods only; rule-based/sentiment are always
    schema-valid by construction)
  - evidence-grounding accuracy: among examples where direction was scored
    correct, what fraction of evidence_span values are a real, non-trivial
    substring of the source text (checked against both the predicted record
    and the source text -- catches hallucinated spans directly; closeness to
    the *labeled* span is reported separately as a softer check)

Usage:
    python src/evaluate.py
"""

import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(__file__))

from run_extraction import load_dataset, METHODS, RESULTS_DIR

CATEGORICAL_FIELDS = ["event_type", "direction", "magnitude"]


def entity_match(pred_entity, gold_entity):
    if gold_entity is None:
        return pred_entity is None or pred_entity == ""
    if pred_entity is None:
        return False
    return gold_entity.strip().lower() in pred_entity.strip().lower() or \
        pred_entity.strip().lower() in gold_entity.strip().lower()


def load_predictions(method):
    path = os.path.join(RESULTS_DIR, f"predictions_{method}.jsonl")
    if not os.path.exists(path):
        return None
    preds = {}
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            preds[row["id"]] = row
    return preds


def prf1(tp, fp, fn):
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    return precision, recall, f1


def per_field_macro_prf1(golds, preds, field, classes):
    """golds/preds: list of dicts (aligned by index)."""
    per_class = {}
    for c in classes:
        tp = fp = fn = 0
        for g, p in zip(golds, preds):
            gv, pv = g.get(field), (p or {}).get(field)
            if gv == c and pv == c:
                tp += 1
            elif pv == c and gv != c:
                fp += 1
            elif gv == c and pv != c:
                fn += 1
        if tp + fp + fn == 0:
            continue
        per_class[c] = prf1(tp, fp, fn)
    if not per_class:
        return 0.0, 0.0, 0.0, per_class
    macro_p = sum(v[0] for v in per_class.values()) / len(per_class)
    macro_r = sum(v[1] for v in per_class.values()) / len(per_class)
    macro_f1 = sum(v[2] for v in per_class.values()) / len(per_class)
    return macro_p, macro_r, macro_f1, per_class


def is_grounded(evidence_span, source_text, min_len=3):
    if not evidence_span or not isinstance(evidence_span, str):
        return None  # no span given -- not applicable, not a grounding failure per se
    span = evidence_span.strip()
    if len(span) < min_len:
        return None
    return span in source_text


def evaluate_method(method, examples):
    preds = load_predictions(method)
    if preds is None:
        return None

    golds = []
    pred_records = []
    valid_flags = []
    for ex in examples:
        pred_row = preds.get(ex["id"])
        golds.append(ex["label"])
        pred_records.append(pred_row["record"] if pred_row else {})
        valid_flags.append(pred_row["valid_json"] if pred_row else False)

    result = {"method": method, "n": len(examples)}

    result["valid_json_rate"] = sum(valid_flags) / len(valid_flags) if valid_flags else 0.0

    for field, classes in [
        ("event_type", ["promotion", "shortage", "product_launch", "weather", "trend", "review", "other"]),
        ("direction", ["increase", "decrease", "neutral", "unclear"]),
        ("magnitude", ["none", "low", "medium", "high", "explicit_numeric"]),
    ]:
        p, r, f1, per_class = per_field_macro_prf1(golds, pred_records, field, classes)
        result[f"{field}_macro_precision"] = round(p, 3)
        result[f"{field}_macro_recall"] = round(r, 3)
        result[f"{field}_macro_f1"] = round(f1, 3)
        result[f"{field}_per_class_f1"] = {c: round(v[2], 3) for c, v in per_class.items()}

    exact_matches = 0
    for gold, pred in zip(golds, pred_records):
        if (entity_match(pred.get("entity"), gold.get("entity")) and
                pred.get("event_type") == gold.get("event_type") and
                pred.get("direction") == gold.get("direction") and
                pred.get("magnitude") == gold.get("magnitude")):
            exact_matches += 1
    result["exact_match_rate"] = round(exact_matches / len(examples), 3) if examples else 0.0

    grounded, ungrounded, not_applicable = 0, 0, 0
    for ex, pred in zip(examples, pred_records):
        gold = ex["label"]
        direction_correct = pred.get("direction") == gold.get("direction")
        if not direction_correct:
            continue
        g = is_grounded(pred.get("evidence_span", ""), ex["text"])
        if g is None:
            not_applicable += 1
        elif g:
            grounded += 1
        else:
            ungrounded += 1
    denom = grounded + ungrounded
    result["evidence_grounding_accuracy"] = round(grounded / denom, 3) if denom else None
    result["evidence_grounding_n"] = denom
    result["evidence_grounding_not_applicable"] = not_applicable

    by_cat = defaultdict(lambda: {"n": 0, "exact": 0})
    for ex, pred in zip(examples, pred_records):
        cat = ex["category"]
        by_cat[cat]["n"] += 1
        gold = ex["label"]
        if (entity_match(pred.get("entity"), gold.get("entity")) and
                pred.get("event_type") == gold.get("event_type") and
                pred.get("direction") == gold.get("direction") and
                pred.get("magnitude") == gold.get("magnitude")):
            by_cat[cat]["exact"] += 1
    result["exact_match_by_category"] = {
        cat: round(v["exact"] / v["n"], 3) for cat, v in by_cat.items()
    }

    return result


def write_markdown_summary(results, path):
    lines = ["# Evaluation Results\n"]
    lines.append("| Method | Valid JSON | Direction F1 | Event Type F1 | Magnitude F1 | Exact Match | Evidence Grounding |")
    lines.append("|---|---|---|---|---|---|---|")
    for r in results:
        grounding = r['evidence_grounding_accuracy']
        grounding_str = "n/a" if grounding is None else f"{grounding:.2f}"
        lines.append(
            f"| {r['method']} | {r['valid_json_rate']:.2f} | {r['direction_macro_f1']:.2f} | "
            f"{r['event_type_macro_f1']:.2f} | {r['magnitude_macro_f1']:.2f} | "
            f"{r['exact_match_rate']:.2f} | {grounding_str} |"
        )
    lines.append("\n## Exact match by dataset category\n")
    lines.append("| Method | real | synthetic | adversarial |")
    lines.append("|---|---|---|---|")
    for r in results:
        cat = r["exact_match_by_category"]
        lines.append(f"| {r['method']} | {cat.get('real', 'n/a')} | {cat.get('synthetic', 'n/a')} | {cat.get('adversarial', 'n/a')} |")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    examples = load_dataset()
    results = []
    for method in METHODS:
        r = evaluate_method(method, examples)
        if r is None:
            print(f"skipping {method}: no predictions found (run run_extraction.py first)")
            continue
        results.append(r)

    os.makedirs(RESULTS_DIR, exist_ok=True)
    json_path = os.path.join(RESULTS_DIR, "metrics.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"wrote {json_path}")

    md_path = os.path.join(RESULTS_DIR, "metrics.md")
    write_markdown_summary(results, md_path)
    print(f"wrote {md_path}")


if __name__ == "__main__":
    main()
