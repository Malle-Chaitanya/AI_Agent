"""Simulated SaaS app discovery. Replace with CloudFuze APIs / Google Admin SDK / Microsoft Graph later."""
from typing import Any, Dict


def discover_user_apps(user: str) -> Dict[str, Any]:
    """
    Return mock user-app record for demo (Shadow Applications scenario).
    In production: call OAuth logs, Google Admin SDK, Microsoft Graph, etc.
    """
    return {
        "user": user,
        "application": "Medium",
        "publisher": "unknown",
        "scopes": ["userinfo.profile", "drive.write"],
        "external_shares": 8,
        "public_links": 2,
        "risk_score": 0,
        "risk_level": "",
        "recommendation": "",
        "reasoning": "",
        "admin_notified": False,
        "admin_approved": None,
        "approval_context": "",
        "actions_taken": [],
        "remediation_summary": "",
    }
