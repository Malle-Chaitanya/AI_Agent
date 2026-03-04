"""
Revoke shadow app access via CloudFuze Manage Java API.
PUT /vendor/revoke/shadowapp/{adminCloudId}/{applicationId}?vendorName=
"""
import time
from typing import Any, Dict, List

try:
    from config import BASE_URL, TOKEN, ADMIN_CLOUD_ID, DEMO_MODE
except ImportError:
    BASE_URL = None
    TOKEN = None
    ADMIN_CLOUD_ID = None
    DEMO_MODE = False


def revoke_shadow_app(
    admin_cloud_id: str,
    application_id: str,
    vendor: str,
    token: str = None,
) -> Dict[str, Any]:
    """
    Revoke a single shadow app. Returns {"ok": True} or error dict.
    """
    base_url = BASE_URL
    auth_token = token or TOKEN
    if not base_url or not auth_token:
        return {"ok": False, "error": "BASE_URL and TOKEN required in .env"}
    url = f"{base_url}/vendor/revoke/shadowapp/{admin_cloud_id}/{application_id}"
    headers = {"Authorization": f"Bearer {auth_token}"}
    params = {"vendorName": vendor or "unknown"}
    try:
        import requests
        response = requests.put(url, headers=headers, params=params, timeout=30)
        response.raise_for_status()
        return {"ok": True, "data": response.json() if response.content else {}}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def revoke_access(apps: List[Dict[str, Any]], token: str = None) -> Dict[str, Any]:
    """
    Revoke access for all given shadow applications via Java API.
    When DEMO_MODE is true, simulates success (no API calls) for manager demos.
    Returns removed_apps (names), failed_apps, execution_time_seconds, and demo_mode (bool).
    """
    removed: List[str] = []
    failed: List[Dict[str, str]] = []
    start = time.time()

    if DEMO_MODE:
        # Simulate revoke: no API calls, all apps "removed" for demo
        for app in apps:
            name = app.get("name") or app.get("displayName", app.get("applicationId") or app.get("appId", "?"))
            removed.append(name)
        time.sleep(min(1.5, 0.3 * len(apps)))  # brief delay so it feels real
        return {
            "removed_apps": removed,
            "failed_apps": [],
            "execution_time_seconds": round(time.time() - start, 2),
            "demo_mode": True,
        }

    auth_token = token or TOKEN
    if not auth_token:
        return {
            "removed_apps": [],
            "failed_apps": [{"name": "(all)", "error": "TOKEN not set in .env"}],
            "execution_time_seconds": 0,
            "demo_mode": False,
        }
    if not BASE_URL:
        return {
            "removed_apps": [],
            "failed_apps": [{"name": "(all)", "error": "BASE_URL not set in .env"}],
            "execution_time_seconds": 0,
            "demo_mode": False,
        }

    for app in apps:
        admin_id = (app.get("adminCloudId") or "").strip() or (ADMIN_CLOUD_ID or "")
        app_id = app.get("applicationId") or app.get("appId", "")
        vendor = (app.get("vendor") or "").strip() or "unknown"
        name = app.get("name") or app.get("displayName", app_id or "unknown")
        if not app_id:
            failed.append({"name": name or "?", "error": "Missing applicationId/appId"})
            continue
        if not admin_id:
            failed.append({"name": name, "error": "Missing adminCloudId (set ADMIN_CLOUD_ID in .env)"})
            continue
        result = revoke_shadow_app(admin_id, app_id, vendor, auth_token)
        if result.get("ok"):
            removed.append(name)
        else:
            err = result.get("error", "unknown")
            failed.append({"name": name, "error": err})

    return {
        "removed_apps": removed,
        "failed_apps": failed,
        "execution_time_seconds": round(time.time() - start, 2),
        "demo_mode": False,
    }
