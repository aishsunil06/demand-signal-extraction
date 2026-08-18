# DistilBERT Comparison (same held-out 20-example val subset for all methods)

DistilBERT is fine-tuned on the other 81 examples and evaluated only on these 20 it never saw during training. Every other method is scored on the SAME 20 examples here (even though they were originally run/evaluated on the full 101), so this table is apples-to-apples -- it will NOT match the numbers in results/metrics.md, which use the full dataset. Only event_type/direction/magnitude are compared (DistilBERT doesn't model entity or evidence_span -- see finetune_distilbert.py).

| Method | Direction F1 | Event Type F1 | Magnitude F1 |
|---|---|---|---|
| rule_based | 0.53 | 0.69 | 0.36 |
| sentiment | 0.45 | 0.06 | 0.05 |
| zero_shot | 1.00 | 0.70 | 0.49 |
| few_shot | 0.70 | 0.70 | 0.51 |
| distilbert | 0.61 | 0.54 | 0.57 |

**Training behavior**: train loss went 4.8307 -> 0.5022 over 15 epochs, while val loss only went 4.6786 -> 2.8231. That gap (train loss near-zero, val loss still high) is a textbook overfitting signature on a training set this small (~80 examples) -- DistilBERT is memorizing training examples faster than it's learning generalizable patterns. Full curve in results/distilbert_training_log.json.


**Caveat**: 20 validation examples is a very small evaluation set -- F1 values here can swing a lot from a single example changing. Read this as illustrative of the overfitting risk fine-tuning on ~100 examples carries, not as a precise ranking.

