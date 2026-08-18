# Entity Restriction Analysis

Follows up on instructor feedback that entity diversity (82 unique entities across 101 examples) makes a general rule-based extractor hard to build. Compares entity-match accuracy for an unrestricted rule-based extractor vs one restricted to a 12-entity lexicon (blue widgets, compact drones, garden hoses, wireless routers, yoga mats, insulated lunch boxes, folding bikes, espresso machines, desk lamps, hiking boots, umbrellas, board games), split by whether each example's gold entity falls inside that lexicon (in-scope, n=24) or outside it (out-of-scope, n=77).

| Method | In-scope accuracy | Out-of-scope accuracy | Overall accuracy |
|---|---|---|---|
| rule_based (unrestricted) | 0/24 (0.00) | 8/77 (0.10) | 8/101 (0.08) |
| rule_based_restricted (12-entity lexicon) | 22/24 (0.92) | 3/77 (0.04) | 25/101 (0.25) |
| zero_shot LLM | 24/24 (1.00) | 65/77 (0.84) | 89/101 (0.88) |
| few_shot LLM | 24/24 (1.00) | 63/77 (0.82) | 87/101 (0.86) |

**Reading this table:** the restricted lexicon extractor should score near-perfect in-scope (it's an exact lookup against the same list the in-scope examples were chosen from) and near-zero out-of-scope (it structurally cannot recognize a product it doesn't have a rule for). The unrestricted rule-based extractor should be mediocre everywhere -- worse than the restricted version in-scope, but at least attempting (and sometimes getting) out-of-scope entities. The LLM methods should be the only ones that hold up in BOTH columns, since they aren't using a fixed vocabulary at all.

**Where each is applicable:** a restricted lexicon is the right call only when the product catalog is small, known, and stable ahead of time (e.g. a retailer monitoring demand signals for its own 10-SKU product line) -- in that setting it's cheap, fast, fully interpretable, and as accurate as an LLM at zero API cost. It breaks down immediately for open-ended text about arbitrary products (news, reviews, social media), which is this project's actual setting -- there the unrestricted rule-based approach is a more honest floor, and the LLM methods are the only ones that generalize without needing the vocabulary enumerated by hand.

