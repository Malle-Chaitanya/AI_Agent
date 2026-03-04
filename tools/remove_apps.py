"""Revoke OAuth / app access. Demo: simulate; production: Google Admin SDK, Microsoft Graph, or SecurityHub revoke API."""
import time
from typing import Any, Dict, List


def remove_shadow_apps(apps: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Remove access for all given shadow applications. Returns removed app names and execution time.

    Production: call Java SecurityHub revoke API, e.g.:
        import requests
        from config import SECURITY_HUB_URL
        ids = [a["appId"] for a in apps]
        response = requests.post(f"{SECURITY_HUB_URL}/shadow-apps/revoke", json=ids)
        # then build removed list and use time.time() for execution_time_seconds
    """
    removed: List[str] = []
    start = time.time()

    for app in apps:
        name = app.get("name", app.get("appId", "unknown"))
        print(f"Revoking access for {name}...")
        # Demo: simulate API call; production: POST to SecurityHub /shadow-apps/revoke
        time.sleep(0.5)
        removed.append(name)

    execution_time_seconds = round(time.time() - start, 2)
    return {
        "removed_apps": removed,
        "execution_time_seconds": execution_time_seconds,
    }


def remove_unapproved_apps(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Revoke application OAuth access for the user.
    Only invoked after admin approval.
    """
    user = state.get("user", "")
    application = state.get("application", "")
    action = f"Revoked {application} OAuth access for {user}"
    print(action)

    # Production: Google Admin SDK revoke token, Microsoft Graph revoke consent
    actions_taken = list(state.get("actions_taken") or [])
    actions_taken.append(action)
    return {"actions_taken": actions_taken}
