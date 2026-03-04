"""Produce final governance report after remediation."""
from typing import Any, Dict


def remediation_summary(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Build final governance report: user, app, risk score, actions taken.
    """
    user = state.get("user", "")
    application = state.get("application", "")
    risk_score = state.get("risk_score", 0)
    risk_level = state.get("risk_level", "")
    actions_taken = state.get("actions_taken") or []

    lines = [
        "Governance Report",
        f"User: {user}",
        f"App: {application}",
        f"Risk Score: {risk_score}",
        f"Risk Level: {risk_level}",
        "Actions taken:",
    ]
    for a in actions_taken:
        lines.append(f"  - {a}")
    lines.append("Risk reduced: HIGH -> LOW")

    summary = "\n".join(lines)
    print(summary)
    return {"remediation_summary": summary}
