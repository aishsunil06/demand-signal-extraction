"""
Runs all four extraction methods over data/dataset.jsonl and writes
predictions to results/predictions_<method>.jsonl.

Usage:
    python src/run_extraction.py                 # all methods
    python src/run_extraction.py --methods rule_based sentiment
    python src/run_extraction.py --methods zero_shot few_shot --limit 20
"""

import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))

import rule_based
import sentiment_baseline
from schema import validate_record

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "dataset.jsonl")
RESULTS_DIR = os.path.join(os.path.dirname(__file__), "..", "results")

METHODS = ["rule_based", "sentiment", "zero_shot", "few_shot"]


def load_dataset(path=DATA_PATH):
    examples = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                examples.append(json.loads(line))
    return examples


def run_method(method, examples):
    predictions = []
    llm_module = None
    if method in ("zero_shot", "few_shot"):
        import llm_extractor
        llm_module = llm_extractor

    for i, ex in enumerate(examples):
        text = ex["text"]
        t0 = time.time()
        if method == "rule_based":
            record = rule_based.extract(text)
        elif method == "sentiment":
            record = sentiment_baseline.extract(text)
        elif method == "zero_shot":
            record = llm_module.extract_zero_shot(text)
        elif method == "few_shot":
            record = llm_module.extract_few_shot(text)
        else:
            raise ValueError(f"unknown method {method}")
        latency = time.time() - t0

        is_valid, problems = validate_record({k: v for k, v in record.items() if not k.startswith("_")})
        predictions.append({
            "id": ex["id"],
            "method": method,
            "record": record,
            "valid_json": is_valid,
            "validation_problems": problems,
            "latency_sec": round(latency, 3),
        })
        if (i + 1) % 20 == 0:
            print(f"  [{method}] {i + 1}/{len(examples)}")
    return predictions


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--methods", nargs="+", default=METHODS, choices=METHODS)
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()

    os.makedirs(RESULTS_DIR, exist_ok=True)
    examples = load_dataset()
    if args.limit:
        examples = examples[:args.limit]

    for method in args.methods:
        print(f"Running {method} on {len(examples)} examples...")
        preds = run_method(method, examples)
        out_path = os.path.join(RESULTS_DIR, f"predictions_{method}.jsonl")
        with open(out_path, "w", encoding="utf-8") as f:
            for p in preds:
                f.write(json.dumps(p, ensure_ascii=False) + "\n")
        n_valid = sum(1 for p in preds if p["valid_json"])
        print(f"  wrote {out_path} ({n_valid}/{len(preds)} valid records)")


if __name__ == "__main__":
    main()
