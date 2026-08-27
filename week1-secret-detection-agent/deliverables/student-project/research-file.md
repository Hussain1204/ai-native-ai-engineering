# Research File — Secret Detection Agent

## Experience level
Beginner. First time building an agent that reasons explicitly about hidden state and belief, rather than a standard chatbot or classifier.

## Selected problem
> The agent observes a string flagged by an automated scanner in a code commit or CI log. It must select **ignore, verify, or remove** because whether the string is a **live, exploitable credential** (vs. a false positive) is not known.

## Project objective
Design and test an AI agent that decides what to do with a secret-scanner finding under uncertainty, using an explicit probability model (prior → evidence → posterior → threshold → action) instead of a single opaque model call. Same problem is used across the agent design, probability model, experiment, preprint, and public discussions.

## Type of agent
A rules + probability agent (naive-Bayes belief update over structured evidence, not an LLM classifier), with an explicit action policy and a defined cost table for wrong decisions. Optionally wrapped in a small script; no live API integration is required for Week 1.

## Information the agent does NOT have
- Whether the flagged string is currently a valid, active credential on the provider's side (only the provider/API owner could confirm this by testing or revoking it)
- Developer intent (test fixture vs. accidental paste vs. deliberate hardcoding)
- Whether the string has already been used maliciously
- Full commit history/context beyond what the scanner and repo metadata expose

## Technical terms
Secret scanning, false positive / false negative, entropy-based detection, regex/format-based detection, push protection, credential validity check, false-positive fatigue, precision/recall, git history mining, PII/PHI vs. credential distinction, Bayesian belief update, likelihood ratio, naive independence assumption, decision threshold, calibration.

## Search queries used
- "secret scanning false positive rate"
- "GitHub push protection secret detection"
- "gitleaks vs trufflehog accuracy"
- "GitGuardian state of secrets sprawl"
- "entropy detection API key false positive"
- "secret leakage GitHub research paper"

## Reddit communities (verified active, Aug 2026)
| Community | Why relevant |
|---|---|
| r/netsec | Technical security research and tool discussion; frequent secret-scanning/tooling threads |
| r/cybersecurity | Broader practitioner discussion, good for "how do you actually handle scanner alerts" questions |
| r/AskNetsec | Q&A format — good fit for direct questions about false-positive handling |
| r/devops | Where secret scanners are actually wired into CI/CD; practical friction lives here |
| r/sysadmin | Vendor/tool comparison threads (CrowdStrike, GitGuardian, etc.) surface real operational pain points |
| r/blueteamsec | Defensive-security-specific; detection engineering and alert-triage discussion |

*(6 selected, within the 5–10 range; will drop any that turn out inactive or off-topic once I start posting.)*

## Relevant X accounts / researchers
To be finalized once I do the X discussion pass (Section 6) — I'll follow accounts of the "How Bad Can It Git?" authors, GitGuardian's research team, and maintainers of gitleaks/trufflehog, plus general appsec/DevSecOps practitioners, rather than only large generic "AI" accounts.

## Five useful sources
1. Meli, McNiece, and Reaves, "How Bad Can It Git? Characterizing Secret Leakage in Public GitHub Repositories" (NDSS 2019) — the first large-scale, longitudinal study of secret leakage on GitHub, built from a real-time scan of public commits plus a snapshot covering 13% of open-source repos. Grounds the base-rate/prior problem.
2. The same paper's finding that many leaked secrets are removed within the first few hours, but secrets that survive the first day tend to stay exposed indefinitely — informs the "time since commit" evidence variable in my model.
3. GitGuardian's 2024 State of Secrets Sprawl report, cited in later academic work, found over 23 million secrets leaked into public repositories that year, roughly 25% more than the year before — shows this is a growing problem, not a solved one.
4. GitHub's March 2026 secret-scanning update, which added 28 new detectors across 15 providers and enabled push protection by default for 39 more patterns, including validity checks for some token types — shows industry tools already do a partial "verify" step (checking if a key is still active), which maps directly onto my agent's action space.
5. A more recent paper on a tool called Argus reports combining key content, file context, and project structure to cut false positives, reaching high precision and recall on benchmark repos — useful as a "what does a more sophisticated version of my agent look like" comparison, and a source of realistic evidence variables (file context, project structure) beyond raw string matching.

## Questions I want answered by the communities
- Which single piece of evidence do practitioners trust most to separate a real leak from a fixture/test key?
- What's the real-world cost of a missed live secret vs. an ignored alert that turns into "alert fatigue" — which do teams actually fear more?
- Is commit recency (a secret added yesterday vs. sitting there for two years) actually predictive in practice, or is that an assumption I should drop?
- What hidden state am I missing? (e.g., "secret was live but already rotated" as a distinct state from "never live")
- What's a realistic false-positive rate teams tolerate before they start ignoring the scanner entirely?

## AI prompts used and notable errors
- Used the standard "I am a beginner, help me prepare my research" prompt from the assignment.
- Notable AI error to watch: an early instinct was to treat "file path contains `test/`" as a near-certain signal of a false positive — the Meli et al. paper's finding on `.ssh`/dotfiles repos containing real leaked RSA keys is a reminder that path-based heuristics need real likelihoods, not just intuition, and should be validated against actual community answers, not just literature.
