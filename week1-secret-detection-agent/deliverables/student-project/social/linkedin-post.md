DRAFT — edit before posting. Attach paper/main.pdf when you publish.

---

Secret scanners tell you "this string looks like a credential." They don't tell you whether it's actually live and exploitable.

For Week 1 of an AI-native agent design sprint, I built a small Bayesian agent that decides ignore / verify / remove for a scanner finding — the problem in one sentence: the agent observes a flagged string, and must choose an action because whether it's a live credential is not known.

Why I designed it this way: instead of asking an LLM to just "decide," I made the belief update explicit — a prior probability, three pieces of evidence (format match, file path, commit age), each with a labeled likelihood, combined into a posterior via Bayes' rule, then compared against a cost-aware threshold.

What I found: a slightly more conservative decision threshold eliminated every missed-live-secret failure in my 32 simulated test cases, at a lower total cost than a "just verify everything" baseline — even though it meant sending more cases to manual review.

The biggest limitation, stated plainly: my likelihood numbers are assumptions, not measurements. That's the open question I most want feedback on — if you work with secret scanners (GitGuardian, gitleaks, trufflehog, GitHub's native scanning, etc.), what evidence do you actually trust most to separate a real leak from noise?

Full preprint attached. Would love pushback on the model, the thresholds, or anything I'm missing.

#AIagents #Bayesian #DevSecOps #SecretScanning
