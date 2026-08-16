import json

import pytest

from app.reporting.gemini_provider import (
    GeminiGenerationProvider,
    _gemini_schema,
)
from app.reporting.models import GeneratedSection


class FakeGeminiResponse:
    def __init__(self, text):
        self.text = text


class FakeGeminiModels:
    def __init__(self, content):
        self.content = content
        self.calls = []

    def generate_content(self, **kwargs):
        self.calls.append(kwargs)
        return FakeGeminiResponse(self.content)


class FakeGeminiClient:
    def __init__(self, content):
        self.models = FakeGeminiModels(content)


def valid_payload():
    return {
        "section_id": "reaction_adverse_event_analysis",
        "title": "Reaction / Adverse Event Analysis",
        "content": "Acute kidney injury was reported in the supplied cases.",
        "evidence_ids": ["evidence_001"],
        "context_version": "1.0",
        "prompt_version": "1.0",
        "generation_metadata": {"model": "test-model"},
    }


def test_provider_returns_generated_section():
    client = FakeGeminiClient(json.dumps(valid_payload()))
    provider = GeminiGenerationProvider(client=client)

    result = provider.generate("test prompt")

    assert result.section_id == "reaction_adverse_event_analysis"
    assert result.evidence_ids == ["evidence_001"]


def test_provider_uses_configured_model():
    client = FakeGeminiClient(json.dumps(valid_payload()))
    provider = GeminiGenerationProvider(client=client, model="gemini-test-model")

    provider.generate("test prompt")

    call = client.models.calls[0]
    assert call["model"] == "gemini-test-model"


def test_provider_rejects_empty_response():
    client = FakeGeminiClient("")
    provider = GeminiGenerationProvider(client=client)

    with pytest.raises(ValueError, match="empty generation response"):
        provider.generate("test prompt")


def test_provider_rejects_invalid_json():
    client = FakeGeminiClient("not valid json")
    provider = GeminiGenerationProvider(client=client)

    with pytest.raises(ValueError, match="invalid JSON"):
        provider.generate("test prompt")


def test_provider_rejects_invalid_schema():
    payload = valid_payload()
    payload["evidence_ids"] = [123]
    client = FakeGeminiClient(json.dumps(payload))
    provider = GeminiGenerationProvider(client=client)

    with pytest.raises(ValueError, match="GeneratedSection validation"):
        provider.generate("test prompt")


def test_provider_requires_api_key_without_client(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    with pytest.raises(ValueError, match="GEMINI_API_KEY"):
        GeminiGenerationProvider()


def test_gemini_schema_removes_unsupported_keywords():
    schema = GeneratedSection.model_json_schema()
    converted = _gemini_schema(schema)

    assert "additionalProperties" not in json.dumps(converted)
    assert "additional_properties" not in json.dumps(converted)
    assert "strict" not in json.dumps(converted)
    assert set(converted["required"]) == {"section_id", "title", "content", "context_version", "prompt_version"}


def test_gemini_schema_keeps_nested_array_items():
    schema = GeneratedSection.model_json_schema()
    converted = _gemini_schema(schema)

    evidence_ids = converted["properties"]["evidence_ids"]
    assert evidence_ids["type"] == "array"
    assert evidence_ids["items"]["type"] == "string"


def test_gemini_schema_preserves_validation_model():
    payload = valid_payload()
    schema = _gemini_schema(GeneratedSection.model_json_schema())
    assert schema is not None
    validated = GeneratedSection.model_validate(payload)
    assert validated.section_id == "reaction_adverse_event_analysis"
    assert validated.evidence_ids == ["evidence_001"]
