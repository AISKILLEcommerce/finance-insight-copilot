from __future__ import annotations

import json

from app.schemas import FinanceMetrics, Narrative, RiskFlag


EXAMPLE_NARRATIVE = Narrative(
    executive_summary="Income exceeded expense, but ad spend concentration and low runway require closer monitoring.",
    risk_level="medium",
    key_observations=[
        "Cashflow stayed positive, but one cost bucket dominated spend.",
        "Recurring vendor spend suggests fixed commitments are building up.",
    ],
    recommendations=[
        "Review return on ad spend before expanding the same channel.",
        "Improve categorization and weekly cash tracking.",
    ],
)


def build_instructions() -> str:
    return (
        "You are a finance operations copilot. "
        "Return exactly one JSON object and no markdown. "
        "Use the provided metrics and risk flags to write a concise executive summary, assign a risk level, "
        "list key observations, and list practical recommendations. "
        "Do not invent accounting data or legal conclusions. "
        "JSON shape must match: "
        f"{json.dumps(EXAMPLE_NARRATIVE.model_dump(), ensure_ascii=False)}"
    )


def build_user_prompt(metrics: FinanceMetrics, flags: list[RiskFlag], request_context: dict) -> str:
    payload = {
        "request_context": request_context,
        "metrics": metrics.model_dump(),
        "risk_flags": [flag.model_dump() for flag in flags],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)

