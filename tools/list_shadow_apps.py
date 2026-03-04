"""
Fetch shadow IT applications from the CloudFuze shadow IT API.
Set SHADOW_IT_API_URL in .env (e.g. .../agent/shadowIT?pageNo=1&pageSize=100).
"""
from typing import Any, Dict, List

try:
    from config import SHADOW_IT_API_URL
except ImportError:
    SHADOW_IT_API_URL = None


def _normalize_app(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Map CloudFuze API item to agent shape: appId, name, riskScore, riskLabel, scopes (if present)."""
    name = raw.get("displayName") or raw.get("description") or raw.get("appId") or "?"
    app_id = raw.get("applicationId") or raw.get("appId") or raw.get("id", "")
    risk_label = raw.get("riskLabel") or raw.get("riskLevel")
    scopes = raw.get("scopes") or raw.get("oauthScopes") or raw.get("permissions")
    if not isinstance(scopes, list):
        scopes = list(scopes) if scopes else []
    return {
        "appId": app_id,
        "applicationId": app_id,
        "name": name,
        "riskScore": raw.get("riskScore"),
        "riskLabel": risk_label if risk_label is not None else "—",
        "scopes": scopes,
        "adminCloudId": raw.get("adminCloudId", ""),
        "vendor": raw.get("vendor", ""),
    }


def list_shadow_apps() -> List[Dict[str, Any]]:
    """
    Fetch shadow IT applications from the CloudFuze API.
    Returns list of dicts with appId, name, riskScore, riskLabel (for display and for revoke).
    On API error returns empty list and prints a short message.
    """
    if not SHADOW_IT_API_URL:
        print("list_shadow_apps: set SHADOW_IT_API_URL in .env to fetch shadow IT apps.")
        return []

    try:
        import requests
    except ImportError:
        print("list_shadow_apps: install 'requests' (pip install requests) to use the live API.")
        return []

    try:
        response = requests.get(SHADOW_IT_API_URL, timeout=30)
        response.raise_for_status()
        body = response.json()
    except requests.RequestException as e:
        print(f"list_shadow_apps: API request failed — {e}")
        return []
    except ValueError as e:
        print(f"list_shadow_apps: invalid JSON — {e}")
        return []

    data = body.get("data")
    if not isinstance(data, list):
        print("list_shadow_apps: API did not return a 'data' array.")
        return []

    return [_normalize_app(item) for item in data]
