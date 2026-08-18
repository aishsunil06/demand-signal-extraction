"""
Parses the manually-collected ChatGPT replies (one file per batch, saved
under llm_responses/) into results/predictions_<method>.jsonl, in the same
format run_extraction.py would have produced, so evaluate.py and
error_analysis.py work unchanged regardless of which LLM produced them.

Expected layout:
    llm_responses/zero_shot_batch_01.txt   <- paste ChatGPT's reply here
    llm_responses/zero_shot_batch_02.txt
    ...
    llm_responses/few_shot_batch_01.txt
    ...

Each file should contain the JSON array ChatGPT returned (markdown fences
around it are fine, they get stripped automatically). If ChatGPT added any
stray commentary before/after the array, this script tries to locate the
first '[' ... last ']' span and parse just that.

Usage:
    python src/parse_llm_responses.py --method zero_shot
    python src/parse_llm_responses.py --method both
"""

import argparse
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))

from run_extraction import load_dataset, RESULTS_DIR
from schema import validate_record, empty_record

RESPONSES_DIR = os.path.join(os.path.dirname(__file__), "..", "llm_responses")

_JSON_FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL)


def extract_json_array(raw):
    raw = raw.strip()
    fence_match = _JSON_FENCE_RE.search(raw)
    if fence_match:
        raw = fence_match.group(1)
    start = raw.find("[")
    end = raw.rfind("]")
    if start == -1 or end == -1 or end < start:
        raise ValueError("no JSON array found in response")
    return json.loads(raw[start:end + 1])


def build_record(parsed_item):
    record = empty_record()
    for k in record.keys():
        if k in parsed_item:
            record[k] = parsed_item[k]
    return record


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--method", choices=["zero_shot", "few_shot", "both"], default="both")
    args = parser.parse_args()

    examples = load_dataset()
    ids_in_order = [ex["id"] for ex in examples]
    methods = ["zero_shot", "few_shot"] if args.method == "both" else [args.method]

    os.makedirs(RESULTS_DIR, exist_ok=True)

    for method in methods:
        files = sorted(glob.glob(os.path.join(RESPONSES_DIR, f"{method}_batch_*.txt")))
        if not files:
            print(f"no response files found for {method} in {RESPONSES_DIR}, skipping")
            continue

        by_id = {}
        parse_errors = []
        for fp in files:
            with open(fp, "r", encoding="utf-8") as f:
                raw = f.read()
            try:
                items = extract_json_array(raw)
            except Exception as e:
                print(f"  ERROR parsing {fp}: {e}")
                parse_errors.append(fp)
                continue
            for item in items:
                item_id = item.get("id")
                if not item_id:
                    continue
                by_id[item_id] = item

        out_path = os.path.join(RESULTS_DIR, f"predictions_{method}.jsonl")
        n_valid = 0
        with open(out_path, "w", encoding="utf-8") as f:
            for ex_id in ids_in_order:
                item = by_id.get(ex_id)
                if item is None:
                    record = empty_record()
                    row = {"id": ex_id, "method": method, "record": record,
                           "valid_json": False, "validation_problems": ["no matching id in any response file"],
                           "latency_sec": None}
                else:
                    record = build_record(item)
                    is_valid, problems = validate_record(record)
                    n_valid += int(is_valid)
                    row = {"id": ex_id, "method": method, "record": record,
                           "valid_json": is_valid, "validation_problems": problems,
                           "latency_sec": None}
                f.write(json.dumps(row, ensure_ascii=False) + "\n")

        print(f"wrote {out_path} ({n_valid}/{len(ids_in_order)} valid, "
              f"{len(ids_in_order) - len(by_id)} missing ids, {len(parse_errors)} unparseable files)")


if __name__ == "__main__":
    main()
