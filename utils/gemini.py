"""Official Google Gen AI SDK integration, API key resolution, and validation for MAILMIND AI."""

from __future__ import annotations

import json
import os
import re
import uuid
from pathlib import Path
from typing import Any

import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import errors as genai_errors
from google.genai import types

from utils.prompts import (
    BASE_SYSTEM_INSTRUCTION,
    EMAIL_CATEGORIES,
    EMAIL_LENGTHS,
    EMAIL_TONES,
    LINKEDIN_CATEGORIES,
    LINKEDIN_MAX_CHARS,
    LINKEDIN_TONES,
    build_email_prompt,
    build_linkedin_prompt,
    build_linkedin_shorten_prompt,
)

DEFAULT_GEMINI_MODEL = "models/gemini-2.5-flash-lite"
MAX_SHORTEN_RETRIES = 3

_PLACEHOLDER_KEYS = {
    "",
    "YOUR_GEMINI_API_KEY",
    "your_api_key_here",
    "MY_GEMINI_API_KEY",
    "your_actual_gemini_api_key",
}
_PROJECT_ENV_PATH = Path(__file__).resolve().parent.parent / ".env"


class GeminiServiceError(Exception):
    """Domain error with a safe, user-facing message (never contains secret values)."""

    def __init__(self, message: str, code: str = "GEMINI_ERROR") -> None:
        super().__init__(message)
        self.message = message
        self.code = code


def _read_secret(name: str) -> str:
    """Safely read a key from Streamlit Secrets without raising if secrets.toml is absent."""
    try:
        if name in st.secrets:
            raw = st.secrets[name]
            return str(raw).strip() if raw is not None else ""
    except Exception:
        return ""
    return ""


def _load_env_files() -> None:
    """Load environment variables from project .env and working directory .env."""
    if _PROJECT_ENV_PATH.exists():
        load_dotenv(dotenv_path=_PROJECT_ENV_PATH, override=False)
    load_dotenv(override=False)


def get_gemini_api_key() -> str:
    """Resolve GEMINI_API_KEY with Streamlit Secrets priority, then python-dotenv env vars."""
    secret_key = _read_secret("GEMINI_API_KEY")
    if secret_key and secret_key not in _PLACEHOLDER_KEYS:
        return secret_key

    _load_env_files()
    env_key = os.getenv("GEMINI_API_KEY", "").strip()
    if env_key and env_key not in _PLACEHOLDER_KEYS:
        return env_key

    raise GeminiServiceError(
        "Gemini API key is missing. Configure GEMINI_API_KEY in Streamlit Secrets "
        "or in a local .env file (see .env.example).",
        code="MISSING_API_KEY",
    )


def has_configured_api_key() -> bool:
    """Return True if a non-placeholder GEMINI_API_KEY is available, without exposing it."""
    try:
        return bool(get_gemini_api_key())
    except GeminiServiceError:
        return False


def get_configured_model() -> str:
    """Return the configured Gemini model name from Secrets/env or the default supported model."""
    secret_model = _read_secret("GEMINI_MODEL")
    if secret_model:
        return secret_model

    _load_env_files()
    env_model = os.getenv("GEMINI_MODEL", "").strip()
    return env_model or DEFAULT_GEMINI_MODEL


def _create_client() -> genai.Client:
    """Create a Google Gen AI client using the resolved API key."""
    api_key = get_gemini_api_key()
    return genai.Client(api_key=api_key)


def _strip_json_fences(raw_text: str) -> str:
    """Remove accidental markdown JSON code fences if present."""
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


def _parse_json_response(response: Any) -> dict[str, Any]:
    """Validate that Gemini returned non-empty, parseable JSON object text."""
    raw_text = (getattr(response, "text", None) or "").strip()
    if not raw_text:
        raise GeminiServiceError(
            "Gemini returned an empty response. Please try generating again.",
            code="EMPTY_RESPONSE",
        )

    cleaned = _strip_json_fences(raw_text)
    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise GeminiServiceError(
            "Received an unexpected response format from Gemini. Please try again.",
            code="INVALID_JSON",
        ) from exc

    if not isinstance(parsed, dict):
        raise GeminiServiceError(
            "Received an unexpected structured payload from Gemini. Please try again.",
            code="INVALID_PAYLOAD",
        )
    return parsed


def _map_gemini_error(exc: Exception) -> GeminiServiceError:
    """Convert SDK, HTTP, and network exceptions into safe, clear user-facing errors."""
    if isinstance(exc, GeminiServiceError):
        return exc

    if isinstance(exc, (ConnectionError, TimeoutError, OSError)):
        return GeminiServiceError(
            "Network error while contacting Google Gemini. Check your internet connection and try again.",
            code="NETWORK_ERROR",
        )

    status_code = getattr(exc, "code", None)
    raw_msg = str(exc).lower()

    if isinstance(exc, genai_errors.APIError) or status_code is not None:
        if status_code == 400 and ("api key" in raw_msg or "api_key_invalid" in raw_msg):
            return GeminiServiceError(
                "Invalid Gemini API key. Please verify your GEMINI_API_KEY value.",
                code="INVALID_API_KEY",
            )
        if status_code in (401, 403) or "permission_denied" in raw_msg or "api_key_invalid" in raw_msg:
            return GeminiServiceError(
                "Gemini API key is invalid or unauthorized. Please check your GEMINI_API_KEY.",
                code="PERMISSION_DENIED",
            )
        if status_code == 429 or "resource_exhausted" in raw_msg or "quota" in raw_msg or "rate limit" in raw_msg:
            return GeminiServiceError(
                "Gemini API rate limit or quota exceeded. Please wait a moment and try again.",
                code="RATE_LIMIT",
            )
        if status_code == 404 or "not_found" in raw_msg:
            return GeminiServiceError(
                "The configured Gemini model was not found or is unavailable. Check GEMINI_MODEL.",
                code="MODEL_NOT_FOUND",
            )
        if status_code in (500, 502, 503, 504):
            return GeminiServiceError(
                "Google Gemini service is temporarily unavailable. Please try again shortly.",
                code="SERVICE_UNAVAILABLE",
            )

    if any(token in raw_msg for token in ("api_key_invalid", "api key not valid", "invalid api key")):
        return GeminiServiceError(
            "Invalid Gemini API key. Please verify your GEMINI_API_KEY configuration.",
            code="INVALID_API_KEY",
        )
    if any(token in raw_msg for token in ("resource_exhausted", "quota", "rate limit", "429")):
        return GeminiServiceError(
            "Gemini API rate limit or quota exceeded. Please wait a moment and try again.",
            code="RATE_LIMIT",
        )
    if any(token in raw_msg for token in ("connection", "timeout", "timed out", "getaddrinfo", "dns", "network")):
        return GeminiServiceError(
            "Network error while contacting Google Gemini. Please check your connection and try again.",
            code="NETWORK_ERROR",
        )

    return GeminiServiceError(
        "Unable to generate content with Google Gemini right now. Please try again.",
        code="GEMINI_ERROR",
    )


def validate_email_inputs(
    *,
    recipient_name: str,
    recipient_designation: str,
    company: str,
    purpose: str,
    additional_context: str = "",
    category: str = "Job Application",
    tone: str = "Professional",
    length: str = "Standard",
    sender_name: str = "",
) -> dict[str, str]:
    """Validate and normalize Professional Email Generator inputs."""
    cleaned = {
        "recipient_name": recipient_name.strip()[:120],
        "recipient_designation": recipient_designation.strip()[:150],
        "company": company.strip()[:150],
        "purpose": purpose.strip()[:3000],
        "additional_context": additional_context.strip()[:1500],
        "category": category.strip(),
        "tone": tone.strip(),
        "length": length.strip(),
        "sender_name": sender_name.strip()[:120],
    }

    if not cleaned["recipient_name"]:
        raise ValueError("Please enter the recipient's name.")
    if not cleaned["recipient_designation"]:
        raise ValueError("Please enter the recipient's designation or role.")
    if not cleaned["company"]:
        raise ValueError("Please enter the company or organization name.")
    if not cleaned["purpose"] or len(cleaned["purpose"]) < 5:
        raise ValueError("Please describe the purpose of the email (at least 5 characters).")
    if cleaned["category"] not in EMAIL_CATEGORIES:
        raise ValueError("Please select a valid email category.")
    if cleaned["tone"] not in EMAIL_TONES:
        raise ValueError("Please select a valid tone option.")
    if cleaned["length"] not in EMAIL_LENGTHS:
        raise ValueError("Please select a valid email length option.")

    return cleaned


def validate_linkedin_inputs(
    *,
    recipient_name: str,
    recipient_designation: str,
    company: str,
    purpose: str,
    additional_context: str = "",
    category: str = "Connection Request",
    tone: str = "Professional",
    sender_name: str = "",
) -> dict[str, str]:
    """Validate and normalize LinkedIn Message Generator inputs."""
    cleaned = {
        "recipient_name": recipient_name.strip()[:120],
        "recipient_designation": recipient_designation.strip()[:150],
        "company": company.strip()[:150],
        "purpose": purpose.strip()[:2000],
        "additional_context": additional_context.strip()[:1000],
        "category": category.strip(),
        "tone": tone.strip(),
        "sender_name": sender_name.strip()[:120],
    }

    if not cleaned["recipient_name"]:
        raise ValueError("Please enter the recipient's name.")
    if not cleaned["recipient_designation"]:
        raise ValueError("Please enter the recipient's designation or role.")
    if not cleaned["company"]:
        raise ValueError("Please enter the organization name.")
    if not cleaned["purpose"] or len(cleaned["purpose"]) < 5:
        raise ValueError("Please describe the purpose of your LinkedIn message (at least 5 characters).")
    if cleaned["category"] not in LINKEDIN_CATEGORIES:
        raise ValueError("Please select a valid LinkedIn message category.")
    if cleaned["tone"] not in LINKEDIN_TONES:
        raise ValueError("Please select a valid tone option.")

    return cleaned


def _normalize_linkedin_text(text: str) -> str:
    """Normalize whitespace in a LinkedIn message so length measurement is unambiguous."""
    return re.sub(r"\s+", " ", text).strip()


def generate_email(
    *,
    recipient_name: str,
    recipient_designation: str,
    company: str,
    purpose: str,
    additional_context: str = "",
    category: str = "Job Application",
    tone: str = "Professional",
    length: str = "Standard",
    sender_name: str = "",
    is_regenerate: bool = False,
) -> dict[str, str]:
    """Generate a professional email subject and body using the official google-genai SDK."""
    validated = validate_email_inputs(
        recipient_name=recipient_name,
        recipient_designation=recipient_designation,
        company=company,
        purpose=purpose,
        additional_context=additional_context,
        category=category,
        tone=tone,
        length=length,
        sender_name=sender_name,
    )

    variation_nonce = uuid.uuid4().hex[:8] if is_regenerate else None
    prompt = build_email_prompt(**validated, variation_nonce=variation_nonce)

    email_schema = types.Schema(
        type=types.Type.OBJECT,
        properties={
            "subject": types.Schema(
                type=types.Type.STRING,
                description="Concise, professional email subject line.",
            ),
            "body": types.Schema(
                type=types.Type.STRING,
                description="Complete email body with greeting, paragraphs, and closing.",
            ),
        },
        required=["subject", "body"],
    )

    try:
        client = _create_client()
        model = get_configured_model()
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=BASE_SYSTEM_INSTRUCTION,
                response_mime_type="application/json",
                response_schema=email_schema,
                temperature=0.8 if is_regenerate else 0.55,
            ),
        )
    except Exception as exc:
        raise _map_gemini_error(exc) from exc

    parsed = _parse_json_response(response)
    subject = str(parsed.get("subject", "")).strip()
    body = str(parsed.get("body", "")).strip()

    if not subject or not body:
        raise GeminiServiceError(
            "Gemini returned an incomplete email draft. Please try regenerating.",
            code="INCOMPLETE_RESPONSE",
        )

    return {
        "generation_id": str(uuid.uuid4()),
        "subject": subject,
        "body": body,
        "category": validated["category"],
        "tone": validated["tone"],
        "length": validated["length"],
        "recipient_name": validated["recipient_name"],
        "company": validated["company"],
    }


def generate_linkedin_message(
    *,
    recipient_name: str,
    recipient_designation: str,
    company: str,
    purpose: str,
    additional_context: str = "",
    category: str = "Connection Request",
    tone: str = "Professional",
    sender_name: str = "",
    is_regenerate: bool = False,
) -> dict[str, Any]:
    """Generate a LinkedIn message strictly validated to <= 300 characters via Gemini."""
    validated = validate_linkedin_inputs(
        recipient_name=recipient_name,
        recipient_designation=recipient_designation,
        company=company,
        purpose=purpose,
        additional_context=additional_context,
        category=category,
        tone=tone,
        sender_name=sender_name,
    )

    variation_nonce = uuid.uuid4().hex[:8] if is_regenerate else None
    prompt = build_linkedin_prompt(**validated, variation_nonce=variation_nonce)

    linkedin_schema = types.Schema(
        type=types.Type.OBJECT,
        properties={
            "message": types.Schema(
                type=types.Type.STRING,
                description="Natural LinkedIn message strictly 300 characters or fewer.",
            ),
        },
        required=["message"],
    )

    try:
        client = _create_client()
        model = get_configured_model()
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=BASE_SYSTEM_INSTRUCTION,
                response_mime_type="application/json",
                response_schema=linkedin_schema,
                temperature=0.75 if is_regenerate else 0.5,
            ),
        )
    except Exception as exc:
        raise _map_gemini_error(exc) from exc

    parsed = _parse_json_response(response)
    message = _normalize_linkedin_text(str(parsed.get("message", "")))

    if not message:
        raise GeminiServiceError(
            "Gemini returned an empty LinkedIn message. Please try regenerating.",
            code="INCOMPLETE_RESPONSE",
        )

    retries_used = 0
    while len(message) > LINKEDIN_MAX_CHARS and retries_used < MAX_SHORTEN_RETRIES:
        retries_used += 1
        shorten_prompt = build_linkedin_shorten_prompt(
            draft=message,
            current_length=len(message),
            recipient_name=validated["recipient_name"],
            company=validated["company"],
            category=validated["category"],
            tone=validated["tone"],
            sender_name=validated["sender_name"],
            attempt=retries_used,
        )
        try:
            shorten_resp = client.models.generate_content(
                model=model,
                contents=shorten_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=BASE_SYSTEM_INSTRUCTION,
                    response_mime_type="application/json",
                    response_schema=linkedin_schema,
                    temperature=0.35,
                ),
            )
        except Exception as exc:
            raise _map_gemini_error(exc) from exc

        shorten_parsed = _parse_json_response(shorten_resp)
        candidate = _normalize_linkedin_text(str(shorten_parsed.get("message", "")))
        if candidate:
            message = candidate

    if len(message) > LINKEDIN_MAX_CHARS:
        raise GeminiServiceError(
            f"The generated message was {len(message)} characters and could not be condensed "
            f"within LinkedIn's strict {LINKEDIN_MAX_CHARS}-character limit after {MAX_SHORTEN_RETRIES} "
            "attempts. Please shorten your purpose details or try regenerating.",
            code="LENGTH_LIMIT_EXCEEDED",
        )

    return {
        "generation_id": str(uuid.uuid4()),
        "message": message,
        "character_count": len(message),
        "shorten_retries": retries_used,
        "category": validated["category"],
        "tone": validated["tone"],
        "recipient_name": validated["recipient_name"],
        "company": validated["company"],
    }
