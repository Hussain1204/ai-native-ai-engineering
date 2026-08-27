# Review Record

Three required reviews (practitioner, probability, preprint) — not yet run. Fill one row per AI comment received, and record whether you accepted or rejected it and why. Do not accept every comment automatically (per spec Section 11).

| AI tool | Review comment | Accept or reject | Reason | Change | Evidence |
|---|---|---|---|---|---|
| (pending) | | | | | |

## 11.1 Practitioner review — checklist to run
- Unrealistic assumptions?
- Missing users/stakeholders? (e.g., the developer who committed the secret, the security team, the affected third-party service)
- Deployment risks?
- Actions that could cause harm (e.g., auto-removing a secret that's actually a shared team credential still in active, legitimate use) or unnecessary work (e.g., flooding a team with "verify" for known-safe fixture files)?

## 11.2 Probability review — checklist to run
- Are the 3 hidden-state-relevant evidence variables (format, path, recency) the right ones, or is something important missing (e.g., "does this look like it belongs to a rotated-key pattern")?
- Are the assumed likelihoods (`src/agent.py`) defensible, or contradicted by anything found in the Reddit/X discussions?
- Is the naive-independence assumption a serious problem here (e.g., are path and recency actually correlated with each other, not just with the hidden state)?
- Are the 15%/60% and 8%/45% thresholds reasonable given the cost table, or arbitrary?

## 11.3 Preprint review — checklist to run
- Clear problem statement?
- Anything genuinely new, or just a restatement of known scanner behavior?
- Correct methods (is naive Bayes described accurately, limitations disclosed)?
- Good test design (32 simulated cases — strong enough, or does it need real labeled data)?
- Fair baseline (is "always verify" a reasonable baseline, or is there a better one, e.g. a pure regex-only baseline)?
- Limitations and ethics sections honest about the synthetic nature of the test data?
