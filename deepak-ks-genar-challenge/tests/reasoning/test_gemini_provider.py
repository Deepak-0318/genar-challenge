import json

import pytest

from app.reasoning.gemini_provider import (
    GeminiReasoningProvider,
    _gemini_schema,
)
from app.reasoning.models import ReasoningResult


class FakeGeminiMessage:
    def __init__(self, text):
        self.text = text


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
        "section": "reaction_profile",
        "observations": [
            {
                "observation_id": "obs_001",
                "statement": "Acute kidney injury was reported in 80 cases.",
                "evidence_ids": [
                    "reaction_frequency:reaction:case_count:acute_kidney_injury"
                ],
                "confidence": "high",
            }
        ],
        "interpretations": [],
        "limitations": [],
        "review_flags": [],
        "selected_evidence_ids": [
            "reaction_frequency:reaction:case_count:acute_kidney_injury"
        ],
    }


def test_provider_returns_reasoning_result():
    client = FakeGeminiClient(json.dumps(valid_payload()))
    provider = GeminiReasoningProvider(client=client)

    result = provider.generate("test prompt")

    assert result.section == "reaction_profile"
    assert result.observations[0].observation_id == "obs_001"


def test_provider_uses_configured_model():
    client = FakeGeminiClient(json.dumps(valid_payload()))
    provider = GeminiReasoningProvider(client=client, model="gemini-test-model")

    provider.generate("test prompt")

    call = client.models.calls[0]
    assert call["model"] == "gemini-test-model"


def test_provider_rejects_empty_response():
    client = FakeGeminiClient("")
    provider = GeminiReasoningProvider(client=client)

    with pytest.raises(ValueError, match="empty reasoning response"):
        provider.generate("test prompt")


def test_provider_rejects_invalid_json():
    client = FakeGeminiClient("not valid json")
    provider = GeminiReasoningProvider(client=client)

    with pytest.raises(ValueError, match="invalid JSON"):
        provider.generate("test prompt")


def test_provider_rejects_invalid_schema():
    payload = valid_payload()
    payload["selected_evidence_ids"] = [123]
    client = FakeGeminiClient(json.dumps(payload))
    provider = GeminiReasoningProvider(client=client)

    with pytest.raises(ValueError, match="ReasoningResult validation"):
        provider.generate("test prompt")


def test_provider_requires_api_key_without_client(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    with pytest.raises(ValueError, match="GEMINI_API_KEY"):
        GeminiReasoningProvider()


def test_gemini_schema_removes_unsupported_keywords():
    schema = ReasoningResult.model_json_schema()
    converted = _gemini_schema(schema)

    assert "additionalProperties" not in json.dumps(converted)
    assert "additional_properties" not in json.dumps(converted)
    assert "strict" not in json.dumps(converted)
    assert set(converted["required"]) == {"section"}


def test_gemini_schema_keeps_nested_array_items():
    schema = ReasoningResult.model_json_schema()
    converted = _gemini_schema(schema)

    observations = converted["properties"]["observations"]
    item_schema = observations["items"]
    assert "$ref" in item_schema
    assert item_schema["$ref"].endswith("Observation")
    assert "Observation" in converted["$defs"]
    assert "evidence_ids" in converted["$defs"]["Observation"]["properties"]


def test_gemini_schema_preserves_validation_model():
    payload = valid_payload()
    schema = _gemini_schema(ReasoningResult.model_json_schema())
    assert schema is not None
    validated = ReasoningResult.model_validate(payload)
    assert validated.section == "reaction_profile"
    assert validated.selected_evidence_ids[0].startswith("reaction_frequency")
