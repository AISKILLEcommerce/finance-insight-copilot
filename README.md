# finance-insight-copilot

`finance-insight-copilot` is a standalone FastAPI service for analyzing transaction data, flagging cashflow risk, and producing finance summaries that are easier to act on.

This project is meant to be a practical portfolio artifact, not a generic chatbot wrapper.

## What It Does

- Ingests transaction lists from exports, internal tools, or lightweight ledgers
- Calculates core metrics:
  - total income
  - total expense
  - net cashflow
  - top expense categories
  - recurring merchants
  - estimated runway
- Flags risk patterns such as:
  - negative cashflow
  - category concentration
  - oversized single expenses
  - weak cash buffer
  - uncategorized spend
- Uses OpenAI Responses API when available
- Falls back to deterministic rule-based summaries when no API key is configured

## Good Use Cases

- small business monthly finance reviews
- founder cashflow dashboards
- ecommerce operator margin and spend review
- internal finance copilot prototypes

## Quick Start

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .[dev]
copy .env.example .env
uvicorn app.main:app --reload
```

## Endpoints

- `GET /healthz`
- `POST /api/v1/finance/analyze`
- `POST /api/v1/finance/preview-markdown`

## Example Request

```json
{
  "currency": "USD",
  "business_type": "ecommerce",
  "period_label": "2026-05",
  "starting_balance": 12000,
  "ending_balance": 9100,
  "transactions": [
    {
      "date": "2026-05-01",
      "description": "Shopify payout",
      "amount": 4200,
      "direction": "income",
      "category": "sales",
      "merchant": "Shopify"
    },
    {
      "date": "2026-05-03",
      "description": "Meta ads",
      "amount": 1400,
      "direction": "expense",
      "category": "ads",
      "merchant": "Meta"
    }
  ]
}
```

## Why This Is Useful As Public Proof

- It shows finance-oriented product thinking instead of generic prompt demos
- It includes deterministic metrics, not just AI text generation
- It can be extended into dashboards, CSV importers, or accounting integrations
- It is small enough to explain clearly on GitHub

## Notes

- This is an analysis tool, not accounting, tax, or legal advice
- Review outputs before using them for real operational decisions

## References

- OpenAI Responses API: https://platform.openai.com/docs/api-reference/responses

