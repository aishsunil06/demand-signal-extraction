"""
Same idea as build_llm_prompts.py, but for data/paraphrase_dataset.jsonl
(60 rows: 20 base examples x [original, paraphrase_1, paraphrase_2]).

Usage:
    python src/build_paraphrase_llm_prompts.py

Writes llm_prompts_paraphrase/<method>_batch_NN.txt. After pasting each
through ChatGPT, save the reply to llm_responses_paraphrase/<same filename>,
then run src/parse_paraphrase_llm_responses.py.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from run_paraphrase_extraction import load_paraphrase_dataset
from build_llm_prompts import build_batch_prompt

PROMPTS_DIR = os.path.join(os.path.dirname(__file__), "..", "llm_prompts_paraphrase")

BATCH_SIZE = 20


def main():
    examples = load_paraphrase_dataset()
    os.makedirs(PROMPTS_DIR, exist_ok=True)
    n_batches = math.ceil(len(examples) / BATCH_SIZE)

    for method in ["zero_shot", "few_shot"]:
        few_shot = method == "few_shot"
        for b in range(n_batches):
            batch = examples[b * BATCH_SIZE:(b + 1) * BATCH_SIZE]
            if not batch:
                continue
            prompt = build_batch_prompt(batch, few_shot)
            out_path = os.path.join(PROMPTS_DIR, f"{method}_batch_{b + 1:02d}.txt")
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(prompt)
            print(f"wrote {out_path} ({len(batch)} examples)")

    print(f"\n{n_batches} batches per method ({n_batches * 2} total prompts). "
          f"Paste each into ChatGPT, save the reply to "
          f"llm_responses_paraphrase/<same filename>, then run: "
          f"python src/parse_paraphrase_llm_responses.py")


if __name__ == "__main__":
    main()
