from __future__ import annotations

from datetime import date

from app.metrics import compute_metrics
from app.schemas import Transaction


def test_compute_metrics_basic_cashflow() -> None:
    transactions = [
        Transaction(date=date(2026, 5, 1), description="Shopify payout", amount=5000, direction="income", category="sales", merchant="Shopify"),
        Transaction(date=date(2026, 5, 2), description="Meta ads", amount=1500, direction="expense", category="ads", merchant="Meta"),
        Transaction(date=date(2026, 5, 3), description="Packaging", amount=300, direction="expense", category="ops", merchant="PackCo"),
    ]
    metrics = compute_metrics(transactions, ending_balance=6200)
    assert metrics.total_income == 5000
    assert metrics.total_expense == 1800
    assert metrics.net_cashflow == 3200
    assert metrics.period_days == 3


def test_compute_metrics_detects_recurring_merchants() -> None:
    transactions = [
        Transaction(date=date(2026, 5, 1), description="Meta ads 1", amount=400, direction="expense", category="ads", merchant="Meta"),
        Transaction(date=date(2026, 5, 2), description="Meta ads 2", amount=450, direction="expense", category="ads", merchant="Meta"),
    ]
    metrics = compute_metrics(transactions)
    assert metrics.recurring_merchants[0].merchant == "Meta"
    assert metrics.recurring_merchants[0].count == 2

