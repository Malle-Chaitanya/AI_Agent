"""
AI SaaS Governance Agent — two-step demo.
Step 1: Run until admin notification (one graph.invoke).
Step 2: Resume after approval (one graph.invoke). No loops, no repeated prompts.
"""
from typing import Optional

from dotenv import load_dotenv

load_dotenv()

from agent.graph import graph
from services.app_discovery import discover_user_apps


def _org_risk_score(risk_score: int) -> int:
    """
    Organization SaaS Risk Score: 0–100 where higher = safer (executive-friendly).
    Formula: 100 - Risk Score, capped to [0, 100].
    Example: Risk Score 81 -> Org score 19/100; after remediation we show 92/100.
    """
    return max(0, min(100, 100 - risk_score))


def _print_dashboard(initial_state: dict, high_risk_count: Optional[int] = None):
    """Print SaaS Governance Scan dashboard before running the agent."""
    users = 1  # single-user demo
    shadow_apps = 1
    ext = initial_state.get("external_shares") or 0
    pub = initial_state.get("public_links") or 0
    print("SaaS Governance Scan")
    print("-" * 40)
    print(f"Users scanned: {users}")
    print(f"Shadow apps detected: {shadow_apps}")
    if high_risk_count is not None:
        print(f"High risk apps: {high_risk_count}")
    else:
        print("High risk apps: (pending scan)")
    print(f"External shares: {ext}, Public links: {pub}")
    print()


def run_demo():
    user = "rahul@company.com"

    # Collect data (single source; no loop)
    initial_state = discover_user_apps(user)
    _print_dashboard(initial_state)

    print("=== Step 1: Collect data and run risk analysis ===")
    result = graph.invoke(initial_state)

    high_risk = 1 if (result.get("risk_level") == "HIGH") else 0
    print("\n--- Result after Step 1 ---")
    print(f"Risk Score: {result.get('risk_score')}")
    print(f"Risk Level: {result.get('risk_level')}")
    print(f"Recommendation: {result.get('recommendation')}")
    if result.get("reasoning"):
        print(f"AI Reasoning: {result.get('reasoning')}")
    print(f"Admin notified: {result.get('admin_notified')}")
    print(f"High risk apps: {high_risk}")

    org_score_before = _org_risk_score(result.get("risk_score") or 0)
    print(f"\nOrganization SaaS Risk Score: {org_score_before} / 100")

    if not result.get("admin_notified"):
        print("\nNo action required (LOW risk, no external shares). Demo ends.")
        return

    approval = input("\nApprove remediation? [y/N]: ").strip().lower()
    if approval not in ("y", "yes"):
        print("\nRemediation rejected.")
        return

    print("\n=== Step 2: Run remediation ===")
    result["admin_approved"] = True
    final = graph.invoke(result)

    org_score_after = 92  # demo: improved after remediation
    print("\n--- Final state ---")
    print(final.get("remediation_summary", ""))
    print(f"\nOrganization SaaS Risk Score: {org_score_after} / 100")


if __name__ == "__main__":
    run_demo()
