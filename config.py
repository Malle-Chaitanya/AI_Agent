"""Configuration for Shadow IT Agent. Java API auth: BASE_URL, ADMIN_CLOUD_ID, TOKEN. Legacy: SHADOW_IT_API_URL."""
import os

# Java SecurityHub API (preferred)
BASE_URL = (os.environ.get("BASE_URL") or "https://cloudfuzehost.com/cfcommon/api").rstrip("/")
SHADOW_IT_PATH = os.environ.get("SHADOW_IT_PATH", "common/shadowIT").strip()  # or "common/agent/shadowIT"
ADMIN_CLOUD_ID = os.environ.get("ADMIN_CLOUD_ID", "").strip() or None
TOKEN = os.environ.get("TOKEN", "").strip() or None

# Legacy / fallback
SECURITY_HUB_URL = os.environ.get("SECURITY_HUB_URL", "http://localhost:8080")
SHADOW_IT_API_URL = os.environ.get("SHADOW_IT_API_URL", "").strip() or None

SECONDS_PER_APP_ESTIMATE = 2

# Demo mode: simulate revoke (no real API calls). Set DEMO_MODE=true for manager demos.
DEMO_MODE = (os.environ.get("DEMO_MODE", "").strip().lower() in ("1", "true", "yes"))
