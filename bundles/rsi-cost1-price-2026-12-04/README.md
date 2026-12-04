# RSI-COST-1 — the price of capacity vs the price of reuse

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

Build cost is counted in the same units for both routes: **development labels read + stored
items**. For each (dev budget, library cap) we measure sealed coverage; the price is the
cheapest `D + C` that reaches 90%.

| route | price | composition | coverage |
|---|---|---|---|
| REDUNDANT (8 motifs) | **32** | 16 labels + 16 items | 1.00 |
| INDEP | **80** | 8 labels + 72 items | 1.00 |

Ratio **2.5×**. At equal cost 64, redundant covers **1.00** vs independent **0.58**.
H1–H4 CONFIRMED; verdict **PRICE_LAW_CONFIRMED**.

The capacity-vs-redundancy choice is now a price, not a preference: reuse is 2.5× cheaper to
reach the same sealed coverage on this substrate.

Limit: constructed permutation substrate; cost counts labels + items, not wall-clock or money;
6 worlds; same team; 0 external attestations.

```bash
python3 verify_cost1_offline.py .
```
