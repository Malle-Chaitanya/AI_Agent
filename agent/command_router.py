"""
Command router: map admin prompt to tool selection and return response.
Uses list_shadow_apps or get_shadow_apps, risk_analysis, revoke_access, remediation_summary.
"""
from typing import Any, Dict, List, Tuple

from agent import state
from tools.get_shadow_apps import get_shadow_apps
from tools.list_shadow_apps import list_shadow_apps
from tools.remediation_summary import remediation_summary
from tools.revoke_access import revoke_access
from tools.risk_analysis import risk_analysis

try:
    from config import BASE_URL, TOKEN, ADMIN_CLOUD_ID, SECONDS_PER_APP_ESTIMATE
except ImportError:
    BASE_URL = None
    TOKEN = None
    ADMIN_CLOUD_ID = None
    SECONDS_PER_APP_ESTIMATE = 2


def _fetch_apps() -> List[Dict[str, Any]]:
    """Use Java API when BASE_URL+TOKEN+ADMIN_CLOUD_ID set, else legacy list_shadow_apps."""
    if BASE_URL and TOKEN and ADMIN_CLOUD_ID:
        return get_shadow_apps()
    return list_shadow_apps()


VALID_RISK_LABELS = ("HIGH", "CRITICAL", "LOW", "MEDIUM")


def _has_standard_risk_label(app: Dict[str, Any]) -> bool:
    """True if risk label is High, Critical, Low, or Medium."""
    label = (app.get("riskLabel") or app.get("riskLevel") or "").upper().strip()
    return label in VALID_RISK_LABELS


def _scopes_display(app: Dict[str, Any]) -> str:
    """Show scopes or 'No scopes mentioned' when risk label is not High/Critical/Low/Medium."""
    if not _has_standard_risk_label(app):
        return "No scopes mentioned"
    scopes = app.get("scopes") or []
    if not isinstance(scopes, list):
        scopes = list(scopes) if scopes else []
    if not scopes:
        return "No scopes mentioned"
    return ", ".join(str(s) for s in scopes[:5]) + (" ..." if len(scopes) > 5 else "")


def _build_plan(risk_apps: List[Dict[str, Any]]) -> Dict[str, Any]:
    high = [a for a in risk_apps if (a.get("riskLabel") or "").upper() in ("HIGH", "CRITICAL")]
    medium = [a for a in risk_apps if (a.get("riskLabel") or "").upper() == "MEDIUM"]
    low = [a for a in risk_apps if (a.get("riskLabel") or "").upper() == "LOW"]
    return {
        "high_risk": high,
        "medium_risk": medium,
        "low_risk": low,
        "estimated_time_seconds": len(high) * SECONDS_PER_APP_ESTIMATE,
    }


def route(prompt: str) -> Tuple[str, bool]:
    """
    Route admin prompt to tools. Returns (message_to_print, should_exit).
    Updates agent state (last_apps, last_risk_apps, last_plan).
    """
    pl = prompt.lower().strip()
    if pl in ("exit", "quit", "bye"):
        return "Bye.", True

    # ----- List shadow apps -----
    if "shadow" in pl and ("app" in pl or "it" in pl) and "risk" not in pl and "risky" not in pl:
        apps = _fetch_apps()
        if not apps:
            return (
                "No shadow IT apps fetched. Set BASE_URL, TOKEN, ADMIN_CLOUD_ID in .env for Manage API, "
                "or SHADOW_IT_API_URL for legacy.\n",
                False,
            )
        state.set_last_apps(apps)
        n = len(apps)
        lines = [f"Fetched {n} shadow IT app(s).", ""]
        for a in apps[:20]:
            risk = a.get("riskLabel") or a.get("riskLevel") or "—"
            scopes_str = _scopes_display(a)
            lines.append(f"  • {a.get('name', '?')} | Risk: {risk} | Scopes: {scopes_str}")
        if n > 20:
            lines.append(f"  ... and {n - 20} more.")
        lines.append("")
        lines.append("Say 'show risky shadow apps' for risk analysis, or 'remove all' to revoke.")
        return "\n".join(lines), False

    # ----- Risk analysis / show risky -----
    if "risk" in pl or "risky" in pl or "analyze" in pl:
        apps = state.get_last_apps()
        if not apps:
            apps = _fetch_apps()
            state.set_last_apps(apps)
        if not apps:
            return "Fetch shadow apps first (e.g. 'show shadow apps'), then ask for risk analysis.\n", False
        risk_apps = risk_analysis(apps)
        state.set_last_risk_apps(risk_apps)
        plan = _build_plan(risk_apps)
        state.set_last_plan(plan)
        high_n = len(plan["high_risk"])
        med_n = len(plan["medium_risk"])
        low_n = len(plan["low_risk"])
        lines = [
            "Top Risky Shadow Apps",
            "",
            f"Total: {len(risk_apps)} | High/Critical: {high_n} | Medium: {med_n} | Low: {low_n}",
            "",
            "Top 5 (by risk score):",
            "",
        ]
        for i, a in enumerate(risk_apps[:5], 1):
            reasons = a.get("reasons", [])
            reason_str = " | ".join(reasons[:3]) if reasons else "—"
            scopes_str = _scopes_display(a)
            lines.append(f"{i}. {a.get('name', '?')} — {a.get('riskLabel', '?')} (score: {a.get('riskScore', 0)})")
            lines.append(f"   Reason: {reason_str}")
            lines.append(f"   Scopes: {scopes_str}")
        if len(risk_apps) > 5:
            lines.append("")
            lines.append(f"   ... and {len(risk_apps) - 5} more risky apps.")
        lines.append("")
        lines.append(f"Recommended: revoke {high_n} high-risk app(s). Estimated time: ~{plan['estimated_time_seconds']} s.")
        lines.append("Say 'remove high risk apps' or 'execute plan' to revoke, or 'remove all' to revoke all.")
        return "\n".join(lines), False

    # ----- How long -----
    if any(x in pl for x in ("how long", "how much time", "time it take", "estimate")):
        apps = state.get_last_risk_apps() or state.get_last_apps()
        if not apps:
            return "Fetch shadow apps first ('show shadow apps'), then ask for estimate.\n", False
        n = len(apps)
        est = n * SECONDS_PER_APP_ESTIMATE
        return (
            f"Revoking {n} app(s) would take approximately {est} seconds. "
            "Say 'remove all' or 'remove high risk apps' to run.\n",
            False,
        )

    # ----- Execute plan / remove high risk -----
    if ("execute" in pl and "plan" in pl) or ("remove" in pl and "high" in pl):
        risk_apps = state.get_last_risk_apps()
        plan = state.get_last_plan()
        if not plan or not plan.get("high_risk"):
            return "Run risk analysis first ('show risky shadow apps'), then say 'execute plan' or 'remove high risk apps'.\n", False
        to_revoke = plan["high_risk"]
        result = revoke_access(to_revoke)
        state.clear_after_revoke()
        high_removed = len(result["removed_apps"])
        msg = remediation_summary(
            result["removed_apps"],
            result["execution_time_seconds"],
            high_removed=high_removed,
        )
        lines = ["Revoked:", ""]
        for name in result["removed_apps"]:
            lines.append(f"  - {name}")
        failed = result.get("failed_apps") or []
        if failed:
            lines.append("")
            lines.append("Failed:")
            for f in failed:
                lines.append(f"  - {f.get('name', '?')}: {f.get('error', 'unknown')}")
        lines.append("")
        lines.append(msg)
        if result.get("demo_mode"):
            lines.append("")
            lines.append("[Demo mode — no production changes were made.]")
        return "\n".join(lines), False

    # ----- Remove all -----
    if "remove" in pl and "all" in pl or "revoke" in pl and "all" in pl or "remove access" in pl:
        apps = state.get_last_apps()
        if not apps:
            return "No apps in memory. Say 'show shadow apps' first.\n", False
        result = revoke_access(apps)
        state.clear_after_revoke()
        lines = ["Removed:", ""]
        for name in result["removed_apps"]:
            lines.append(f"  - {name}")
        failed = result.get("failed_apps") or []
        if failed:
            lines.append("")
            lines.append("Failed:")
            for f in failed:
                lines.append(f"  - {f.get('name', '?')}: {f.get('error', 'unknown')}")
        lines.append("")
        lines.append(remediation_summary(result["removed_apps"], result["execution_time_seconds"]))
        if result.get("demo_mode"):
            lines.append("")
            lines.append("[Demo mode — no production changes were made.]")
        return "\n".join(lines), False

    # ----- Unknown -----
    return (
        "I can: 'show shadow apps', 'show risky shadow apps', 'remove all', 'remove high risk apps', "
        "'execute plan', 'how long'. Type 'exit' to quit.\n",
        False,
    )
