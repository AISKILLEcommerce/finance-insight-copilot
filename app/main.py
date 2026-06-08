from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import Settings, get_settings
from app.openai_client import OpenAIResponsesClient
from app.schemas import FinanceRequest, FinanceResponse, MarkdownPreview
from app.service import FinanceInsightService


def configure_logging(settings: Settings) -> None:
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    configure_logging(settings)
    openai_client = None
    if settings.openai_api_key is not None:
        openai_client = OpenAIResponsesClient(settings)
    app.state.service = FinanceInsightService(openai_client)
    try:
        yield
    finally:
        if openai_client is not None:
            await openai_client.close()


app = FastAPI(title="Finance Insight Copilot", version="0.1.0", lifespan=lifespan)


@app.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/v1/finance/analyze", response_model=FinanceResponse)
async def analyze(request: FinanceRequest) -> FinanceResponse:
    service: FinanceInsightService = app.state.service
    return await service.analyze(request)


@app.post("/api/v1/finance/preview-markdown", response_model=MarkdownPreview)
async def preview_markdown(request: FinanceRequest) -> MarkdownPreview:
    service: FinanceInsightService = app.state.service
    return await service.preview_markdown(request)

