# AI SaaS Governance Agent

LangGraph-powered agent that detects shadow SaaS risk, notifies the admin, and remediates (revoke app / remove external shares) only after admin approval.

## Quick start

1. Ensure `.env` has `OPENAI_API_KEY` set.
2. From the `AI Agent` folder:
   ```bash
   venv\Scripts\activate
   python main.py
   ```
3. Step 1 runs risk analysis and notifies the admin. Step 2: at the prompt, type `y` to approve remediation (or `n` to reject).

## Project layout

- `agent/` — `state.py` (GovernanceState), `graph.py` (LangGraph flow)
- `tools/` — `risk_analysis.py`, `risk_reasoning.py`, `notify_admin.py`, `remove_apps.py`, `remove_shares.py`, `remediation_summary.py`
- `policies/` — `risk_policy.json` (policy-driven scoring; no hardcoding)
- `services/` — `app_discovery.py` (mock data; replace with CloudFuze/Google/Microsoft APIs)
- `config.py` — project root and policy path
- `main.py` — two-step demo entry point

## Flow

1. **Analysis:** collect_user_data (from app_discovery) -> risk_analysis (policy) -> risk_reasoning (LLM) -> decision.
2. **Notify:** If HIGH risk or external shares, notify_admin -> END (wait for approval).
3. **Remediate:** On second run with `admin_approved=True`, remove_apps -> remove_shares -> remediation_summary -> END.

## Demo scenario

User `rahul@company.com`, app Medium, scopes `drive.write`, external shares 3. Risk score HIGH -> admin notified -> approve -> revoke app and remove shares -> governance report.
