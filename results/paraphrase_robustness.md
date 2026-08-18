# Paraphrase Robustness

20 base examples, each with 2 hand-written paraphrases (same meaning, same gold label, different wording) -- 60 texts total. `group_consistency_rate` = fraction of the 20 groups where all 3 variants got the identical (event_type, direction, magnitude) prediction. High consistency with LOW accuracy just means the method is stubbornly wrong in the same way every time, not that it understands the text -- read this next to the accuracy columns, not instead of them.

| Method | Group consistency | Direction accuracy (original) | Direction accuracy (paraphrases) |
|---|---|---|---|
| rule_based | 0.6 | 0.6 | 0.4 |
| sentiment | 0.4 | 0.3 | 0.275 |
| zero_shot | 0.95 | 0.95 | 0.95 |
| few_shot | 0.95 | 0.95 | 0.95 |

## Per-field consistency

| Method | event_type | direction | magnitude |
|---|---|---|---|
| rule_based | 0.75 | 0.75 | 0.8 |
| sentiment | 1.0 | 0.4 | 1.0 |
| zero_shot | 1.0 | 1.0 | 0.95 |
| few_shot | 1.0 | 1.0 | 0.95 |
