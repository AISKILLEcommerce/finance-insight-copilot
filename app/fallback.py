from __future__ import annotations

from app.schemas import FinanceMetrics, Narrative, RiskFlag


def build_rule_narrative(metrics: FinanceMetrics, flags: list[RiskFlag]) -> Narrative:
    observations: list[str] = []
    recommendations: list[str] = []

    if metrics.net_cashflow >= 0:
        observations.append("Cashflow was non-negative in the selected period.")
    else:
        observations.append("Cashflow was negative in the selected period, which means outflow exceeded inflow.")

    if metrics.top_expense_categories:
        top = metrics.top_expense_categories[0]
        observations.append(
            f"Top expense category was '{top.category}' at {top.amount:.2f}, representing {top.share:.0%} of total expense."
        )

    if metrics.recurring_merchants:
        merchant = metrics.recurring_merchants[0]
        observations.append(
            f"Recurring spend is visible with merchant '{merchant.merchant}' appearing {merchant.count} times."
        )

    if any(flag.code == "negative_cashflow" for flag in flags):
        recommendations.append("Reduce variable spend or improve near-term collections before scaling discretionary expense.")
    if any(flag.code == "category_concentration" for flag in flags):
        recommendations.append("Review whether the largest cost bucket is still producing efficient returns.")
    if any(flag.code in {"low_cash_buffer", "cash_buffer_watch"} for flag in flags):
        recommendations.append("Tighten cash planning and review payment timing, inventory, or ad commitments.")
    if metrics.uncategorized_expense_share >= 0.2:
        recommendations.append("Improve transaction categorization before using this report for major decisions.")

    if not recommendations:
        recommendations.append("Maintain the current reporting discipline and watch trend changes over the next period.")

    risk_level = "low"
    if any(flag.severity == "high" for flag in flags):
        risk_level = "high"
    elif any(flag.severity == "warning" for flag in flags):
        risk_level = "medium"

    summary = (
        f"Income was {metrics.total_income:.2f}, expense was {metrics.total_expense:.2f}, "
        f"and net cashflow was {metrics.net_cashflow:.2f}."
    )
    if metrics.estimated_runway_days is not None:
        summary += f" Estimated runway is {metrics.estimated_runway_days:.1f} days."

    return Narrative(
        executive_summary=summary,
        risk_level=risk_level,
        key_observations=observations[:5] or ["No notable observations were generated."],
        recommendations=recommendations[:5],
    )

