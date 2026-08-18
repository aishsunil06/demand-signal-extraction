# Newsvendor Case Study (illustrative, not a rigorous demand model)

Toy setup: baseline demand mean=100.0, sigma=20.0, underage cost Cu=8.0/unit, overage cost Co=2.0/unit (critical ratio=0.80, z*=0.84). Each method's predicted direction/magnitude is mapped to a crude % demand shift (see `demand_multiplier` in the script), which sets an order quantity Q = mean + z*sigma. The GOLD label sets the 'true' demand distribution, so the oracle order quantity (using gold) is cost-optimal by construction; every method's excess cost is measured against that oracle.

| Method | Mean excess cost / example | Median excess cost | % examples with excess cost > 1.0 |
|---|---|---|---|
| rule_based | 45.1 | 7.91 | 0.564 |
| sentiment | 81.12 | 18.63 | 0.832 |
| zero_shot | 17.75 | 0.0 | 0.366 |
| few_shot | 22.95 | 0.0 | 0.396 |

**Reading this:** excess cost is the extra expected inventory cost (per example, in the same units as Cu/Co) from ordering based on a method's extracted direction/magnitude instead of the correct one. It compounds two kinds of error at once: getting direction wrong (ordering for a demand drop when demand actually rose, or vice versa) and getting magnitude wrong (right direction, wrong size, so still over/under-ordering). This is a small, illustrative example, not a claim about real inventory costs -- the direction/magnitude -> % demand shift mapping is a rough heuristic, and a real deployment would need an actual calibrated demand model, not this one.

