from __future__ import annotations

import copy
import json
import os
from typing import Any

from groq import Groq
from pydantic import ValidationError

from app.reporting.models import GeneratedSection


DEFAULT_GENERATION_MODEL = "openai/gpt-oss-20b"


def _make_generation_schema(
    schema: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Convert a Pydantic JSON schema into a Groq-compatible
    strict JSON schema.

    Groq strict mode requires:
    - additionalProperties=false
    - every property listed in required
    """

    if schema is None:
        schema = GeneratedSection.model_json_schema()

    schema = copy.deepcopy(schema)

    def transform(node: Any) -> Any:
        if isinstance(node, dict):
            result = {
                key: transform(value)
                for key, value in node.items()
            }

            if result.get("type") == "object":
                result["additionalProperties"] = False

                properties = result.get("properties")

                if isinstance(properties, dict):
                    result["properties"] = {
                        key: transform(value)
                        for key, value in properties.items()
                    }

                    result["required"] = list(
                        result["properties"].keys()
                    )

            return result

        if isinstance(node, list):
            return [
                transform(item)
                for item in node
            ]

        return node

    return transform(schema)

# Backwards-compatible helper name used by tests and
# existing code.
def _make_groq_strict_schema(
    schema: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return _make_generation_schema(schema)


class GroqGenerationProvider:
    """
    Groq-backed provider for controlled report generation.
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
                "GROQ_REPORTING_MODEL",
                DEFAULT_GENERATION_MODEL,
            )
        )

    def generate(
        self,
        prompt: str,
    ) -> GeneratedSection:

        schema = _make_generation_schema()

        response = (
            self.client
            .chat
            .completions
            .create(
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
                        "name": "generated_section",
                        "schema": schema,
                        "strict": True,
                    },
                },
            )
        )

        content = (
            response
            .choices[0]
            .message
            .content
        )

        if not content:
            raise ValueError(
                "Groq returned an empty generation response."
            )

        try:
            payload = json.loads(content)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "Groq returned invalid JSON."
            ) from exc

        try:
            return GeneratedSection.model_validate(
                payload
            )
        except ValidationError as exc:
            raise ValueError(
                "Groq response failed GeneratedSection "
                "validation."
            ) from exc