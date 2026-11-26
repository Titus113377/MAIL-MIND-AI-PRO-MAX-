"""Automated test suite for MAILMIND AI (using mocked Gemini responses + Streamlit AppTest)."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from components import dashboard, email_generator, history, linkedin_generator
from utils import gemini, helpers, prompts


def _fake_response(payload_json: str) -> SimpleNamespace:
    return SimpleNamespace(text=payload_json)


# ---------------------------------------------------------------------------
# Input validation & constants tests
# ---------------------------------------------------------------------------

def test_category_and_tone_counts() -> None:
    assert len(prompts.EMAIL_CATEGORIES) == 11
    assert set(prompts.EMAIL_TONES) == {
        "Formal",
        "Professional",
        "Friendly",
        "Persuasive",
        "Respectful",
    }
    assert prompts.EMAIL_LENGTHS == ["Short", "Standard", "Detailed"]
    assert len(prompts.LINKEDIN_CATEGORIES) == 8
    assert prompts.LINKEDIN_MAX_CHARS == 300


def test_validate_email_inputs_rejects_missing_fields() -> None:
    with pytest.raises(ValueError, match="recipient's name"):
        gemini.validate_email_inputs(
            recipient_name="   ",
            recipient_designation="Manager",
            company="Acme",
            purpose="Applying for backend role",
        )

    with pytest.raises(ValueError, match="purpose"):
        gemini.validate_email_inputs(
            recipient_name="Ananya",
            recipient_designation="Manager",
            company="Acme",
            purpose="hi",
        )


def test_validate_linkedin_inputs_rejects_invalid_category() -> None:
    with pytest.raises(ValueError, match="LinkedIn message category"):
        gemini.validate_linkedin_inputs(
            recipient_name="Vikram",
            recipient_designation="Recruiter",
            company="Crestline",
            purpose="Interested in summer internship",
            category="Invalid Category",
        )


# ---------------------------------------------------------------------------
# API key resolution priority & error handling tests
# ---------------------------------------------------------------------------

def test_api_key_priority_prefers_secrets_over_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GEMINI_API_KEY", "env-key-value")
    with patch.object(gemini, "_read_secret", return_value="secret-key-value"):
        assert gemini.get_gemini_api_key() == "secret-key-value"


def test_api_key_falls_back_to_env_when_secret_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GEMINI_API_KEY", "env-key-value")
    with patch.object(gemini, "_read_secret", return_value=""):
        assert gemini.get_gemini_api_key() == "env-key-value"


def test_missing_api_key_raises_clean_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with patch.object(gemini, "_read_secret", return_value=""), patch.object(
        gemini, "_load_env_files"
    ):
        with pytest.raises(gemini.GeminiServiceError) as exc_info:
            gemini.get_gemini_api_key()
        assert exc_info.value.code == "MISSING_API_KEY"


def test_placeholder_api_key_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY")
    with patch.object(gemini, "_read_secret", return_value=""), patch.object(
        gemini, "_load_env_files"
    ):
        with pytest.raises(gemini.GeminiServiceError) as exc_info:
            gemini.get_gemini_api_key()
        assert exc_info.value.code == "MISSING_API_KEY"


def test_error_mapping_never_leaks_api_key() -> None:
    err = gemini._map_gemini_error(RuntimeError("401 API_KEY_INVALID for key super-secret-xyz"))
    assert err.code == "INVALID_API_KEY"
    assert "super-secret-xyz" not in err.message

    rate_err = gemini._map_gemini_error(RuntimeError("429 RESOURCE_EXHAUSTED quota exceeded"))
    assert rate_err.code == "RATE_LIMIT"

    net_err = gemini._map_gemini_error(ConnectionError("Failed to establish connection"))
    assert net_err.code == "NETWORK_ERROR"


# ---------------------------------------------------------------------------
# Mocked Gemini generation & LinkedIn 300-char enforcement tests
# ---------------------------------------------------------------------------

def test_generate_email_with_mocked_sdk() -> None:
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = _fake_response(
        '{"subject": "Application for Backend Engineer Role", '
        '"body": "Dear Ananya,\\n\\nI am writing to express my interest in the Backend Engineer role at Acme.\\n\\nBest regards,\\nAarav"}'
    )

    with patch.object(gemini, "_create_client", return_value=mock_client), patch.object(
        gemini, "get_configured_model", return_value="gemini-2.5-flash"
    ):
        result = gemini.generate_email(
            recipient_name="Ananya",
            recipient_designation="Engineering Manager",
            company="Acme",
            purpose="Applying for the Backend Engineer role with Python experience.",
            category="Job Application",
            tone="Formal",
            length="Standard",
            sender_name="Aarav",
        )

    assert result["subject"] == "Application for Backend Engineer Role"
    assert "Dear Ananya" in result["body"]
    assert result["tone"] == "Formal"
    assert result["length"] == "Standard"
    mock_client.models.generate_content.assert_called_once()


def test_generate_linkedin_retries_shorten_when_over_300_chars() -> None:
    over_limit = "Hi Vikram, " + ("A" * 315)
    within_limit = (
        "Hi Vikram, I'm a CS senior experienced in Python APIs and very interested in "
        "Crestline's Summer 2027 engineering internship. Would love to connect!"
    )
    assert len(over_limit) > 300
    assert len(within_limit) <= 300

    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = [
        _fake_response(f'{{"message": "{over_limit}"}}'),
        _fake_response(f'{{"message": "{within_limit}"}}'),
    ]

    with patch.object(gemini, "_create_client", return_value=mock_client), patch.object(
        gemini, "get_configured_model", return_value="gemini-2.5-flash"
    ):
        result = gemini.generate_linkedin_message(
            recipient_name="Vikram",
            recipient_designation="Senior Recruiter",
            company="Crestline",
            purpose="Expressing interest in Summer 2027 engineering internship.",
            category="Internship Inquiry",
        )

    assert result["message"] == within_limit
    assert result["character_count"] == len(within_limit)
    assert result["character_count"] <= 300
    assert result["shorten_retries"] == 1
    assert mock_client.models.generate_content.call_count == 2


def test_generate_linkedin_raises_if_all_shorten_retries_exceed_300() -> None:
    always_too_long = "Hi Vikram, " + ("B" * 340)
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = _fake_response(
        f'{{"message": "{always_too_long}"}}'
    )

    with patch.object(gemini, "_create_client", return_value=mock_client), patch.object(
        gemini, "get_configured_model", return_value="gemini-2.5-flash"
    ):
        with pytest.raises(gemini.GeminiServiceError) as exc_info:
            gemini.generate_linkedin_message(
                recipient_name="Vikram",
                recipient_designation="Senior Recruiter",
                company="Crestline",
                purpose="Expressing interest in Summer 2027 engineering internship.",
                category="Internship Inquiry",
            )

    assert exc_info.value.code == "LENGTH_LIMIT_EXCEEDED"
    assert mock_client.models.generate_content.call_count == 1 + gemini.MAX_SHORTEN_RETRIES


# ---------------------------------------------------------------------------
# Session state, history helpers & component module tests
# ---------------------------------------------------------------------------

def test_session_helpers_history_and_clear_workflows(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_state: dict = {}
    monkeypatch.setattr(helpers.st, "session_state", fake_state)

    helpers.init_session_state()
    assert fake_state["current_page"] == "Dashboard"
    assert fake_state["total_generated"] == 0
    assert fake_state["history"] == []

    helpers.navigate_to("Email Studio")
    assert fake_state["current_page"] == "Email Studio"
    helpers.navigate_to("NonExistentPage")
    assert fake_state["current_page"] == "Email Studio"

    helpers.record_generation_count()
    assert fake_state["total_generated"] == 1

    inserted = helpers.add_history_entry(
        generation_id="gen-1",
        generation_type="Email",
        category="Job Application",
        tone="Professional",
        subject="Application for Backend Role",
        content="Dear Hiring Manager...",
        recipient_name="Ananya",
        company="Acme",
    )
    assert inserted is True
    assert len(fake_state["history"]) == 1

    # Duplicate generation_id should not insert twice
    duplicate = helpers.add_history_entry(
        generation_id="gen-1",
        generation_type="Email",
        category="Job Application",
        tone="Professional",
        subject="Application for Backend Role",
        content="Dear Hiring Manager...",
    )
    assert duplicate is False
    assert len(fake_state["history"]) == 1

    # Clear Email workspace preserves history
    fake_state["email_recipient_name"] = "Ananya"
    fake_state["email_result"] = {"subject": "Test", "body": "Body", "saved_to_history": True}
    helpers.clear_email_workspace()
    assert fake_state["email_recipient_name"] == ""
    assert fake_state["email_result"] is None
    assert len(fake_state["history"]) == 1

    # Clear LinkedIn workspace preserves history
    fake_state["li_recipient_name"] = "Vikram"
    fake_state["linkedin_result"] = {"message": "Hi Vikram", "character_count": 9}
    helpers.clear_linkedin_workspace()
    assert fake_state["li_recipient_name"] == ""
    assert fake_state["linkedin_result"] is None
    assert len(fake_state["history"]) == 1

    helpers.clear_history()
    assert fake_state["history"] == []


def test_component_renderers_are_importable() -> None:
    assert callable(dashboard.render_dashboard)
    assert callable(email_generator.render_email_generator)
    assert callable(linkedin_generator.render_linkedin_generator)
    assert callable(history.render_history)
