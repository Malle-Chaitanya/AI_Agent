"""Revoke OAuth / app access. Demo: simulate; production: Google Admin SDK, Microsoft Graph."""
from typing import Any, Dict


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
