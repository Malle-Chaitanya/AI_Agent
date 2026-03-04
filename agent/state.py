"""Governance agent state. All nodes read/update this state."""
from typing import List, Optional

from typing_extensions import TypedDict


class GovernanceState(TypedDict, total=False):
    """State for the SaaS Governance Agent. total=False so fields can be omitted on input."""

    # Input / context
    user: str
    application: str
    publisher: str
    scopes: List[str]

    # Sharing context
    external_shares: int
    public_links: int

    # From risk_analysis (policy-driven)
    risk_score: int
    risk_level: str
    recommendation: str

    # From risk_reasoning (LLM)
    reasoning: str

    # Admin approval flow
    admin_notified: bool
    admin_approved: Optional[bool]
    approval_context: str

    # Actions taken (from remove_apps / remove_shares)
    actions_taken: List[str]

    # Final report
    remediation_summary: str
