"""Notify admin when risk requires remediation. For demo: print to console; production: Slack, email, CloudFuze UI."""
from typing import Any, Dict


def notify_admin(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Build approval request and send to admin. Sets admin_notified and approval_context.
    Graph stops after this (two-step demo); next invoke passes admin_approved.
    """
    user = state.get("user", "")
    application = state.get("application", "")
    risk_score = state.get("risk_score", 0)
    risk_level = state.get("risk_level", "")
    recommendation = state.get("recommendation", "")
    scopes = state.get("scopes") or []
    external_shares = state.get("external_shares") or 0
    public_links = state.get("public_links") or 0
    reasoning = state.get("reasoning", "")

    lines = [
        "--- Admin approval required ---",
        f"User: {user}",
        f"Application: {application}",
        f"Risk Score: {risk_score}",
        f"Risk Level: {risk_level}",
        f"Scopes: {', '.join(scopes)}",
        f"External shares: {external_shares}, Public links: {public_links}",
        f"Recommendation: {recommendation}",
    ]
    if reasoning:
        lines.append(f"AI Reasoning: {reasoning}")
    lines.append("Recommended action: Revoke app and/or remove external shares.")
    lines.append("---")

    message = "\n".join(lines)
    print(message)

    # In production: send to Slack, email, or CloudFuze Manage UI
    return {
        "admin_notified": True,
        "approval_context": message,
    }

