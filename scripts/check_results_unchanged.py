#!/usr/bin/env python3
"""Fail if regenerated results differ from the committed ones, in substance.

Run the extractors and the scorer first, then this. It exists because a plain
`git diff` is too strict: every prediction record carries a `latency_sec`
field that is wall-clock timing, so an identical rerun on a different machine
always "differs". Timing is excluded; everything that encodes a result is not.

    python src/run_extraction.py --methods rule_based sentiment
    python src/evaluate.py
    python scripts/check_results_unchanged.py
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

#: Fields that legitimately vary between runs of identical code.
VOLATILE_FIELDS = {"latency_sec"}


def committed(path: str) -> str | None:
    result = subprocess.run(
        ["git", "show", f"HEAD:{path}"], capture_output=True, text=True
    )
    return result.stdout if result.returncode == 0 else None


def strip_volatile(obj):
    if isinstance(obj, dict):
        return {
            key: strip_volatile(value)
            for key, value in obj.items()
            if key not in VOLATILE_FIELDS
        }
    if isinstance(obj, list):
        return [strip_volatile(item) for item in obj]
    return obj


def compare_jsonl(path: str) -> list[str]:
    old_text = committed(path)
    if old_text is None:
        return [f"{path}: not committed"]
    old_lines = [line for line in old_text.splitlines() if line.strip()]
    new_lines = [
        line for line in Path(path).read_text().splitlines() if line.strip()
    ]
    if len(old_lines) != len(new_lines):
        return [f"{path}: {len(old_lines)} rows committed, {len(new_lines)} now"]

    problems = []
    for index, (old_line, new_line) in enumerate(zip(old_lines, new_lines), 1):
        old = strip_volatile(json.loads(old_line))
        new = strip_volatile(json.loads(new_line))
        if old != new:
            problems.append(f"{path}:{index}\n  committed: {old}\n  now:       {new}")
            if len(problems) >= 5:
                problems.append(f"{path}: ... further differences suppressed")
                break
    return problems


def compare_json(path: str) -> list[str]:
    old_text = committed(path)
    if old_text is None:
        return [f"{path}: not committed"]
    old = strip_volatile(json.loads(old_text))
    new = strip_volatile(json.loads(Path(path).read_text()))
    if old == new:
        return []
    return [f"{path}: differs\n  committed: {old}\n  now:       {new}"]


def main() -> int:
    targets_jsonl = [
        "results/predictions_rule_based.jsonl",
        "results/predictions_sentiment.jsonl",
    ]
    targets_json = ["results/metrics.json"]

    problems: list[str] = []
    for path in targets_jsonl:
        problems += compare_jsonl(path)
    for path in targets_json:
        problems += compare_json(path)

    if problems:
        print("regenerated results differ from the committed ones:\n")
        for problem in problems:
            print(f"  {problem}")
        return 1

    checked = len(targets_jsonl) + len(targets_json)
    print(f"{checked} result files reproduce exactly (timing fields excluded)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
