"""
AI SaaS Governance Agent — conversational shadow IT flow.

Admin can say:
  "Hey buddy, get me the shadowIT apps detected"  → lists shadow apps with risk score/label
  "remove access to all those applications"       → bulk revoke + execution time

Original two-step graph demo is still available via run_demo().
"""
from typing import Optional

from dotenv import load_dotenv

load_dotenv()

from agent.graph import graph
from services.app_discovery import discover_user_apps
from tools.list_shadow_apps import list_shadow_apps
from tools.remove_apps import remove_shadow_apps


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


# Estimated seconds per app when calling revoke (for pre-execution message)
SECONDS_PER_APP_ESTIMATE = 2


def run_agent():
    """
    Conversational agent: admin prompts to list shadow IT apps or to revoke access for all.
    Uses simple keyword matching; replace with LLM tool selection for production.
    """
    detected_apps: list = []

    print("Shadow IT Agent ready. Commands: ask for shadow apps, then 'remove all' or 'remove access to all'. Ask 'how long' for time estimate. Type 'exit' to quit.\n", flush=True)

    while True:
        try:
            prompt = input("Admin > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break

        if not prompt:
            continue

        pl = prompt.lower()

        # "get me shadowIT apps" / "shadow apps" / "list shadow it" etc.
        if "shadow" in pl and "app" in pl:
            detected_apps = list_shadow_apps()
            print("\nShadow IT Apps Detected:\n", flush=True)
            if not detected_apps:
                print("  (none)\n", flush=True)
            else:
                for app in detected_apps:
                    name = app.get("name", app.get("appId", "?"))
                    score = app.get("riskScore") if app.get("riskScore") is not None else "—"
                    label = app.get("riskLabel") or "—"
                    print(f"  • {name}  |  RiskScore: {score}  |  Risk: {label}", flush=True)
                print(flush=True)

        # "how long" / "how much time" / "time it takes" — show estimate if we have apps
        elif any(x in pl for x in ("how much time", "how long", "time it take", "how long will it take")):
            if not detected_apps:
                print("List shadow IT apps first (e.g. 'show me the shadow apps'), then ask to remove access. I'll show estimated and actual time when revoking.\n", flush=True)
            else:
                est = len(detected_apps) * SECONDS_PER_APP_ESTIMATE
                print(f"Revoking access for the {len(detected_apps)} app(s) currently in memory would take approximately {est} seconds (~{SECONDS_PER_APP_ESTIMATE} sec per app). Say 'remove access to all' or 'remove all' to run it.\n", flush=True)

        # "remove access to all" / "remove all" / "revoke all" etc.
        elif "remove access" in pl or ("remove" in pl and "all" in pl) or ("revoke" in pl and "all" in pl):
            if not detected_apps:
                print("No apps in memory. Ask for shadow IT apps first (e.g. 'show me the shadow apps').\n", flush=True)
                continue
            estimated_sec = len(detected_apps) * SECONDS_PER_APP_ESTIMATE
            print(f"\nRevoking access for {len(detected_apps)} app(s). Estimated time: ~{estimated_sec} seconds.\n", flush=True)
            result = remove_shadow_apps(detected_apps)
            print("\nRemoved apps:", flush=True)
            for name in result["removed_apps"]:
                print(f"  - {name}", flush=True)
            print(f"\nExecution time: {result['execution_time_seconds']} seconds\n", flush=True)
            detected_apps = []  # clear so next "remove" doesn't repeat without a fresh list

        elif pl in ("exit", "quit", "bye"):
            print("Bye.", flush=True)
            break

        else:
            print("I can list shadow IT apps (e.g. 'show me the shadow apps'), remove all ('remove all'), or tell you how long revoke takes ('how long'). Type 'exit' to quit.\n", flush=True)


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
    run_agent()
