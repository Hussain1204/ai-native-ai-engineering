"""
Secret Detection Agent
-----------------------
Decides: ignore / verify / remove for a string flagged by a secret scanner,
because whether the string is a live, exploitable credential is not known.

All probabilities below are ASSUMPTIONS, not measured data. They should be
replaced with real numbers once real logs / community answers are available.
"""

# ---- Prior (ASSUMPTION) ----
# Rough intuition for regex/entropy-based scanners: most raw flags are noise.
P_LIVE = 0.15
P_NOT_LIVE = 1 - P_LIVE

# ---- Likelihoods (ASSUMPTIONS) ----
# Evidence 1: format match strength
LIK_FORMAT = {
    "exact_provider_pattern": {"live": 0.80, "not_live": 0.30},
    "generic_high_entropy":   {"live": 0.15, "not_live": 0.40},
    "placeholder_pattern":    {"live": 0.05, "not_live": 0.30},
}

# Evidence 2: file path context
LIK_PATH = {
    "prod_or_config": {"live": 0.75, "not_live": 0.25},
    "test_or_fixture": {"live": 0.10, "not_live": 0.55},
    "docs_or_readme":  {"live": 0.15, "not_live": 0.20},
}

# Evidence 3: commit recency
LIK_RECENCY = {
    "under_24h":     {"live": 0.50, "not_live": 0.30},
    "1_to_30_days":  {"live": 0.35, "not_live": 0.30},
    "over_30_days":  {"live": 0.15, "not_live": 0.40},
}


def posterior_p_live(fmt: str, path: str, recency: str) -> float:
    """Naive-Bayes update assuming conditional independence of the 3 evidence
    variables given the hidden state (a simplification — see limitations)."""
    o = P_LIVE / P_NOT_LIVE
    for table, key in ((LIK_FORMAT, fmt), (LIK_PATH, path), (LIK_RECENCY, recency)):
        lr = table[key]["live"] / table[key]["not_live"]
        o *= lr
    p_live = o / (1 + o)
    return p_live


def policy_standard(p_live: float) -> str:
    """Policy A: thresholds from the probability decision record."""
    if p_live < 0.15:
        return "ignore"
    if p_live <= 0.60:
        return "verify"
    return "remove"


def policy_conservative(p_live: float) -> str:
    """Policy B: lower thresholds — escalates earlier, tolerates more
    false-positive 'verify' noise in exchange for fewer missed live secrets."""
    if p_live < 0.08:
        return "ignore"
    if p_live <= 0.45:
        return "verify"
    return "remove"


def baseline_always_verify(p_live: float) -> str:
    """Baseline: ignore the model entirely, always send everything to a human
    for verification. Safe but doesn't scale — used for comparison only."""
    return "verify"


def ideal_action(true_state: str) -> str:
    """The action we'd want if we magically knew the true hidden state."""
    return "remove" if true_state == "live" else "ignore"


ACTION_COST = {
    # (agent_action, true_state): cost, higher = worse
    ("ignore", "live"): 10,     # missed a real leaked credential — severe
    ("ignore", "not_live"): 0,  # correct, no cost
    ("verify", "live"): 1,      # correct-ish, costs analyst time but catches it
    ("verify", "not_live"): 1,  # costs analyst time on a false alarm
    ("remove", "live"): 0,      # correct, secret revoked/removed
    ("remove", "not_live"): 3,  # wasted engineering time rotating a fake secret
}
