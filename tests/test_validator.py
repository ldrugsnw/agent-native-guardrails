from unittest.mock import Mock

import httpx
import pytest

from agent_native_guardrails import JevAPIError, SemanticValidator, ValidationResult

URL = "https://api.typesafe.ai/v1/systemone"


@pytest.fixture
def post(monkeypatch):
    monkeypatch.setenv("TYPESAFE_API_KEY", "test-key")
    mock = Mock()
    monkeypatch.setattr(httpx, "post", mock)
    return mock


@pytest.mark.parametrize("probability, valid", [(0.9, True), (0.6, True), (0.59, False)])
def test_validate(post, probability, valid):
    post.return_value = httpx.Response(
        200, request=httpx.Request("POST", URL),
        json={"answers": {"check": {"type": "noul", "noul": probability}}},
    )
    result = SemanticValidator(threshold=0.6).validate(text="본문", rule="사실인가?")
    assert result == ValidationResult(valid, probability)
    post.assert_called_once_with(
        URL,
        headers={"Authorization": "Bearer test-key"},
        json={
            "model": "jev-latest",
            "state": "본문",
            "questions": {"check": {"type": "noul", "instructions": "사실인가?"}},
        },
        timeout=10.0,
    )


@pytest.mark.parametrize("threshold", [-0.1, 1.1, float("nan")])
def test_invalid_threshold(threshold):
    with pytest.raises(ValueError):
        SemanticValidator(threshold)


def test_missing_key(post, monkeypatch):
    monkeypatch.delenv("TYPESAFE_API_KEY")
    with pytest.raises(ValueError, match="TYPESAFE_API_KEY"):
        SemanticValidator().validate("본문", "조건")
    post.assert_not_called()


def test_timeout(post):
    post.side_effect = httpx.ReadTimeout("timeout")
    with pytest.raises(JevAPIError, match="timed out"):
        SemanticValidator().validate("본문", "조건")
    post.assert_called_once()


@pytest.mark.parametrize("status, body", [
    (401, "{}"),
    (200, "invalid JSON"),
    (200, "{}"),
    (200, '{"answers":{"check":{"noul":true}}}'),
    (200, '{"answers":{"check":{"noul":1.1}}}'),
])
def test_unusable_response(post, status, body):
    post.return_value = httpx.Response(status, request=httpx.Request("POST", URL), text=body)
    with pytest.raises(JevAPIError):
        SemanticValidator().validate("본문", "조건")


def test_validate_many_sends_one_request_and_matches_by_name(post):
    post.return_value = httpx.Response(
        200,
        request=httpx.Request("POST", URL),
        json={"answers": {"clear": {"noul": 0.4}, "accurate": {"noul": 0.7}}},
    )
    results = SemanticValidator(threshold=0.7).validate_many(
        text="본문", rules={"accurate": "사실인가?", "clear": "명확한가?"}
    )
    post.assert_called_once()
    payload = post.call_args.kwargs["json"]
    assert payload["state"] == "본문"
    assert payload["questions"] == {
        "accurate": {"type": "noul", "instructions": "사실인가?"},
        "clear": {"type": "noul", "instructions": "명확한가?"},
    }
    assert results == {
        "accurate": ValidationResult(True, 0.7),
        "clear": ValidationResult(False, 0.4),
    }


def test_validate_many_missing_answer(post):
    post.return_value = httpx.Response(
        200, request=httpx.Request("POST", URL), json={"answers": {"a": {"noul": 0.9}}}
    )
    with pytest.raises(JevAPIError):
        SemanticValidator().validate_many("본문", {"a": "사실인가?", "b": "명확한가?"})


def test_validate_many_empty_rules(post):
    assert SemanticValidator().validate_many("본문", {}) == {}
    post.assert_not_called()
