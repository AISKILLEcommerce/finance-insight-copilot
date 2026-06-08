from __future__ import annotations

from app.schemas import FinanceMetrics, RiskFlag


def evaluate_risk_flags(metrics: FinanceMetrics, ending_balance: float | None = None) -> list[RiskFlag]:
    flags: list[RiskFlag] = []

    if metrics.net_cashflow < 0:
        flags.append(
            RiskFlag(
                code="negative_cashflow",
                severity="high",
                message="Expenses exceeded income during the selected period.",
            )
        )

    if metrics.total_expense > 0 and metrics.largest_expense / metrics.total_expense >= 0.35:
        flags.append(
            RiskFlag(
                code="oversized_single_expense",
                severity="warning",
                message="A single expense makes up an unusually large share of total spend.",
            )
        )

    if metrics.top_expense_categories and metrics.top_expense_categories[0].share >= 0.45:
        flags.append(
            RiskFlag(
                code="category_concentration",
                severity="warning",
                message=f"Expense concentration is high in category '{metrics.top_expense_categories[0].category}'.",
            )
        )

    if metrics.uncategorized_expense_share >= 0.2:
        flags.append(
            RiskFlag(
                code="uncategorized_spend",
                severity="info",
                message="A meaningful portion of expense is uncategorized, which weakens reporting quality.",
            )
        )

    if ending_balance is not None and metrics.estimated_runway_days is not None:
        if metrics.estimated_runway_days < 30:
            flags.append(
                RiskFlag(
                    code="low_cash_buffer",
                    severity="high",
                    message="Estimated cash runway is below 30 days.",
                )
            )
        elif metrics.estimated_runway_days < 60:
            flags.append(
                RiskFlag(
                    code="cash_buffer_watch",
                    severity="warning",
                    message="Estimated cash runway is below 60 days.",
                )
            )

    return flags

