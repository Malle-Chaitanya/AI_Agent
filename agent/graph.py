"""
LangGraph graph: collect -> risk_analysis -> risk_reasoning -> decision -> notify_admin -> END
On second run (admin_approved set): remove_apps -> remove_shares -> remediation_summary -> END.
"""
from langgraph.constants import END, START
from langgraph.graph import StateGraph

from agent.state import GovernanceState
from tools.notify_admin import notify_admin
from tools.remove_apps import remove_unapproved_apps
from tools.remove_shares import remove_external_public_shares
from tools.remediation_summary import remediation_summary
from tools.risk_analysis import risk_analysis
from tools.risk_reasoning import risk_reasoning


def start_router(state: dict) -> str:
    """
    Two-step demo: if we already have admin approval decision, run remediation.
    Otherwise run analysis flow.
    """
    if state.get("admin_notified") and state.get("admin_approved") is True:
        return "remove_apps"
    if state.get("admin_notified") and state.get("admin_approved") is False:
        return END
    return "risk_analysis"


def decision_node(state: dict) -> str:
    """Exact logic from plan: HIGH or external_shares > 0 -> notify_admin else END."""
    if state.get("risk_level") == "HIGH":
        return "notify_admin"
    if (state.get("external_shares") or 0) > 0:
        return "notify_admin"
    return END


builder = StateGraph(GovernanceState)

builder.add_node("risk_analysis", risk_analysis)
builder.add_node("risk_reasoning", risk_reasoning)
builder.add_node("notify_admin", notify_admin)
builder.add_node("remove_apps", remove_unapproved_apps)
builder.add_node("remove_shares", remove_external_public_shares)
builder.add_node("remediation_summary", remediation_summary)

builder.set_conditional_entry_point(start_router)

builder.add_edge("risk_analysis", "risk_reasoning")
builder.add_conditional_edges("risk_reasoning", decision_node)
builder.add_edge("notify_admin", END)

builder.add_edge("remove_apps", "remove_shares")
builder.add_edge("remove_shares", "remediation_summary")
builder.add_edge("remediation_summary", END)

graph = builder.compile()
