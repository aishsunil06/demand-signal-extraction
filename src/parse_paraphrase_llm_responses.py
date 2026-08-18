"""
Parses manually-collected ChatGPT replies for the paraphrase batches
(llm_responses_paraphrase/<method>_batch_NN.txt) into
results/paraphrase_predictions_<method>.jsonl.

Usage:
    python src/parse_paraphrase_llm_responses.py
"""

import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from run_paraphrase_extraction import load_paraphrase_dataset, RESULTS_DIR
from parse_llm_responses import extract_json_array, build_record
from schema import validate_record, empty_record

RESPONSES_DIR = os.path.join(os.path.dirname(__file__), "..", "llm_responses_paraphrase")


def main():
    examples = load_paraphrase_dataset()
    ids_in_order = [ex["id"] for ex in examples]

    os.makedirs(RESULTS_DIR, exist_ok=True)

    for method in ["zero_shot", "few_shot"]:
        files = sorted(glob.glob(os.path.join(RESPONSES_DIR, f"{method}_batch_*.txt")))
        if not files:
            print(f"no response files found for {method} in {RESPONSES_DIR}, skipping")
            continue

        by_id = {}
        for fp in files:
            with open(fp, "r", encoding="utf-8") as f:
                raw = f.read()
            try:
                items = extract_json_array(raw)
            except Exception as e:
                print(f"  ERROR parsing {fp}: {e}")
                continue
            for item in items:
                item_id = item.get("id")
                if item_id:
                    by_id[item_id] = item

        out_path = os.path.join(RESULTS_DIR, f"paraphrase_predictions_{method}.jsonl")
        n_valid = 0
        with open(out_path, "w", encoding="utf-8") as f:
            for ex_id in ids_in_order:
                item = by_id.get(ex_id)
                if item is None:
                    row = {"id": ex_id, "method": method, "record": empty_record(),
                           "valid_json": False, "validation_problems": ["no matching id in any response file"]}
                else:
                    record = build_record(item)
                    is_valid, problems = validate_record(record)
                    n_valid += int(is_valid)
                    row = {"id": ex_id, "method": method, "record": record,
                           "valid_json": is_valid, "validation_problems": problems}
                f.write(json.dumps(row, ensure_ascii=False) + "\n")

        print(f"wrote {out_path} ({n_valid}/{len(ids_in_order)} valid, "
              f"{len(ids_in_order) - len(by_id)} missing ids)")


if __name__ == "__main__":
    main()
