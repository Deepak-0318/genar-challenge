from __future__ import annotations

import json
import os
from typing import Any

from pydantic import ValidationError

from app.reasoning.models import ReasoningResult

try:
    from google import genai
    from google.genai import types as genai_types
except ImportError:  # pragma: no cover - exercised when SDK is absent
    genai = None
    genai_types = None


DEFAULT_REASONING_MODEL = "gemini-3.5-flash"


def _gemini_schema(schema: Any) -> Any:
    """Normalize a Pydantic JSON schema to the subset accepted by Gemini."""
    if isinstance(schema, dict):
        cleaned: dict[str, Any] = {}
        for key, value in schema.items():
            if key in {"additionalProperties", "additional_properties", "strict"}:
                continue
            if isinstance(value, (dict, list)):
                cleaned[key] = _gemini_schema(value)
            else:
                cleaned[key] = value
        return cleaned

    if isinstance(schema, list):
        return [_gemini_schema(item) for item in schema]

    return schema


def _extract_text(response: Any) -> str | None:
    if hasattr(response, "text") and response.text:
        return response.text

    if hasattr(response, "output_text") and response.output_text:
        return response.output_text

    candidates = getattr(response, "candidates", None)
    if candidates:
        candidate = candidates[0]
        content = getattr(candidate, "content", None)
        if content is not None:
            parts = getattr(content, "parts", None) or []
            if parts:
                text = getattr(parts[0], "text", None)
                if text:
                    return text

    return None


class GeminiReasoningProvider:
    """Gemini-backed provider for structured reasoning output."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        client: Any | None = None,
    ) -> None:
        resolved_api_key = api_key or os.getenv("GEMINI_API_KEY")

        if client is not None:
            self.client = client
        else:
            if not resolved_api_key:
                raise ValueError("GEMINI_API_KEY is required.")
            if genai is None:
                raise ImportError(
                    "google-genai is required for GeminiReasoningProvider."
                )
            self.client = genai.Client(api_key=resolved_api_key)

        self.model = model or os.getenv(
            "GEMINI_REASONING_MODEL",
            DEFAULT_REASONING_MODEL,
        )

    def generate(
        self,
        prompt: str,
    ) -> ReasoningResult:
        config = None
        if genai_types is not None:
            schema = _gemini_schema(ReasoningResult.model_json_schema())
            config = genai_types.GenerateContentConfig(
                temperature=0,
                response_mime_type="application/json",
                response_schema=schema,
            )

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=config,
        )

        content = _extract_text(response)

        if not content:
            raise ValueError("Gemini returned an empty reasoning response.")

        try:
            payload = json.loads(content)
        except json.JSONDecodeError as exc:
            raise ValueError("Gemini returned invalid JSON.") from exc

        try:
            return ReasoningResult.model_validate(payload)
        except ValidationError as exc:
            raise ValueError(
                "Gemini response failed ReasoningResult validation."
            ) from exc
