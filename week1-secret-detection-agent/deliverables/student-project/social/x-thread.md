DRAFT — edit before posting. Attach paper/main.pdf to the first post.

1/ Secret scanners flag strings that *look* like credentials. They can't tell you if it's actually live. Built a small Bayesian agent to make that ignore/verify/remove call explicitly, instead of black-boxing it. Preprint attached. 🧵

2/ Problem, one sentence: agent observes a scanner hit, must choose ignore/verify/remove because whether it's a live, exploitable secret is not known.

3/ Model: prior P(live)=15% (assumed), updated by 3 evidence vars — format match strength, file path (prod vs. test/fixture), commit age — via naive-Bayes, compared to a cost-weighted threshold.

4/ Test: 32 simulated cases. A tighter threshold (8%/45% vs 15%/60%) cut missed-live-secret failures from 2 to 0, and beat a "verify everything" baseline on total cost.

5/ Biggest open question: my likelihoods are assumed, not measured. If you run secret scanning in prod — what signal do you actually trust most to separate a real leak from noise? Genuinely want to be told I'm wrong here.

6/ Full model, code, and 32 test cases are in the repo: [link]. Preprint: [attach PDF]
