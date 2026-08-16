from __future__ import annotations

import json
import os

from groq import Groq
from pydantic import ValidationError

from app.reasoning.models import ReasoningResult


DEFAULT_GROQ_MODEL = "openai/gpt-oss-20b"


def _make_groq_strict_schema(schema: dict) -> dict:
    """
    Convert a Pydantic JSON schema into a schema compatible
    with Groq strict structured outputs.
    Groq requires every object to specify its required fields
    and forbid additional keys.
    """
    schema = dict(schema)

    if "properties" in schema:
        properties = schema["properties"]
        schema["required"] = list(properties.keys())
        schema["additionalProperties"] = False
        for property_schema in properties.values():
            if isinstance(property_schema, dict):
                _make_groq_strict_schema(property_schema)
    elif schema.get("type") == "object":
        schema["required"] = []
        schema["additionalProperties"] = False

    if "$defs" in schema:
        schema["$defs"] = {
            name: _make_groq_strict_schema(definition)
            if isinstance(definition, dict)
            else definition
            for name, definition in schema["$defs"].items()
        }

    if "items" in schema:
        items = schema["items"]
        if isinstance(items, dict):
            schema["items"] = _make_groq_strict_schema(items)

    return schema


class GroqReasoningProvider:
    """
    Groq-backed implementation of the ReasoningProvider contract.

    The provider is responsible only for:
    - calling Groq
    - requesting structured JSON
    - parsing the response
    - validating the response against ReasoningResult

    Evidence-reference validation is intentionally handled separately.
    """

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        client: Groq | None = None,
    ) -> None:
        resolved_api_key = (
            api_key
            or os.getenv("GROQ_API_KEY")
        )

        if client is not None:
            self.client = client
        else:
            if not resolved_api_key:
                raise ValueError(
                    "GROQ_API_KEY is required."
                )

            self.client = Groq(
                api_key=resolved_api_key
            )

        self.model = (
            model
            or os.getenv(
                "GROQ_REASONING_MODEL",
                DEFAULT_GROQ_MODEL,
            )
        )

    def generate(
        self,
        prompt: str,
    ) -> ReasoningResult:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            temperature=0,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "reasoning_result",
                    "schema": _make_groq_strict_schema(
                        ReasoningResult.model_json_schema()
                    ),
                    "strict": True,
                },
            },
        
        )

        content = response.choices[0].message.content

        if not content:
            raise ValueError(
                "Groq returned an empty reasoning response."
            )

        try:
            payload = json.loads(content)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "Groq returned invalid JSON."
            ) from exc

        try:
            return ReasoningResult.model_validate(
                payload
            )
        except ValidationError as exc:
            raise ValueError(
                "Groq response failed ReasoningResult validation."
            ) from exc
    
