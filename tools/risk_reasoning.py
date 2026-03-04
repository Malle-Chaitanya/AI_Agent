"""LLM node: explain risk in natural language (AI reasoning)."""
from typing import Any, Dict

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()


def risk_reasoning(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Use LLM to produce a short reasoning paragraph for the risk result.
    Does not change score; policy-driven scoring stays in risk_analysis.
    """
    user = state.get("user", "")
    application = state.get("application", "")
    publisher = state.get("publisher", "")
    scopes = state.get("scopes") or []
    risk_score = state.get("risk_score", 0)
    risk_level = state.get("risk_level", "")
    recommendation = state.get("recommendation", "")
    external_shares = state.get("external_shares") or 0
    public_links = state.get("public_links") or 0

    prompt = f"""You are a SaaS governance analyst. In 2-3 sentences, explain why this SaaS usage is risky and what should be done.

User: {user}
Application: {application}
Publisher: {publisher}
OAuth scopes: {', '.join(scopes)}
External shares: {external_shares}, Public links: {public_links}
Risk score: {risk_score}
Risk level: {risk_level}
Recommendation: {recommendation}

Write a brief reasoning and recommended action (e.g. revoke app, remove external shares). No bullet points, plain paragraph."""

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    response = llm.invoke(prompt)
    reasoning = response.content.strip() if hasattr(response, "content") else str(response)

    return {"reasoning": reasoning}
