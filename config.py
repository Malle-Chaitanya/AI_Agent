"""Configuration for AI SaaS Governance Agent. Policy path resolved from project root."""
import os

# Project root: directory containing config.py (AI Agent folder)
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
POLICY_PATH = os.path.join(PROJECT_ROOT, "policies", "risk_policy.json")
