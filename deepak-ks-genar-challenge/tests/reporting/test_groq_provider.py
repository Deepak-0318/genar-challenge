from __future__ import annotations

import json

import pytest

from app.reporting.groq_provider import (
    GroqGenerationProvider,
    DEFAULT_GENERATION_MODEL,
    _make_generation_schema,
    _make_groq_strict_schema,
)

from app.reporting.models import GeneratedSection

class FakeMessage:
    def __init__(self, content):
        self.content = content


class FakeChoice:
    def __init__(self, content):
        self.message = FakeMessage(content)


class FakeResponse:
    def __init__(self, content):
        self.choices = [
            FakeChoice(content)
        ]


class FakeCompletions:
    def __init__(self, content):
        self.content = content
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return FakeResponse(
            self.content
        )


class FakeChat:
    def __init__(self, content):
        self.completions = FakeCompletions(
            content
        )


class FakeGroqClient:
    def __init__(self, content):
        self.chat = FakeChat(content)


def valid_payload():
    return {
        "section_id": "reaction_adverse_event_analysis",
        "title": (
            "Reaction / Adverse Event Analysis"
        ),
        "content": (
            "Acute kidney injury was reported "
            "in the supplied cases."
        ),
        "evidence_ids": [
            "evidence_001"
        ],
        "context_version": "1.0",
        "prompt_version": "1.0",
        "generation_metadata": {
            "model": "test-model"
        },
    }


def test_provider_returns_generated_section():
    client = FakeGroqClient(
        json.dumps(valid_payload())
    )

    provider = GroqGenerationProvider(
        client=client
    )

    result = provider.generate(
        "test prompt"
    )

    assert (
        result.section_id
        == "reaction_adverse_event_analysis"
    )

    assert (
        result.evidence_ids
        == ["evidence_001"]
    )


def test_provider_uses_configured_model():
    client = FakeGroqClient(
        json.dumps(valid_payload())
    )

    provider = GroqGenerationProvider(
        client=client,
        model="test-generation-model",
    )

    provider.generate("test prompt")

    call = (
        client
        .chat
        .completions
        .calls[0]
    )

    assert (
        call["model"]
        == "test-generation-model"
    )


def test_provider_uses_default_model():
    client = FakeGroqClient(
        json.dumps(valid_payload())
    )

    provider = GroqGenerationProvider(
        client=client
    )

    assert (
        provider.model
        == DEFAULT_GENERATION_MODEL
    )


def test_provider_requests_json_schema():
    client = FakeGroqClient(
        json.dumps(valid_payload())
    )

    provider = GroqGenerationProvider(
        client=client
    )

    provider.generate("test prompt")

    call = (
        client
        .chat
        .completions
        .calls[0]
    )

    response_format = call[
        "response_format"
    ]

    assert (
        response_format["type"]
        == "json_schema"
    )

    assert (
        response_format["json_schema"]["name"]
        == "generated_section"
    )


def test_provider_uses_strict_schema():
    client = FakeGroqClient(
        json.dumps(valid_payload())
    )

    provider = GroqGenerationProvider(
        client=client
    )

    provider.generate("test prompt")

    call = (
        client
        .chat
        .completions
        .calls[0]
    )

    schema = (
        call["response_format"]
        ["json_schema"]
        ["schema"]
    )

    assert (
        schema["additionalProperties"]
        is False
    )


def test_provider_uses_zero_temperature():
    client = FakeGroqClient(
        json.dumps(valid_payload())
    )

    provider = GroqGenerationProvider(
        client=client
    )

    provider.generate("test prompt")

    call = (
        client
        .chat
        .completions
        .calls[0]
    )

    assert call["temperature"] == 0


def test_provider_rejects_empty_response():
    client = FakeGroqClient("")

    provider = GroqGenerationProvider(
        client=client
    )

    with pytest.raises(
        ValueError,
        match="empty generation response",
    ):
        provider.generate("test prompt")


def test_provider_rejects_invalid_json():
    client = FakeGroqClient(
        "not valid json"
    )

    provider = GroqGenerationProvider(
        client=client
    )

    with pytest.raises(
        ValueError,
        match="invalid JSON",
    ):
        provider.generate("test prompt")


def test_provider_rejects_invalid_schema():
    payload = valid_payload()

    payload["evidence_ids"] = [
        123
    ]

    client = FakeGroqClient(
        json.dumps(payload)
    )

    provider = GroqGenerationProvider(
        client=client
    )

    with pytest.raises(
        ValueError,
        match="GeneratedSection validation",
    ):
        provider.generate("test prompt")


def test_provider_requires_api_key_without_client(
    monkeypatch,
):
    monkeypatch.delenv(
        "GROQ_API_KEY",
        raising=False,
    )

    with pytest.raises(
        ValueError,
        match="GROQ_API_KEY",
    ):
        GroqGenerationProvider()


def test_schema_is_json_serializable():
    schema = _make_generation_schema()

    serialized = json.dumps(schema)

    assert serialized
    
def test_generated_section_schema_is_groq_strict():
    schema = _make_groq_strict_schema(
        GeneratedSection.model_json_schema()
    )

    assert (
        schema["additionalProperties"]
        is False
    )


def test_generation_metadata_is_groq_strict():
    schema = _make_groq_strict_schema(
        GeneratedSection.model_json_schema()
    )

    metadata_schema = (
        schema["properties"]
        ["generation_metadata"]
    )

    assert (
        metadata_schema["additionalProperties"]
        is False
    )


def test_strict_schema_transforms_nested_objects():
    schema = {
        "type": "object",
        "properties": {
            "outer": {
                "type": "object",
                "properties": {
                    "inner": {
                        "type": "object",
                        "properties": {
                            "value": {
                                "type": "string"
                            }
                        },
                    }
                },
            }
        },
    }

    result = _make_groq_strict_schema(
        schema
    )

    assert (
        result["additionalProperties"]
        is False
    )

    assert (
        result["properties"]["outer"]
        ["additionalProperties"]
        is False
    )

    assert (
        result["properties"]["outer"]
        ["properties"]["inner"]
        ["additionalProperties"]
        is False
    )


def test_strict_schema_preserves_array_items():
    schema = {
        "type": "object",
        "properties": {
            "items": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "value": {
                            "type": "string"
                        }
                    },
                },
            }
        },
    }

    result = _make_groq_strict_schema(
        schema
    )

    item_schema = (
        result["properties"]
        ["items"]
        ["items"]
    )

    assert (
        item_schema["additionalProperties"]
        is False
    )