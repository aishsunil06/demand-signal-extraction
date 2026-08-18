"""
Runs rule_based + sentiment (the two methods that need no manual copy-paste)
over data/paraphrase_dataset.jsonl and writes
results/paraphrase_predictions_{rule_based,sentiment}.jsonl.

The LLM methods for the paraphrase set go through the same manual-batch
workflow as the main dataset -- see build_paraphrase_llm_prompts.py /
parse_paraphrase_llm_responses.py.

Usage:
    python src/run_paraphrase_extraction.py
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import rule_based
import sentiment_baseline
from schema import validate_record

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "paraphrase_dataset.jsonl")
RESULTS_DIR = os.path.join(os.path.dirname(__file__), "..", "results")


def load_paraphrase_dataset():
    rows = []
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def run(method_name, extract_fn, examples):
    predictions = []
    for ex in examples:
        record = extract_fn(ex["text"])
        is_valid, problems = validate_record({k: v for k, v in record.items() if not k.startswith("_")})
        predictions.append({
            "id": ex["id"], "method": method_name, "record": record,
            "valid_json": is_valid, "validation_problems": problems,
        })
    return predictions


def main():
    examples = load_paraphrase_dataset()
    os.makedirs(RESULTS_DIR, exist_ok=True)

    for method_name, extract_fn in [
        ("rule_based", rule_based.extract),
        ("sentiment", sentiment_baseline.extract),
    ]:
        preds = run(method_name, extract_fn, examples)
        out_path = os.path.join(RESULTS_DIR, f"paraphrase_predictions_{method_name}.jsonl")
        with open(out_path, "w", encoding="utf-8") as f:
            for p in preds:
                f.write(json.dumps(p, ensure_ascii=False) + "\n")
        print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
