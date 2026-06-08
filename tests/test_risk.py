from __future__ import annotations

from app.risk import evaluate_risk_flags
from app.schemas import CategoryMetric, FinanceMetrics


def test_risk_flags_negative_cashflow_and_concentration() -> None:
    metrics = FinanceMetrics(
        transaction_count=6,
        period_days=30,
        total_income=2000,
        total_expense=3200,
        net_cashflow=-1200,
        largest_expense=1600,
        top_expense_categories=[CategoryMetric(category="ads", amount=1600, share=0.5)],
        recurring_merchants=[],
        uncategorized_expense_share=0.25,
        estimated_runway_days=25,
    )
    flags = evaluate_risk_flags(metrics, ending_balance=2600)
    codes = {flag.code for flag in flags}
    assert "negative_cashflow" in codes
    assert "category_concentration" in codes
    assert "low_cash_buffer" in codes


def test_risk_flags_can_be_empty() -> None:
    metrics = FinanceMetrics(
        transaction_count=4,
        period_days=30,
        total_income=7000,
        total_expense=2500,
        net_cashflow=4500,
        largest_expense=500,
        top_expense_categories=[CategoryMetric(category="ops", amount=500, share=0.2)],
        recurring_merchants=[],
        uncategorized_expense_share=0.05,
        estimated_runway_days=120,
    )
    flags = evaluate_risk_flags(metrics, ending_balance=10000)
    assert flags == []
