"""
Format remediation summary after revoke for the agent to display.
"""
from typing import List


def remediation_summary(
    removed_apps: List[str],
    execution_time_seconds: float,
    high_removed: int = None,
    medium_removed: int = None,
) -> str:
    """
    Build a short summary string for the admin.
    """
    n = len(removed_apps)
    lines = [
        f"{n} application(s) revoked.",
        f"Execution time: {execution_time_seconds} seconds.",
    ]
    if high_removed is not None and high_removed > 0:
        lines.append(f"High/critical risk exposure reduced ({high_removed} app(s)).")
    if medium_removed is not None and medium_removed > 0:
        lines.append(f"Medium risk: {medium_removed} app(s) revoked.")
    return "\n".join(lines)
