#!/usr/bin/env python3
"""Validate every committed prediction file against the shared record schema.

The four extraction methods write the same record shape so they can be scored
the same way. `src/evaluate.py` assumes that invariant; nothing enforced it
until this script.

One known exception is tolerated, by count rather than by ignoring the file.
The DistilBERT extension classifies the three categorical fields and
deliberately does not model `numeric_magnitude` (`finetune_distilbert.py`
line 155, "not modeled"). So whenever it predicts `magnitude=explicit_numeric`
the record is structurally invalid — the head that would supply the number
does not exist. That is a real limitation of the extension, not a data error,
and it is recorded here as a ceiling: the count may fall, never rise.

Worth noting alongside it: those rows carry `"validation_problems": []`,
because the generating script writes that field without running the validator.
The field is unreliable, which is the reason this check reads the record
itself.
"""

from __future__ import annotations

import glob
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from schema import validate_record  # noqa: E402

MAX_REPORTED_PER_FILE = 3

#: path -> the number of invalid records that are structurally expected.
#: A ratchet: fewer is fine and tightens the budget, more is a failure.
KNOWN_INVALID = {
    "results/distilbert_predictions.jsonl": 7,
}


def main() -> int:
    paths = sorted(glob.glob("results/*predictions*.jsonl"))
    if not paths:
        print("no prediction files found", file=sys.stderr)
        return 1

    failed = False
    for path in paths:
        bad = 0
        rows = 0
        with open(path, encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, 1):
                line = line.strip()
                if not line:
                    continue
                rows += 1
                record = json.loads(line).get("record")
                valid, problems = validate_record(record)
                if not valid:
                    bad += 1
                    if bad <= MAX_REPORTED_PER_FILE:
                        print(f"  {path}:{line_number}: {problems}")

        allowed = KNOWN_INVALID.get(path, 0)
        if bad > allowed:
            print(f"{path}: {rows} records, {bad} invalid, only {allowed} allowed  FAIL")
            failed = True
        elif bad:
            print(f"{path}: {rows} records, {bad} invalid (known, budget {allowed})")
            if bad < allowed:
                print(
                    f"  note: below the budget — lower KNOWN_INVALID['{path}'] "
                    f"to {bad} to keep the ratchet tight"
                )
        else:
            print(f"{path}: {rows} records, OK")

    if failed:
        return 1
    print(f"\n{len(paths)} prediction files check out")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
