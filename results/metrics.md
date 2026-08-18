# Evaluation Results

| Method | Valid JSON | Direction F1 | Event Type F1 | Magnitude F1 | Exact Match | Evidence Grounding |
|---|---|---|---|---|---|---|
| rule_based | 1.00 | 0.54 | 0.56 | 0.48 | 0.03 | 1.00 |
| sentiment | 1.00 | 0.32 | 0.04 | 0.07 | 0.01 | 1.00 |
| zero_shot | 1.00 | 0.90 | 0.87 | 0.61 | 0.47 | 1.00 |
| few_shot | 1.00 | 0.92 | 0.87 | 0.56 | 0.46 | 1.00 |

## Exact match by dataset category

| Method | real | synthetic | adversarial |
|---|---|---|---|
| rule_based | 0.03 | 0.0 | 0.1 |
| sentiment | 0.0 | 0.04 | 0.0 |
| zero_shot | 0.409 | 0.76 | 0.2 |
| few_shot | 0.379 | 0.72 | 0.3 |
