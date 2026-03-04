"""
Fetch shadow IT applications from CloudFuze Manage (Java SecurityHub API).
Uses BASE_URL, ADMIN_CLOUD_ID, TOKEN from config. Returns apps with scopes for risk analysis.
"""
from typing import Any, Dict, List

try:
    from config import BASE_URL, SHADOW_IT_PATH, ADMIN_CLOUD_ID, TOKEN
except ImportError:
    BASE_URL = None
    SHADOW_IT_PATH = "common/shadowIT"
    ADMIN_CLOUD_ID = None
    TOKEN = None


def _normalize_app(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Map API item to agent shape: appId, name, adminCloudId, vendor, scopes, riskScore, riskLabel."""
    name = raw.get("displayName") or raw.get("description") or raw.get("applicationId") or raw.get("appId") or "?"
    app_id = raw.get("applicationId") or raw.get("appId") or raw.get("id", "")
    risk_label = raw.get("riskLabel") or raw.get("riskLevel")
    scopes = raw.get("scopes") or raw.get("oauthScopes") or raw.get("permissions")
    if not isinstance(scopes, list):
        scopes = list(scopes) if scopes else []
    return {
        "appId": app_id,
        "applicationId": app_id,
        "name": name,
        "displayName": name,
        "adminCloudId": raw.get("adminCloudId", ""),
        "vendor": raw.get("vendor", ""),
        "scopes": scopes,
        "riskScore": raw.get("riskScore"),
        "riskLabel": risk_label if risk_label is not None else "—",
    }


def get_shadow_apps(admin_cloud_id: str = None, token: str = None) -> List[Dict[str, Any]]:
    """
    Fetch shadow IT applications from the Java SecurityHub API.
    Uses ADMIN_CLOUD_ID and TOKEN from config if not passed.
    Returns list of dicts with appId, name, adminCloudId, vendor, scopes, riskScore, riskLabel.
    """
    base_url = BASE_URL
    admin_id = admin_cloud_id or ADMIN_CLOUD_ID
    auth_token = token or TOKEN

    if not base_url or not auth_token:
        print("get_shadow_apps: set BASE_URL and TOKEN in .env to use the Manage API.")
        return []

    if not admin_id:
        print("get_shadow_apps: set ADMIN_CLOUD_ID in .env (or pass admin_cloud_id).")
        return []

    try:
        import requests
    except ImportError:
        print("get_shadow_apps: install 'requests' (pip install requests).")
        return []

    path = SHADOW_IT_PATH.lstrip("/")
    url = f"{base_url}/{path}"
    headers = {"Authorization": f"Bearer {auth_token}"}
    params = {"adminCloudId": admin_id, "pageNo": 1, "pageSize": 100}

    try:
        response = requests.get(url, headers=headers, params=params, timeout=30)
        response.raise_for_status()
        body = response.json()
    except requests.RequestException as e:
        print(f"get_shadow_apps: API request failed — {e}")
        return []
    except ValueError as e:
        print(f"get_shadow_apps: invalid JSON — {e}")
        return []

    data = body.get("data")
    if not isinstance(data, list):
        print("get_shadow_apps: API did not return a 'data' array.")
        return []

    # Ensure adminCloudId/vendor on each app for revoke
    out = []
    for item in data:
        app = _normalize_app(item)
        if not app.get("adminCloudId"):
            app["adminCloudId"] = admin_id
        out.append(app)
    return out
