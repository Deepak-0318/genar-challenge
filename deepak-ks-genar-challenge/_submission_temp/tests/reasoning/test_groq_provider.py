import json
import os
import pytest

from app.reasoning.groq_provider import (
    GroqReasoningProvider,
    _make_groq_strict_schema,
)
from app.reasoning.models import (
    Confidence,
    Observation,
)
@pytest.mark.skipif(
    not os.getenv("RUN_LIVE_GROQ_TESTS"),
    reason="Live Groq tests disabled by default",
)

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
        return FakeResponse(self.content)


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
        "section": "reaction_profile",
        "observations": [
            {
                "observation_id": "obs_001",
                "statement": (
                    "Acute kidney injury was reported "
                    "in 80 cases."
                ),
                "evidence_ids": [
                    "reaction_frequency:reaction:"
                    "case_count:acute_kidney_injury"
                ],
                "confidence": "high",
            }
        ],
        "interpretations": [],
        "limitations": [],
        "review_flags": [],
        "selected_evidence_ids": [
            "reaction_frequency:reaction:"
            "case_count:acute_kidney_injury"
        ],
    }


def test_provider_returns_reasoning_result():
    payload = valid_payload()

    client = FakeGroqClient(
        json.dumps(payload)
    )

    provider = GroqReasoningProvider(
        client=client
    )

    result = provider.generate(
        "test prompt"
    )

    assert result.section == "reaction_profile"
    assert len(result.observations) == 1
    assert (
        result.observations[0].confidence
        == Confidence.HIGH
    )


def test_provider_uses_configured_model():
    payload = valid_payload()

    client = FakeGroqClient(
        json.dumps(payload)
    )

    provider = GroqReasoningProvider(
        client=client,
        model="test-model",
    )

    provider.generate("test prompt")

    call = (
        client
        .chat
        .completions
        .calls[0]
    )

    assert call["model"] == "test-model"


def test_provider_requests_json_schema():
    payload = valid_payload()

    client = FakeGroqClient(
        json.dumps(payload)
    )

    provider = GroqReasoningProvider(
        client=client
    )

    provider.generate("test prompt")

    call = (
        client
        .chat
        .completions
        .calls[0]
    )

    assert (
        call["response_format"]["type"]
        == "json_schema"
    )

    assert (
        call["response_format"]
        ["json_schema"]
        ["name"]
        == "reasoning_result"
    )


def test_provider_uses_zero_temperature():
    payload = valid_payload()

    client = FakeGroqClient(
        json.dumps(payload)
    )

    provider = GroqReasoningProvider(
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

    provider = GroqReasoningProvider(
        client=client
    )

    with pytest.raises(
        ValueError,
        match="empty reasoning response",
    ):
        provider.generate("test prompt")


def test_provider_rejects_invalid_json():
    client = FakeGroqClient(
        "not valid json"
    )

    provider = GroqReasoningProvider(
        client=client
    )

    with pytest.raises(
        ValueError,
        match="invalid JSON",
    ):
        provider.generate("test prompt")


def test_provider_rejects_invalid_schema():
    payload = {
        "section": "reaction_profile",
        "observations": [],
        "interpretations": [],
        "limitations": [],
        "review_flags": [],
        "selected_evidence_ids": [
            123
        ],
    }

    client = FakeGroqClient(
        json.dumps(payload)
    )

    provider = GroqReasoningProvider(
        client=client
    )

    with pytest.raises(
        ValueError,
        match="ReasoningResult validation",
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
        GroqReasoningProvider()
        
def test_groq_schema_requires_all_properties():
    from app.reasoning.models import (
        ReasoningResult,
    )

    schema = (
        ReasoningResult
        .model_json_schema()
    )

    strict_schema = (
        _make_groq_strict_schema(schema)
    )

    assert set(
        strict_schema["required"]
    ) == set(
        strict_schema["properties"]
    )
    
def test_groq_schema_requires_limitation_evidence_ids():
    from app.reasoning.models import (
        ReasoningResult,
    )

    schema = (
        ReasoningResult
        .model_json_schema()
    )

    strict_schema = (
        _make_groq_strict_schema(schema)
    )

    limitation = (
        strict_schema["$defs"]["Limitation"]
    )

    assert set(
        limitation["required"]
    ) == set(
        limitation["properties"]
    )

    assert "evidence_ids" in (
        limitation["required"]
    )