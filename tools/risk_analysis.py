"""
Risk analysis for shadow IT apps using data from Manage/MongoDB (via API).
No local risk scoring — riskScore, riskLabel, and reasons come from the API response.
"""
from typing import Any, Dict, List


def _normalize_score(score: Any) -> int:
    """Use API riskScore; default 0 if missing or invalid."""
    if score is None:
        return 0
    try:
        return int(score)
    except (TypeError, ValueError):
        return 0


def _normalize_label(label: Any) -> str:
    """Use API riskLabel; default LOW if missing."""
    if not label or not str(label).strip():
        return "LOW"
    return str(label).strip()


def risk_analysis(apps: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Use risk score and label from MongoDB (API). Optionally use reasons from API.
    Ensures each app has riskScore, riskLabel, reasons; sorts by risk (highest first).
    """
    for app in apps:
        score = _normalize_score(app.get("riskScore"))
        label = _normalize_label(app.get("riskLabel") or app.get("riskLevel"))
        reasons = app.get("reasons")
        if isinstance(reasons, list) and reasons:
            reasons = [str(r) for r in reasons]
        else:
            reasons = ["Risk from Manage"]

        app["riskScore"] = score
        app["riskLabel"] = label
        app["reasons"] = reasons

    # Sort by risk score descending (highest first)
    apps.sort(key=lambda a: (a["riskScore"], a.get("name") or ""), reverse=True)
    return apps
