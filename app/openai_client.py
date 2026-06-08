from __future__ import annotations

import json
from typing import Any

import httpx

from app.config import Settings
from app.prompts import build_instructions, build_user_prompt
from app.schemas import FinanceMetrics, Narrative, RiskFlag


class OpenAIResponseError(RuntimeError):
    """Raised when the OpenAI response cannot be parsed into a narrative payload."""


class OpenAIResponsesClient:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._http = httpx.AsyncClient(
            base_url=settings.openai_base_url.rstrip("/"),
            timeout=settings.openai_timeout_seconds,
            headers={
                "Authorization": f"Bearer {settings.openai_api_key.get_secret_value()}",
                "Content-Type": "application/json",
            },
        )

    async def close(self) -> None:
        await self._http.aclose()

    async def summarize(
        self,
        *,
        metrics: FinanceMetrics,
        flags: list[RiskFlag],
        request_context: dict[str, Any],
    ) -> Narrative:
        payload = {
            "model": self._settings.openai_model,
            "instructions": build_instructions(),
            "input": build_user_prompt(metrics, flags, request_context),
            "max_output_tokens": 900,
        }
        response = await self._http.post("/responses", json=payload)
        response.raise_for_status()
        data = response.json()
        text = _extract_output_text(data)
        parsed = _parse_json_object(text)
        return Narrative.model_validate(parsed)


def _extract_output_text(data: dict[str, Any]) -> str:
    output_text = data.get("output_text")
    if output_text:
        return str(output_text).strip()

    chunks: list[str] = []
    for item in data.get("output", []):
        if item.get("type") != "message":
            continue
        for content_item in item.get("content", []):
            if content_item.get("type") in {"output_text", "text"}:
                text = content_item.get("text", "")
                if text:
                    chunks.append(str(text))
    if not chunks:
        raise OpenAIResponseError("OpenAI response did not contain output text.")
    return "\n".join(chunks).strip()


def _parse_json_object(text: str) -> dict[str, Any]:
    stripped = text.strip()
    if stripped.startswith("{") and stripped.endswith("}"):
        return json.loads(stripped)

    start = stripped.find("{")
    end = stripped.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise OpenAIResponseError("OpenAI output did not contain a JSON object.")
    return json.loads(stripped[start : end + 1])

