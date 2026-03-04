"""
Agent state: last fetched apps, last risk-analyzed apps, last plan.
Used by command_router to support "remove high risk", "execute plan", etc.
"""
from typing import Any, Dict, List

# Module-level state (single session)
last_apps: List[Dict[str, Any]] = []
last_risk_apps: List[Dict[str, Any]] = []
last_plan: Dict[str, Any] = None


def set_last_apps(apps: List[Dict[str, Any]]) -> None:
    global last_apps
    last_apps = list(apps)


def set_last_risk_apps(apps: List[Dict[str, Any]]) -> None:
    global last_risk_apps
    last_risk_apps = list(apps)


def set_last_plan(plan: Dict[str, Any]) -> None:
    global last_plan
    last_plan = plan


def get_last_apps() -> List[Dict[str, Any]]:
    return last_apps


def get_last_risk_apps() -> List[Dict[str, Any]]:
    return last_risk_apps


def get_last_plan() -> Dict[str, Any]:
    return last_plan


def clear_after_revoke() -> None:
    """Clear in-memory apps after revoke so next 'remove' requires a fresh fetch."""
    global last_apps, last_risk_apps, last_plan
    last_apps = []
    last_risk_apps = []
    last_plan = None
