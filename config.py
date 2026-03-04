"""Configuration for AI SaaS Governance Agent. Policy path resolved from project root."""
import os

# Project root: directory containing config.py (AI Agent folder)
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
POLICY_PATH = os.path.join(PROJECT_ROOT, "policies", "risk_policy.json")

# SecurityHub (Java) base URL for shadow-apps revoke API. Set in .env as SECURITY_HUB_URL to connect.
SECURITY_HUB_URL = os.environ.get("SECURITY_HUB_URL", "http://localhost:8080")

# CloudFuze shadow IT list API (GET). Set SHADOW_IT_API_URL in .env (no default).
SHADOW_IT_API_URL = os.environ.get("SHADOW_IT_API_URL", "").strip() or None
