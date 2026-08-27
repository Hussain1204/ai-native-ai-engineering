# Results — 32 simulated test cases

Cost model: missed live secret = 10, wasted remove on false positive = 3, verify = 1 (always costs a bit of analyst time), correct ignore/remove = 0.

| Policy | Total cost | Missed live secrets | Wasted removes | Ignore / Verify / Remove counts |
|---|---|---|---|---|
| Standard (15%/60%) | 26 | 2 | 0 | 23 / 6 / 3 |
| Conservative (8%/45%) | 12 | 0 | 0 | 17 / 12 / 3 |
| Baseline: always verify | 32 | 0 | 0 | 0 / 32 / 0 |

Total cases: 32
