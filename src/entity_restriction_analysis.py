"""
Entity-restriction analysis (instructor-feedback follow-up).

Instructor feedback: "The examples of entity types seem quite diverse, and
I'm not sure if it will be easy to build even a basic rule-based system. So
if it helps you may want to focus just on a couple of entities, at least to
begin with."

This script tests that directly rather than just taking the advice on faith:
it runs BOTH the unrestricted (generic regex) and restricted (fixed lexicon,
see rule_based_restricted.py) rule-based entity extractors, and compares
entity-match accuracy split by whether the gold entity is in the restricted
lexicon ("in-scope") or not ("out-of-scope"). It also reports where the
already-run LLM methods land on the same split, so the report can say which
approach is preferable and when.

Usage:
    python src/entity_restriction_analysis.py
Requires results/predictions_{rule_based,zero_shot,few_shot}.jsonl to
already exist (run run_extraction.py / parse_llm_responses.py first).
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from run_extraction import load_dataset, RESULTS_DIR
from evaluate import load_predictions, entity_match
from rule_based_restricted import extract as extract_restricted, KNOWN_ENTITIES


def entity_accuracy(examples, get_pred_entity, subset_filter):
    n, correct = 0, 0
    for ex in examples:
        if not subset_filter(ex):
            continue
        n += 1
        gold_entity = ex["label"]["entity"]
        pred_entity = get_pred_entity(ex)
        if entity_match(pred_entity, gold_entity):
            correct += 1
    return correct, n


def main():
    examples = load_dataset()

    def is_in_scope(ex):
        gold = ex["label"]["entity"]
        return gold is not None and gold.lower() in KNOWN_ENTITIES

    in_scope = [ex for ex in examples if is_in_scope(ex)]
    out_scope = [ex for ex in examples if not is_in_scope(ex)]

    restricted_preds = {ex["id"]: extract_restricted(ex["text"]) for ex in examples}

    rule_based_preds = load_predictions("rule_based")
    zero_shot_preds = load_predictions("zero_shot")
    few_shot_preds = load_predictions("few_shot")

    def unrestricted_entity(ex):
        row = rule_based_preds.get(ex["id"]) if rule_based_preds else None
        return row["record"].get("entity") if row else None

    def restricted_entity(ex):
        return restricted_preds[ex["id"]].get("entity")

    def zero_shot_entity(ex):
        row = zero_shot_preds.get(ex["id"]) if zero_shot_preds else None
        return row["record"].get("entity") if row else None

    def few_shot_entity(ex):
        row = few_shot_preds.get(ex["id"]) if few_shot_preds else None
        return row["record"].get("entity") if row else None

    methods = [("rule_based (unrestricted)", unrestricted_entity)]
    methods.append(("rule_based_restricted (12-entity lexicon)", restricted_entity))
    if zero_shot_preds:
        methods.append(("zero_shot LLM", zero_shot_entity))
    if few_shot_preds:
        methods.append(("few_shot LLM", few_shot_entity))

    lines = ["# Entity Restriction Analysis\n"]
    lines.append(
        f"Follows up on instructor feedback that entity diversity "
        f"({len(set(ex['label']['entity'] for ex in examples if ex['label']['entity']))} "
        f"unique entities across {len(examples)} examples) makes a general "
        f"rule-based extractor hard to build. Compares entity-match accuracy "
        f"for an unrestricted rule-based extractor vs one restricted to a "
        f"{len(KNOWN_ENTITIES)}-entity lexicon ({', '.join(KNOWN_ENTITIES)}), "
        f"split by whether each example's gold entity falls inside that "
        f"lexicon (in-scope, n={len(in_scope)}) or outside it "
        f"(out-of-scope, n={len(out_scope)}).\n"
    )
    lines.append("| Method | In-scope accuracy | Out-of-scope accuracy | Overall accuracy |")
    lines.append("|---|---|---|---|")
    for name, get_pred in methods:
        c_in, n_in = entity_accuracy(examples, get_pred, is_in_scope)
        c_out, n_out = entity_accuracy(examples, get_pred, lambda ex: not is_in_scope(ex))
        c_all, n_all = entity_accuracy(examples, get_pred, lambda ex: True)
        in_acc = f"{c_in}/{n_in} ({c_in / n_in:.2f})" if n_in else "n/a"
        out_acc = f"{c_out}/{n_out} ({c_out / n_out:.2f})" if n_out else "n/a"
        all_acc = f"{c_all}/{n_all} ({c_all / n_all:.2f})" if n_all else "n/a"
        lines.append(f"| {name} | {in_acc} | {out_acc} | {all_acc} |")

    lines.append(
        "\n**Reading this table:** the restricted lexicon extractor should score "
        "near-perfect in-scope (it's an exact lookup against the same list the "
        "in-scope examples were chosen from) and near-zero out-of-scope (it "
        "structurally cannot recognize a product it doesn't have a rule for). "
        "The unrestricted rule-based extractor should be mediocre everywhere -- "
        "worse than the restricted version in-scope, but at least attempting "
        "(and sometimes getting) out-of-scope entities. The LLM methods should "
        "be the only ones that hold up in BOTH columns, since they aren't "
        "using a fixed vocabulary at all.\n"
    )
    lines.append(
        "**Where each is applicable:** a restricted lexicon is the right call "
        "only when the product catalog is small, known, and stable ahead of "
        "time (e.g. a retailer monitoring demand signals for its own 10-SKU "
        "product line) -- in that setting it's cheap, fast, fully "
        "interpretable, and as accurate as an LLM at zero API cost. It "
        "breaks down immediately for open-ended text about arbitrary "
        "products (news, reviews, social media), which is this project's "
        "actual setting -- there the unrestricted rule-based approach is a "
        "more honest floor, and the LLM methods are the only ones that "
        "generalize without needing the vocabulary enumerated by hand.\n"
    )

    out_path = os.path.join(RESULTS_DIR, "entity_restriction_analysis.md")
    os.makedirs(RESULTS_DIR, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {out_path}")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
