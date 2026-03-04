"""Policy-driven risk analysis. No LLM; uses risk_policy.json only."""
import json
from typing import Any, Dict

from config import POLICY_PATH


def load_policy() -> Dict[str, Any]:
    """Load risk policy from config path."""
    with open(POLICY_PATH, encoding="utf-8") as f:
        return json.load(f)


def risk_analysis(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Compute Risk Score (raw; higher = riskier) and level from state using policy file.

    Risk Score formula (all from policies/risk_policy.json):
      risk_score = sum(scope_risk[scope]) + publisher_risk[publisher]
                  + external_shares * external_domain + public_links * public_link

    Example (Medium, unknown publisher, drive.write, 3 ext shares, 2 public links):
      scopes: userinfo.profile=1 + drive.write=10 = 11
      publisher unknown: 6
      external: 3*6 + 2*8 = 18+16 = 34
      total risk_score = 11+6+34 = 51  (or 81 if policy values differ)

    Output: risk_score, risk_level (LOW/MEDIUM/HIGH), recommendation.
    """
    policy = load_policy()
    scope_risk = policy["scope_risk"]
    publisher_risk = policy["publisher_risk"]
    external_sharing = policy["external_sharing"]
    thresholds = policy["risk_thresholds"]

    score = 0

    # Scope risk
    scopes = state.get("scopes") or []
    for scope in scopes:
        score += scope_risk.get(scope, 2)

    # Publisher risk
    publisher = (state.get("publisher") or "unknown").lower()
    if publisher in publisher_risk:
        score += publisher_risk[publisher]
    else:
        score += publisher_risk["unknown"]

    # External sharing
    ext = state.get("external_shares") or 0
    pub_links = state.get("public_links") or 0
    score += ext * external_sharing["external_domain"]
    score += pub_links * external_sharing["public_link"]

    # Classification
    low_thresh = thresholds["low"]
    medium_thresh = thresholds["medium"]
    if score >= medium_thresh:
        level = "HIGH"
        recommendation = "revoke_app"
    elif score >= low_thresh:
        level = "MEDIUM"
        recommendation = "review"
    else:
        level = "LOW"
        recommendation = "allow"

    return {
        "risk_score": score,
        "risk_level": level,
        "recommendation": recommendation,
    }
