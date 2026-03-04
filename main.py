"""
Shadow IT Agent — AI-driven SaaS governance.
Tool selection: list_shadow_apps, risk_analysis, revoke_access, remediation_summary.
Data and revoke go through CloudFuze Manage (Java) APIs only; no direct MongoDB.
"""
from dotenv import load_dotenv

load_dotenv()

from agent.command_router import route


def run_agent():
    print(
        "Shadow IT Agent ready. Commands: 'show shadow apps' | 'show risky shadow apps' | "
        "'remove all' | 'remove high risk apps' | 'execute plan' | 'how long'. Type 'exit' to quit.\n",
        flush=True,
    )
    while True:
        try:
            prompt = input("Admin > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break
        if not prompt:
            continue
        message, should_exit = route(prompt)
        print(f"\n{message}\n", flush=True)
        if should_exit:
            break


if __name__ == "__main__":
    run_agent()
