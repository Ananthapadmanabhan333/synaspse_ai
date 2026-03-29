"""
DecisionAgent — Synapse AI
--------------------------
Two-tier decision engine:
  1. Fast Rule Engine  (always runs, < 1ms, no network)
  2. AI Enhancement   (optional, only when OPENAI_API_KEY is real & SYNAPSE_USE_AI=true)

This prevents the orchestration cycle from blocking on external API calls.
"""

import os
import re
from typing import List
from pydantic import BaseModel, Field


# ──────────────────────────────────────────────
# Pydantic models (shared with rest of codebase)
# ──────────────────────────────────────────────

class CorrectiveAction(BaseModel):
    action_type: str = Field(description="Category of action")
    target: str = Field(description="Entity being acted upon")
    description: str = Field(description="Short description of the action")
    financial_impact: float = Field(description="Estimated numeric impact in ₹")
    reasoning: str = Field(description="Explanation of why this decision was made")


class DecisionResponse(BaseModel):
    decisions: List[CorrectiveAction] = Field(description="List of decisions made by the agent")


# ──────────────────────────────────────────────
# Helper: extract numeric values from anomaly text
# ──────────────────────────────────────────────

def _extract_first_number(text: str) -> float:
    """Pull the first numeric value (possibly with commas) out of a string."""
    matches = re.findall(r"[\d,]+(?:\.\d+)?", text.replace(",", ""))
    for m in matches:
        try:
            v = float(m)
            if v > 0:
                return v
        except ValueError:
            pass
    return 0.0


# ──────────────────────────────────────────────
# Fast Rule-Based Decision Engine
# ──────────────────────────────────────────────

def _rule_based_decisions(anomalies: list) -> List[dict]:
    """
    Deterministic, zero-latency decision engine.
    Produces contextually accurate corrective actions based on anomaly type.
    """
    decisions: List[dict] = []

    for anomaly in anomalies:
        atype = anomaly.get("type", "")
        desc = anomaly.get("description", "")
        severity = anomaly.get("severity", "Medium")

        # ── Cost Leakage ──────────────────────────────────────────────────────
        if "Cost Leakage" in atype:
            # Extract spike amount from description (second number is usually the higher value)
            nums = re.findall(r"[\d]+(?:\.\d+)?", desc.replace(",", ""))
            nums_f = [float(n) for n in nums if float(n) > 100]
            spike = max(nums_f) if nums_f else 85000.0
            baseline = min(nums_f) if len(nums_f) >= 2 else 20000.0
            savings = spike - baseline
            decisions.append(CorrectiveAction(
                action_type="Reallocate Budget",
                target="Logistics",
                description=(
                    f"Detected abnormal logistics spend spike of ₹{spike:,.0f}. "
                    f"Auto-initiating budget cap and renegotiating freight contracts "
                    f"to restore baseline spend of ₹{baseline:,.0f}."
                ),
                financial_impact=round(savings, 2),
                reasoning=(
                    f"Logistics costs jumped {((spike/baseline - 1)*100):.0f}% above the prior-month baseline. "
                    f"Synapse AI is enforcing a ₹{savings:,.0f} budget correction by capping discretionary "
                    f"freight and flagging the variance for CFO review. This prevents runaway opex."
                ),
            ).model_dump())

        # ── Vendor Inefficiency ───────────────────────────────────────────────
        elif "Vendor Inefficiency" in atype:
            # Try to extract the alternative vendor name from the description
            alt_match = re.search(r"Alternative vendor '([^']+)'", desc)
            alt_vendor = alt_match.group(1) if alt_match else "OptiSupply"

            # Extract loss amount
            loss_match = re.search(r"Potential loss:\s*₹([\d,]+)", desc)
            loss = float(loss_match.group(1).replace(",", "")) if loss_match else 20000.0

            decisions.append(CorrectiveAction(
                action_type="Switch Vendor",
                target=alt_vendor,
                description=(
                    f"Switch active procurement to '{alt_vendor}' — better price/reliability ratio. "
                    f"Estimated annual saving: ₹{loss:,.0f}."
                ),
                financial_impact=round(loss, 2),
                reasoning=(
                    f"The current vendor costs ₹{loss:,.0f} more per cycle than '{alt_vendor}' "
                    f"while offering equivalent or worse reliability and delivery SLAs. "
                    f"Synapse AI is autonomously switching procurement to maximise margin."
                ),
            ).model_dump())

        # ── Revenue / Conversion Drop ─────────────────────────────────────────
        elif "Revenue" in atype or "Conversion" in atype or "Drop" in atype:
            stage_match = re.search(r"stage '([^']+)'", desc)
            stage = stage_match.group(1) if stage_match else "Lead Generation"

            rate_match = re.search(r"([\d.]+)%", desc)
            rate = float(rate_match.group(1)) if rate_match else 3.0

            rev_match = re.search(r"expected_revenue.*?([\d,]+)", desc)
            potential = _extract_first_number(desc) or 150000.0
            recovery = round(potential * 0.25, 2)  # conservative 25% recovery estimate

            decisions.append(CorrectiveAction(
                action_type="Sales Recovery",
                target=stage,
                description=(
                    f"Pipeline stage '{stage}' has a critically low conversion rate of {rate}%. "
                    f"Activating automated nurture sequences and SDR reassignment to recover ₹{recovery:,.0f}."
                ),
                financial_impact=recovery,
                reasoning=(
                    f"A {rate}% conversion rate at '{stage}' signals severe pipeline drag. "
                    f"Industry benchmark is 8–15%. Synapse AI is deploying targeted re-engagement "
                    f"cadences and reallocating SDR capacity to this stage to unlock latent revenue."
                ),
            ).model_dump())

        # ── Generic fallback for unknown anomaly types ────────────────────────
        else:
            impact = _extract_first_number(desc) or 10000.0
            decisions.append(CorrectiveAction(
                action_type="Operational Review",
                target="General",
                description=f"Anomaly flagged: {desc[:120]}. Initiating operational review.",
                financial_impact=round(impact * 0.1, 2),
                reasoning=(
                    f"An unclassified anomaly ({atype or 'unknown'}) was detected. "
                    f"Synapse AI has escalated it for manual review while applying a conservative "
                    f"10% cost-containment measure on the impacted cost centre."
                ),
            ).model_dump())

    return decisions


# ──────────────────────────────────────────────
# Optional AI Enhancement (non-blocking)
# ──────────────────────────────────────────────

def _is_real_api_key(key: str) -> bool:
    """Rough check: OpenAI keys start with 'sk-' and are > 20 chars."""
    return bool(key and key.startswith("sk-") and len(key) > 20)


def _ai_enhanced_decisions(anomalies: list, api_key: str) -> List[dict] | None:
    """
    Attempt GPT-4o with a hard 15-second timeout.
    Returns None on any failure so caller can fall back gracefully.
    """
    try:
        import concurrent.futures
        from langchain_core.prompts import PromptTemplate
        from langchain_openai import ChatOpenAI

        llm = ChatOpenAI(model="gpt-4o", temperature=0.1, api_key=api_key,
                         request_timeout=12)
        prompt = PromptTemplate(
            template=(
                "You are the AI Decision Engine for Synapse AI.\n"
                "Autonomously read the enterprise anomalies below and propose corrective actions.\n\n"
                "Anomalies:\n{anomalies}\n\n"
                "Calculate financial_impact carefully. For vendor inefficiency use the cost delta. "
                "For revenue drops suggest a realistic recovery amount."
            ),
            input_variables=["anomalies"],
        )
        structured_llm = llm.with_structured_output(DecisionResponse)
        chain = prompt | structured_llm

        def _call():
            return chain.invoke({"anomalies": str(anomalies)})

        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(_call)
            response = future.result(timeout=15)

        return [a.model_dump() for a in response.decisions]

    except Exception as e:
        print(f"[DecisionAgent] AI enhancement skipped ({type(e).__name__}: {e}). Using rule engine.")
        return None


# ──────────────────────────────────────────────
# Public Agent Class
# ──────────────────────────────────────────────

class DecisionAgent:
    """
    Fast-first decision agent.
    • Rule engine: always instant (< 1 ms).
    • AI enhancement: only if OPENAI_API_KEY is real AND SYNAPSE_USE_AI=true.
    """

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.use_ai = (
            os.getenv("SYNAPSE_USE_AI", "false").lower() == "true"
            and _is_real_api_key(api_key)
        )
        mode = "AI-Enhanced" if self.use_ai else "Rule Engine (instant)"
        print(f"[DecisionAgent] Mode: {mode}")

    def decide_actions(self, anomalies: list) -> List[dict]:
        if not anomalies:
            return []

        # Always get instant rule-based decisions first
        rule_decisions = _rule_based_decisions(anomalies)

        # Optionally enrich with AI if configured
        if self.use_ai:
            ai_decisions = _ai_enhanced_decisions(anomalies, self.api_key)
            if ai_decisions:
                print(f"[DecisionAgent] AI returned {len(ai_decisions)} decisions.")
                return ai_decisions

        print(f"[DecisionAgent] Rule engine produced {len(rule_decisions)} decisions instantly.")
        return rule_decisions
