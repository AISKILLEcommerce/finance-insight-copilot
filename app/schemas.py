from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


Direction = Literal["income", "expense", "transfer", "refund"]
Severity = Literal["info", "warning", "high"]
RiskLevel = Literal["low", "medium", "high"]


class Transaction(BaseModel):
    date: date
    description: str
    amount: float = Field(gt=0)
    direction: Direction
    category: str | None = None
    merchant: str | None = None
    account: str | None = None


class FinanceRequest(BaseModel):
    currency: str = "USD"
    business_type: str | None = None
    period_label: str | None = None
    market: str | None = None
    starting_balance: float | None = None
    ending_balance: float | None = None
    transactions: list[Transaction]


class CategoryMetric(BaseModel):
    category: str
    amount: float
    share: float


class MerchantMetric(BaseModel):
    merchant: str
    count: int
    total_amount: float


class FinanceMetrics(BaseModel):
    transaction_count: int
    period_days: int
    total_income: float
    total_expense: float
    net_cashflow: float
    largest_expense: float
    top_expense_categories: list[CategoryMetric]
    recurring_merchants: list[MerchantMetric]
    uncategorized_expense_share: float
    estimated_runway_days: float | None = None


class RiskFlag(BaseModel):
    code: str
    severity: Severity
    message: str


class Narrative(BaseModel):
    executive_summary: str
    risk_level: RiskLevel
    key_observations: list[str]
    recommendations: list[str]


class FinanceResponse(BaseModel):
    mode: Literal["openai", "rules"]
    metrics: FinanceMetrics
    risk_flags: list[RiskFlag]
    narrative: Narrative


class MarkdownPreview(BaseModel):
    markdown: str

