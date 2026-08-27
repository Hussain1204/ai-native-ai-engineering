# Probability Decision Record

**Case:** A secret scanner flags a string matching an `exact_provider_pattern` (e.g., a known AWS-style key shape) inside a file under `test_or_fixture`, committed `over_30_days` ago. Correct state (live credential vs. false positive) is not known.

| Item | Content |
|---|---|
| **Evidence** | Format = exact_provider_pattern; File path = test_or_fixture; Commit recency = over_30_days |
| **Hidden states** | `live` (real, exploitable credential) / `not_live` (test fixture, placeholder, expired, or already-rotated key) |
| **Beliefs** | Prior: P(live) = 15%, P(not_live) = 85% (assumed base rate for regex/entropy flags — see `research-file.md` limitation) |
| **Event** | Whether this specific credential could be used by an attacker before a human reviews it — this is what the user (security team) actually cares about |
| **Actions** | ignore / verify / remove |
| **Costs** | Missed live secret (ignore when live) = 10 (severe — real compromise risk); wasted remove (remove when not_live) = 3 (engineer time rotating a fake secret); verify = 1 regardless of truth (small, bounded analyst-time cost); correct ignore or correct remove = 0 |
| **Policy** | Standard: ignore if P(live) < 15%, verify if 15–60%, remove if > 60% |
| **Decision** | See calculation below |
| **Audit data** | Model version: `agent.py` v1 (naive-Bayes, 3 evidence variables); Policy version: `policy_standard`; Test run: `experiments/run_experiment.py`, seed=7, run on 2026-08-27 |

## Step-by-step

1. **Prior:** P(live) = 0.15, P(not_live) = 0.85 → prior odds = 0.15/0.85 = 0.176
2. **New evidence:** format = exact_provider_pattern, path = test_or_fixture, recency = over_30_days
3. **Likelihood ratios (assumed, see `src/agent.py`):**
   - format: LR = 0.80/0.30 = 2.67 (favors live)
   - path: LR = 0.10/0.55 = 0.18 (favors not_live — fixtures rarely hold live secrets)
   - recency: LR = 0.15/0.40 = 0.375 (favors not_live — old, unaddressed secrets are more often noise)
4. **Posterior odds** = 0.176 × 2.67 × 0.18 × 0.375 = 0.0317
5. **Posterior probability** P(live) = 0.0317 / 1.0317 ≈ **3.1%**
6. **Compare to threshold:** 3.1% < 15% → **Action: ignore**

## Note on comparability of historical cases
The likelihoods above are not drawn from a large, directly comparable historical dataset for this exact scenario — they're assumptions built from general findings in the literature (e.g., that fixture/test paths correlate with false positives, and that very old unaddressed secrets are less often "hot" incidents) rather than a labeled dataset of this project's own repos. This is flagged in `research-file.md` as something to correct once real Reddit/X community answers or real scanner logs are available — using a large but not-comparable dataset (e.g., a generic public leak-rate statistic) "only because it's easy to find" was deliberately avoided in favor of building explicit, checkable assumptions instead.
