from __future__ import annotations

from collections import Counter, defaultdict

from app.schemas import CategoryMetric, FinanceMetrics, MerchantMetric, Transaction


def compute_metrics(transactions: list[Transaction], ending_balance: float | None = None) -> FinanceMetrics:
    if not transactions:
        return FinanceMetrics(
            transaction_count=0,
            period_days=0,
            total_income=0.0,
            total_expense=0.0,
            net_cashflow=0.0,
            largest_expense=0.0,
            top_expense_categories=[],
            recurring_merchants=[],
            uncategorized_expense_share=0.0,
            estimated_runway_days=None,
        )

    total_income = 0.0
    total_expense = 0.0
    largest_expense = 0.0
    expense_by_category: dict[str, float] = defaultdict(float)
    merchant_counts: Counter[str] = Counter()
    merchant_totals: dict[str, float] = defaultdict(float)
    uncategorized_expense = 0.0

    min_date = min(item.date for item in transactions)
    max_date = max(item.date for item in transactions)
    period_days = max((max_date - min_date).days + 1, 1)

    for item in transactions:
        amount = float(item.amount)
        if item.direction in {"income", "refund"}:
            total_income += amount
        elif item.direction == "expense":
            total_expense += amount
            largest_expense = max(largest_expense, amount)
            category = (item.category or "uncategorized").strip().lower()
            expense_by_category[category] += amount
            if category == "uncategorized":
                uncategorized_expense += amount
            merchant = (item.merchant or "").strip()
            if merchant:
                merchant_counts[merchant] += 1
                merchant_totals[merchant] += amount

    top_categories = sorted(
        expense_by_category.items(),
        key=lambda pair: pair[1],
        reverse=True,
    )[:5]
    top_expense_categories = [
        CategoryMetric(
            category=category,
            amount=round(amount, 2),
            share=round(amount / total_expense, 4) if total_expense > 0 else 0.0,
        )
        for category, amount in top_categories
    ]

    recurring_merchants = [
        MerchantMetric(merchant=merchant, count=count, total_amount=round(merchant_totals[merchant], 2))
        for merchant, count in merchant_counts.most_common()
        if count >= 2
    ][:5]

    avg_daily_expense = total_expense / period_days if total_expense > 0 else 0.0
    estimated_runway_days = None
    if ending_balance is not None and avg_daily_expense > 0:
        estimated_runway_days = round(ending_balance / avg_daily_expense, 1)

    return FinanceMetrics(
        transaction_count=len(transactions),
        period_days=period_days,
        total_income=round(total_income, 2),
        total_expense=round(total_expense, 2),
        net_cashflow=round(total_income - total_expense, 2),
        largest_expense=round(largest_expense, 2),
        top_expense_categories=top_expense_categories,
        recurring_merchants=recurring_merchants,
        uncategorized_expense_share=round(uncategorized_expense / total_expense, 4) if total_expense > 0 else 0.0,
        estimated_runway_days=estimated_runway_days,
    )

