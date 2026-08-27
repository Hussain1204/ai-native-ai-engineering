# Failure Analysis (Standard Policy) — 5 worst cases

## Case 4: Missed-Leak Failure — agent ignored a live secret
- Evidence: format=exact_provider_pattern, path=test_or_fixture, recency=under_24h
- Model's belief P(live) = 0.1248
- True (simulated) state: live
- Agent action: ignore
- Cost incurred: 10

## Case 9: Missed-Leak Failure — agent ignored a live secret
- Evidence: format=exact_provider_pattern, path=docs_or_readme, recency=over_30_days
- Model's belief P(live) = 0.1169
- True (simulated) state: live
- Agent action: ignore
- Cost incurred: 10

## Case 3: Borderline / Verify Outcome
- Evidence: format=exact_provider_pattern, path=prod_or_config, recency=over_30_days
- Model's belief P(live) = 0.3462
- True (simulated) state: not_live
- Agent action: verify
- Cost incurred: 1

## Case 7: Borderline / Verify Outcome
- Evidence: format=exact_provider_pattern, path=docs_or_readme, recency=under_24h
- Model's belief P(live) = 0.3704
- True (simulated) state: live
- Agent action: verify
- Cost incurred: 1

## Case 8: Borderline / Verify Outcome
- Evidence: format=exact_provider_pattern, path=docs_or_readme, recency=1_to_30_days
- Model's belief P(live) = 0.2917
- True (simulated) state: not_live
- Agent action: verify
- Cost incurred: 1

## Which error has the highest cost, and why

**Missed-Leak Failure has the highest cost (10 per occurrence)**, and is the only failure type that appears with a nonzero cost under the Conservative policy's near-zero result. A missed live secret means a real, exploitable credential stays live in a public or shared codebase — the downstream cost is a potential account/service compromise, which is categorically worse than the cost of a "Borderline/Verify" case (an analyst spends a few minutes checking something that turns out fine) or a "Wasted-Remove" case (an engineer rotates a credential that didn't need it). Both observed Missed-Leak failures (#4, #9) share a pattern worth flagging: an `exact_provider_pattern` match (strong evidence *for* live) was outweighed by a `test_or_fixture` or `docs_or_readme` path and older recency (evidence *against* live) enough to drop the posterior under the 15% ignore threshold — even though the format match alone should probably have been weighted more heavily. This is a concrete, testable design flaw in the Standard policy's threshold placement, not just bad luck.

## Policy comparison (from `results/metrics.md`)
The Conservative policy (thresholds 8%/45%) had **zero missed live secrets** across all 32 cases versus 2 for the Standard policy (15%/60%), at the cost of pushing more cases into "verify" (12 vs. 6) rather than "ignore." Total cost was lowest for Conservative (12) vs. Standard (26) vs. the always-verify baseline (32) — the baseline is byte-for-byte safe against missed leaks but wastes analyst time on every single case, which doesn't scale. This is real evidence that the Standard policy's ignore threshold is too permissive and should probably be lowered.
