"""
Builds batched prompts for manually running the zero-shot / few-shot LLM
extractor through a chat UI (e.g. ChatGPT Plus) instead of the API.

Each batch file contains instructions + a numbered list of ~20 examples and
asks for a single JSON array back (one record per example, tagged with id),
so a whole batch is one copy-paste round trip instead of one per example.

Usage:
    python src/build_llm_prompts.py --method zero_shot
    python src/build_llm_prompts.py --method few_shot
    python src/build_llm_prompts.py --method both --batch-size 20

Writes to llm_prompts/<method>_batch_NN.txt. After running each prompt
through the chat UI, save the raw reply (just the JSON array, or the
message containing it) to llm_responses/<method>_batch_NN.txt, then run
src/parse_llm_responses.py to build results/predictions_<method>.jsonl.
"""

import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from run_extraction import load_dataset
from llm_extractor import SCHEMA_DESCRIPTION, FEW_SHOT_EXAMPLES

PROMPTS_DIR = os.path.join(os.path.dirname(__file__), "..", "llm_prompts")


def build_batch_prompt(batch, few_shot):
    parts = [SCHEMA_DESCRIPTION]
    parts.append(
        "\nYou will be given a NUMBERED LIST of separate texts. Return a single JSON "
        "ARRAY with exactly one JSON object per input text, in the same order, and "
        "include an \"id\" field in each object copied exactly from the input list "
        "(e.g. \"ex_0007\"). Do not merge, skip, or reorder items. Output ONLY the "
        "JSON array, no markdown fences, no commentary."
    )
    if few_shot:
        parts.append("\nExamples of correctly labeled single texts (for calibration only, not part of the batch):")
        for ex_text, ex_label in FEW_SHOT_EXAMPLES:
            parts.append(f'\nText: "{ex_text}"\nJSON: {json.dumps(ex_label)}')
    parts.append("\nNow extract records for this batch:\n")
    for ex in batch:
        parts.append(f'{ex["id"]}: "{ex["text"]}"')
    return "\n".join(parts)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--method", choices=["zero_shot", "few_shot", "both"], default="both")
    parser.add_argument("--batch-size", type=int, default=20)
    args = parser.parse_args()

    examples = load_dataset()
    os.makedirs(PROMPTS_DIR, exist_ok=True)

    methods = ["zero_shot", "few_shot"] if args.method == "both" else [args.method]
    n_batches = math.ceil(len(examples) / args.batch_size)

    for method in methods:
        few_shot = method == "few_shot"
        for b in range(n_batches):
            batch = examples[b * args.batch_size:(b + 1) * args.batch_size]
            if not batch:
                continue
            prompt = build_batch_prompt(batch, few_shot)
            out_path = os.path.join(PROMPTS_DIR, f"{method}_batch_{b + 1:02d}.txt")
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(prompt)
            print(f"wrote {out_path} ({len(batch)} examples)")

    print(f"\n{n_batches} batches per method. Paste each file's content into ChatGPT, "
          f"save the reply (the JSON array) to llm_responses/<same filename>, "
          f"then run: python src/parse_llm_responses.py")


if __name__ == "__main__":
    main()
