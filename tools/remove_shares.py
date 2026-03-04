"""Remove external/public sharing. Demo: simulate; production: Google Drive API, SharePoint API."""
from typing import Any, Dict


def remove_external_public_shares(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Remove external sharing for the user.
    Only invoked after admin approval.
    """
    user = state.get("user", "")
    action = f"Removed external sharing for {user}"
    print(action)

    # Production: Google Drive API, Microsoft SharePoint API
    actions_taken = list(state.get("actions_taken") or [])
    actions_taken.append(action)
    return {"actions_taken": actions_taken}
