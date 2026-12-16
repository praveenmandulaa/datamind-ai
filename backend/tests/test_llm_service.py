from unittest.mock import patch

from app.services.llm_service import generate_answer

SUMMARY = {
    "rows": 1000,
    "columns": 8,
    "missing": 20,
    "duplicates": 0,
}


def test_local_summary_without_consent():
    with patch(
        "app.services.llm_service.gemini_answer"
    ) as provider:
        result = generate_answer("Explain", SUMMARY, False)

        assert result["provider"] == "local"
        assert result["mode"] == "local summary"
        provider.assert_not_called()


def test_gemini_success(monkeypatch):
    monkeypatch.setenv("DATAMIND_LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    with patch(
        "app.services.llm_service.gemini_answer",
        return_value={
            "answer": "Test response",
            "mode": "LLM",
            "provider": "gemini",
            "model": "gemini-3.1-flash-lite",
        },
    ):
        result = generate_answer("Explain", SUMMARY, True)

    assert result["provider"] == "gemini"
    assert result["answer"] == "Test response"


def test_provider_failure(monkeypatch):
    monkeypatch.setenv("DATAMIND_LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    with patch(
        "app.services.llm_service.gemini_answer",
        side_effect=RuntimeError("Unavailable"),
    ):
        result = generate_answer("Explain", SUMMARY, True)

    assert result["provider"] == "local"


def test_missing_api_key(monkeypatch):
    monkeypatch.setenv("DATAMIND_LLM_PROVIDER", "gemini")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    result = generate_answer("Explain", SUMMARY, True)

    assert result["provider"] == "local"
