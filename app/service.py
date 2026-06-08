from __future__ import annotations

from app.fallback import build_rule_narrative
from app.metrics import compute_metrics
from app.openai_client import OpenAIResponseError, OpenAIResponsesClient
from app.risk import evaluate_risk_flags
from app.schemas import FinanceRequest, FinanceResponse, MarkdownPreview


class FinanceInsightService:
    def __init__(self, openai_client: OpenAIResponsesClient | None) -> None:
        self._openai = openai_client

    async def analyze(self, request: FinanceRequest) -> FinanceResponse:
        metrics = compute_metrics(request.transactions, request.ending_balance)
        flags = evaluate_risk_flags(metrics, request.ending_balance)
        mode = "rules"

        if self._openai is None:
            narrative = build_rule_narrative(metrics, flags)
        else:
            try:
                narrative = await self._openai.summarize(
                    metrics=metrics,
                    flags=flags,
                    request_context={
                        "currency": request.currency,
                        "business_type": request.business_type,
                        "period_label": request.period_label,
                        "market": request.market,
                        "starting_balance": request.starting_balance,
                        "ending_balance": request.ending_balance,
                    },
                )
                mode = "openai"
            except (OpenAIResponseError, ValueError):
                narrative = build_rule_narrative(metrics, flags)

        return FinanceResponse(
            mode=mode,
            metrics=metrics,
            risk_flags=flags,
            narrative=narrative,
        )

    async def preview_markdown(self, request: FinanceRequest) -> MarkdownPreview:
        response = await self.analyze(request)
        metrics = response.metrics
        top_categories = "\n".join(
            f"- {item.category}: {item.amount:.2f} ({item.share:.0%})"
            for item in metrics.top_expense_categories
        ) or "- none"
        recurring_merchants = "\n".join(
            f"- {item.merchant}: {item.count} tx / {item.total_amount:.2f}"
            for item in metrics.recurring_merchants
        ) or "- none"
        flags = "\n".join(
            f"- [{flag.severity}] {flag.code}: {flag.message}"
            for flag in response.risk_flags
        ) or "- none"
        observations = "\n".join(f"- {item}" for item in response.narrative.key_observations)
        recommendations = "\n".join(f"- {item}" for item in response.narrative.recommendations)

        markdown = (
            f"# Finance Insight Preview\n\n"
            f"Mode: {response.mode}\n"
            f"Risk level: {response.narrative.risk_level}\n\n"
            f"## Executive Summary\n{response.narrative.executive_summary}\n\n"
            f"## Metrics\n"
            f"- Income: {metrics.total_income:.2f}\n"
            f"- Expense: {metrics.total_expense:.2f}\n"
            f"- Net cashflow: {metrics.net_cashflow:.2f}\n"
            f"- Largest expense: {metrics.largest_expense:.2f}\n"
            f"- Period days: {metrics.period_days}\n"
            f"- Estimated runway days: {metrics.estimated_runway_days}\n\n"
            f"## Top Expense Categories\n{top_categories}\n\n"
            f"## Recurring Merchants\n{recurring_merchants}\n\n"
            f"## Risk Flags\n{flags}\n\n"
            f"## Key Observations\n{observations}\n\n"
            f"## Recommendations\n{recommendations}\n"
        )
        return MarkdownPreview(markdown=markdown)

