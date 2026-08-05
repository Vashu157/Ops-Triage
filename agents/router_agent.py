"""
router_agent.py — Router Agent for Ops Triage Copilot.

Classifies incoming requests into one of four categories:
  - billing     (invoices, charges, refunds, subscriptions, pricing, upgrades)
  - technical   (API, errors, bugs, outages, webhooks, SSO, integrations)
  - ops         (access requests, vendor onboarding, PTO, offboarding, data migration)
  - unknown     (ambiguous, low signal, gibberish, or insufficient detail)

Outputs:
  - category: str
  - confidence: float (0.0 to 1.0)
  - router_reasoning: str
"""

import json
import os
import re
from typing import Any

from groq import Groq

# Read lazily at call time so dotenv values are picked up regardless of import order
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

ROUTER_SYSTEM_PROMPT = """You are a request classification agent for an automated Ops Triage system.

Analyze the user's input request and classify it into EXACTLY ONE category:
  - "billing": questions about charges, invoices, payment failures, refunds, subscription plans, pricing, or billing disputes.
  - "technical": questions about API errors, bugs, webhooks, system outages, SSO setup, CORS, rate limits, SDKs, or code integrations.
  - "ops": questions about internal system access, vendor onboarding, PTO/leave policy, offboarding, data migration, or change requests.
  - "unknown": input is gibberish, vague, unclassifiable, or lacks enough information to route to a team.

Respond with ONLY a JSON object in this exact format (no markdown code blocks, no trailing text):
{
  "category": "billing" | "technical" | "ops" | "unknown",
  "confidence": 0.0 to 1.0,
  "reasoning": "Short 1-sentence explanation"
}
"""


def _rule_based_classify(text: str) -> dict[str, Any]:
    """Fallback rule-based classifier when LLM is unavailable or for deterministic testing."""
    t = text.lower()

    billing_kw = ["charge", "charged", "invoice", "refund", "subscription", "price", "pricing", "plan", "upgrade", "billing", "payment", "card", "stripe", "po number", "tax"]
    tech_kw = ["api", "error", "503", "429", "500", "401", "webhook", "sso", "okta", "cors", "rate limit", "bug", "crash", "outage", "status page", "integration", "sdk", "token"]
    ops_kw = ["access", "pto", "onboarding", "offboarding", "vendor", "nda", "migration", "change request", "cab", "leave", "holiday", "provisioning", "db access", "soc 2"]

    score_b = sum(1 for kw in billing_kw if kw in t)
    score_t = sum(1 for kw in tech_kw if kw in t)
    score_o = sum(1 for kw in ops_kw if kw in t)

    scores = [("billing", score_b), ("technical", score_t), ("ops", score_o)]
    scores.sort(key=lambda x: x[1], reverse=True)
    top_cat, top_score = scores[0]

    # Gibberish check or low match
    has_gibberish = any(len(w) > 8 and not re.search(r"[aeiouy]", w) for w in t.split()) or "asdkjh" in t or "qwerty" in t or "xyzzy" in t
    if top_score == 0 or has_gibberish or len(text.strip()) < 10:
        return {
            "category": "unknown",
            "confidence": 0.30,
            "reasoning": "Input text contains insufficient signal or gibberish to classify with high confidence.",
        }

    confidence = min(0.95, 0.65 + top_score * 0.10)
    return {
        "category": top_cat,
        "confidence": confidence,
        "reasoning": f"Matched {top_score} category keyword(s) for '{top_cat}'.",
    }


def classify_request(raw_input: str) -> dict[str, Any]:
    """Classify input request using Groq/Llama with rule-based fallback."""
    # Read lazily so dotenv is always loaded before we check the key
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    if not api_key:
        return _rule_based_classify(raw_input)

    try:
        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": ROUTER_SYSTEM_PROMPT},
                {"role": "user", "content": f"Request to classify:\n{raw_input}"},
            ],
            temperature=0.0,
            max_tokens=150,
        )
        content = response.choices[0].message.content.strip()
        # Parse JSON
        content_clean = re.sub(r"^```json\s*|\s*```$", "", content, flags=re.MULTILINE).strip()
        data = json.loads(content_clean)
        return {
            "category": data.get("category", "unknown").lower(),
            "confidence": float(data.get("confidence", 0.5)),
            "reasoning": data.get("reasoning", "LLM classification"),
        }
    except Exception as e:
        # Fallback to rule-based on any API / parse error
        res = _rule_based_classify(raw_input)
        res["reasoning"] += f" (LLM fallback: {e})"
        return res


def router_node(state: dict) -> dict:
    """LangGraph router node function."""
    raw_input = state.get("raw_input", "")
    result = classify_request(raw_input)

    audit = state.get("audit_trail", [])
    audit.append({
        "agent": "router",
        "category": result["category"],
        "confidence": result["confidence"],
        "reasoning": result["reasoning"],
    })

    return {
        **state,
        "category": result["category"],
        "confidence": result["confidence"],
        "router_reasoning": result["reasoning"],
        "audit_trail": audit,
    }
