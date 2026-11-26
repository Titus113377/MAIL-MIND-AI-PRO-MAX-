"""Session state helpers, clipboard utilities, and Light Royal Editorial CSS for MAILMIND AI."""

from __future__ import annotations

import json
import uuid
from datetime import datetime
from typing import Any

import streamlit as st
import streamlit.components.v1 as components

NAV_PAGES: tuple[str, ...] = (
    "Dashboard",
    "Email Studio",
    "LinkedIn Studio",
    "History",
)


def init_session_state() -> None:
    """Initialize all Streamlit session state keys safely across reruns."""
    defaults: dict[str, Any] = {
        "current_page": "Dashboard",
        "history": [],
        "total_generated": 0,
        "email_result": None,
        "email_error": None,
        "linkedin_result": None,
        "linkedin_error": None,
        "last_email_inputs": None,
        "last_linkedin_inputs": None,
        # Email form fields
        "email_recipient_name": "",
        "email_recipient_designation": "",
        "email_company": "",
        "email_sender_name": "",
        "email_category": "Job Application",
        "email_tone": "Professional",
        "email_length": "Standard",
        "email_purpose": "",
        "email_context": "",
        # LinkedIn form fields
        "li_recipient_name": "",
        "li_recipient_designation": "",
        "li_company": "",
        "li_sender_name": "",
        "li_category": "Connection Request",
        "li_tone": "Professional",
        "li_purpose": "",
        "li_context": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def navigate_to(page: str) -> None:
    """Navigate to a valid page in the application."""
    if page in NAV_PAGES:
        st.session_state["current_page"] = page


def record_generation_count() -> None:
    """Increment the current session generation counter after a genuine API generation."""
    st.session_state["total_generated"] = int(st.session_state.get("total_generated", 0)) + 1


def add_history_entry(
    *,
    generation_id: str | None = None,
    generation_type: str,
    category: str,
    tone: str,
    content: str,
    subject: str | None = None,
    recipient_name: str = "",
    company: str = "",
) -> bool:
    """Add a generated communication item to session history.

    Returns True if inserted, False if an entry with the same generation_id already exists.
    """
    entry_id = generation_id or str(uuid.uuid4())
    history: list[dict[str, Any]] = st.session_state.get("history", [])
    if any(item.get("id") == entry_id for item in history):
        return False

    timestamp = datetime.now().strftime("%b %d, %Y · %I:%M %p")
    entry = {
        "id": entry_id,
        "type": generation_type,
        "category": category,
        "tone": tone,
        "subject": subject,
        "content": content,
        "recipient_name": recipient_name,
        "company": company,
        "created_at": timestamp,
    }
    st.session_state["history"] = [entry, *history]
    return True


def clear_history() -> None:
    """Clear all saved items in session generation history."""
    st.session_state["history"] = []
    if isinstance(st.session_state.get("email_result"), dict):
        st.session_state["email_result"]["saved_to_history"] = False


def clear_email_workspace() -> None:
    """Reset Email Studio inputs and output while preserving session history."""
    st.session_state["email_recipient_name"] = ""
    st.session_state["email_recipient_designation"] = ""
    st.session_state["email_company"] = ""
    st.session_state["email_sender_name"] = ""
    st.session_state["email_category"] = "Job Application"
    st.session_state["email_tone"] = "Professional"
    st.session_state["email_length"] = "Standard"
    st.session_state["email_purpose"] = ""
    st.session_state["email_context"] = ""
    st.session_state["email_result"] = None
    st.session_state["email_error"] = None
    st.session_state["last_email_inputs"] = None


def clear_linkedin_workspace() -> None:
    """Reset LinkedIn Studio inputs and output while preserving session history."""
    st.session_state["li_recipient_name"] = ""
    st.session_state["li_recipient_designation"] = ""
    st.session_state["li_company"] = ""
    st.session_state["li_sender_name"] = ""
    st.session_state["li_category"] = "Connection Request"
    st.session_state["li_tone"] = "Professional"
    st.session_state["li_purpose"] = ""
    st.session_state["li_context"] = ""
    st.session_state["linkedin_result"] = None
    st.session_state["linkedin_error"] = None
    st.session_state["last_linkedin_inputs"] = None


def render_copy_button(text: str, label: str, key: str, primary: bool = False) -> None:
    """Render a Light Royal Editorial HTML clipboard button inside an isolated component.

    Uses navigator.clipboard.writeText on direct user click with a textarea execCommand
    fallback, plus a graceful message if browser iframe policies block clipboard access.
    """
    payload_js = json.dumps(text)
    label_js = json.dumps(label)
    btn_id = f"copy-btn-{key}"

    if primary:
        bg = "#233B68"
        bg_hover = "#17294A"
        fg = "#FFFFFF"
        border = "#233B68"
    else:
        bg = "#FFFFFF"
        bg_hover = "#F8F5EF"
        fg = "#233B68"
        border = "#D6B879"

    html_markup = f"""
    <!DOCTYPE html>
    <html>
      <head>
        <meta charset="utf-8" />
        <style>
          html, body {{
            margin: 0;
            padding: 0;
            background: transparent;
            font-family: -apple-system, BlinkMacSystemFont, "Plus Jakarta Sans", "Segoe UI", sans-serif;
          }}
          .mm-copy-btn {{
            width: 100%;
            height: 40px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            padding: 0 14px;
            border-radius: 10px;
            border: 1px solid {border};
            background: {bg};
            color: {fg};
            font-size: 13.5px;
            font-weight: 600;
            letter-spacing: 0.01em;
            cursor: pointer;
            transition: background-color 0.18s ease, border-color 0.18s ease, transform 0.12s ease;
            box-sizing: border-box;
          }}
          .mm-copy-btn:hover {{
            background: {bg_hover};
          }}
          .mm-copy-btn:active {{
            transform: scale(0.99);
          }}
          .mm-copy-btn.copied {{
            background: #17294A;
            color: #F8F5EF;
            border-color: #D6B879;
          }}
        </style>
      </head>
      <body>
        <button id="{btn_id}" class="mm-copy-btn" type="button">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor"
               stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect>
            <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
          </svg>
          <span>{label}</span>
        </button>
        <script>
          (function() {{
            const textToCopy = {payload_js};
            const defaultLabel = {label_js};
            const btn = document.getElementById("{btn_id}");
            const span = btn.querySelector("span");

            function fallbackCopy(str) {{
              const area = document.createElement("textarea");
              area.value = str;
              area.setAttribute("readonly", "");
              area.style.position = "fixed";
              area.style.opacity = "0";
              document.body.appendChild(area);
              area.focus();
              area.select();
              let ok = false;
              try {{
                ok = document.execCommand("copy");
              }} catch (e) {{
                ok = false;
              }}
              document.body.removeChild(area);
              return ok;
            }}

            btn.addEventListener("click", async function() {{
              let copied = false;
              try {{
                if (navigator.clipboard && window.isSecureContext) {{
                  await navigator.clipboard.writeText(textToCopy);
                  copied = true;
                }} else {{
                  copied = fallbackCopy(textToCopy);
                }}
              }} catch (err) {{
                copied = fallbackCopy(textToCopy);
              }}

              if (copied) {{
                btn.classList.add("copied");
                span.textContent = "Copied to Clipboard ✓";
                setTimeout(() => {{
                  btn.classList.remove("copied");
                  span.textContent = defaultLabel;
                }}, 2200);
              }} else {{
                span.textContent = "Use Selectable Box Below";
                setTimeout(() => {{
                  span.textContent = defaultLabel;
                }}, 2600);
              }}
            }});
          }})();
        </script>
      </body>
    </html>
    """
    components.html(html_markup, height=44)


def inject_custom_css() -> None:
    """Inject the Light Royal Editorial CSS theme into Streamlit."""
    st.markdown(
        """
        <style>
          @import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&family=JetBrains+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

          :root {
            --mm-ivory: #F8F5EF;
            --mm-white: #FFFFFF;
            --mm-royal: #233B68;
            --mm-deep-royal: #17294A;
            --mm-champagne: #D6B879;
            --mm-muted-gold: #A99568;
            --mm-beige: #EDE5D8;
            --mm-text: #252833;
            --mm-muted-text: #77736D;
            --mm-border: #E8E0D4;
          }

          /* Global App Canvas */
          .stApp {
            background-color: var(--mm-ivory) !important;
            color: var(--mm-text) !important;
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
          }

          header[data-testid="stHeader"] {
            background-color: rgba(248, 245, 239, 0.92) !important;
            border-bottom: 1px solid var(--mm-border);
          }

          .block-container {
            max-width: 1180px !important;
            padding-top: 2rem !important;
            padding-bottom: 3.5rem !important;
          }

          /* Sidebar Styling */
          section[data-testid="stSidebar"] {
            background-color: #FFFFFF !important;
            border-right: 1px solid var(--mm-border) !important;
          }

          section[data-testid="stSidebar"] .block-container {
            padding-top: 1.5rem !important;
          }

          /* Typography */
          h1, h2, h3, .mm-serif {
            font-family: 'Cormorant Garamond', Georgia, 'Times New Roman', serif !important;
            color: var(--mm-deep-royal) !important;
            letter-spacing: -0.01em;
          }

          p, li, label, span, div {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
          }

          .mm-mono {
            font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace !important;
          }

          /* Editorial Eyebrow & Tagline */
          .mm-eyebrow {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.16em;
            text-transform: uppercase;
            color: var(--mm-muted-gold);
            background: rgba(214, 184, 121, 0.14);
            border: 1px solid rgba(214, 184, 121, 0.45);
            padding: 5px 12px;
            border-radius: 999px;
            margin-bottom: 0.9rem;
          }

          /* Hero Section */
          .mm-hero-card {
            background: linear-gradient(145deg, #FFFFFF 0%, #FDFBF7 100%);
            border: 1px solid var(--mm-border);
            border-top: 3px solid var(--mm-champagne);
            border-radius: 20px;
            padding: 2.5rem 2.4rem 2.2rem 2.4rem;
            box-shadow: 0 12px 34px -18px rgba(23, 41, 74, 0.14);
            margin-bottom: 1.5rem;
          }

          .mm-hero-title {
            font-family: 'Cormorant Garamond', Georgia, serif !important;
            font-size: clamp(2.35rem, 4.4vw, 3.35rem) !important;
            font-weight: 700 !important;
            line-height: 1.06 !important;
            color: var(--mm-deep-royal) !important;
            margin: 0 0 0.55rem 0 !important;
            letter-spacing: 0.01em;
          }

          .mm-hero-tagline {
            font-family: 'Cormorant Garamond', Georgia, serif !important;
            font-style: italic;
            font-size: 1.45rem !important;
            font-weight: 500;
            color: var(--mm-royal) !important;
            margin: 0 0 0.75rem 0;
          }

          .mm-hero-subtitle {
            font-size: 1.02rem;
            line-height: 1.65;
            color: var(--mm-muted-text);
            max-width: 640px;
            margin: 0;
          }

          /* Luxury Studio & Surface Cards */
          .mm-card {
            background-color: var(--mm-white);
            border: 1px solid var(--mm-border);
            border-radius: 16px;
            padding: 1.5rem 1.6rem;
            box-shadow: 0 8px 24px -16px rgba(23, 41, 74, 0.12);
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
          }

          .mm-card:hover {
            border-color: var(--mm-champagne);
            box-shadow: 0 14px 30px -16px rgba(35, 59, 104, 0.16);
          }

          .mm-studio-card {
            background: #FFFFFF;
            border: 1px solid var(--mm-border);
            border-radius: 18px;
            padding: 1.65rem 1.75rem;
            min-height: 215px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: 0 10px 28px -18px rgba(23, 41, 74, 0.14);
            transition: border-color 0.2s ease, box-shadow 0.2s ease;
          }

          .mm-studio-card:hover {
            border-color: var(--mm-champagne);
            box-shadow: 0 14px 32px -16px rgba(23, 41, 74, 0.18);
          }

          .mm-card-label {
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.14em;
            text-transform: uppercase;
            color: var(--mm-muted-gold);
            margin-bottom: 0.45rem;
          }

          .mm-card-heading {
            font-family: 'Cormorant Garamond', Georgia, serif !important;
            font-size: 1.65rem !important;
            font-weight: 700 !important;
            color: var(--mm-deep-royal) !important;
            margin: 0 0 0.6rem 0 !important;
          }

          .mm-card-copy {
            font-size: 0.94rem;
            line-height: 1.6;
            color: var(--mm-muted-text);
            margin: 0 0 1rem 0;
          }

          /* Stat Card */
          .mm-stat-box {
            background: var(--mm-white);
            border: 1px solid var(--mm-border);
            border-left: 4px solid var(--mm-royal);
            border-radius: 14px;
            padding: 1.15rem 1.35rem;
          }

          .mm-stat-value {
            font-family: 'Cormorant Garamond', Georgia, serif !important;
            font-size: 2.15rem;
            font-weight: 700;
            color: var(--mm-deep-royal);
            line-height: 1.05;
          }

          .mm-stat-label {
            font-size: 0.82rem;
            font-weight: 600;
            color: var(--mm-muted-text);
            margin-top: 0.25rem;
          }

          /* Output Display Containers */
          .mm-output-panel {
            background: #FFFFFF;
            border: 1px solid var(--mm-border);
            border-radius: 16px;
            padding: 1.4rem 1.55rem;
            box-shadow: 0 8px 24px -16px rgba(23, 41, 74, 0.12);
          }

          .mm-subject-box {
            background: var(--mm-ivory);
            border: 1px solid var(--mm-border);
            border-left: 3px solid var(--mm-champagne);
            border-radius: 12px;
            padding: 0.9rem 1.1rem;
            margin-bottom: 1rem;
          }

          .mm-subject-label {
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            color: var(--mm-muted-gold);
            margin-bottom: 0.3rem;
          }

          .mm-subject-text {
            font-size: 1rem;
            font-weight: 600;
            color: var(--mm-deep-royal);
            margin: 0;
          }

          .mm-body-box {
            background: #FCFBF8;
            border: 1px solid var(--mm-border);
            border-radius: 12px;
            padding: 1.2rem 1.25rem;
            font-size: 0.95rem;
            line-height: 1.72;
            color: var(--mm-text);
            white-space: pre-wrap;
            word-break: break-word;
          }

          /* LinkedIn Character Meter */
          .mm-meter-wrap {
            background: var(--mm-ivory);
            border: 1px solid var(--mm-border);
            border-radius: 12px;
            padding: 0.9rem 1.1rem;
            margin-top: 1rem;
          }

          .mm-meter-bar-bg {
            width: 100%;
            height: 7px;
            background: var(--mm-beige);
            border-radius: 999px;
            overflow: hidden;
            margin-top: 0.45rem;
          }

          .mm-meter-bar-fill {
            height: 100%;
            border-radius: 999px;
            transition: width 0.25s ease;
          }

          /* Page Header */
          .mm-page-header {
            border-bottom: 1px solid var(--mm-border);
            padding-bottom: 1rem;
            margin-bottom: 1.5rem;
          }

          .mm-page-title {
            font-family: 'Cormorant Garamond', Georgia, serif !important;
            font-size: 2.15rem !important;
            font-weight: 700 !important;
            color: var(--mm-deep-royal) !important;
            margin: 0 !important;
          }

          .mm-page-desc {
            font-size: 0.94rem;
            color: var(--mm-muted-text);
            margin: 0.35rem 0 0 0;
          }

          /* Badge */
          .mm-pill {
            display: inline-block;
            font-size: 0.74rem;
            font-weight: 600;
            padding: 3px 10px;
            border-radius: 999px;
            background: var(--mm-beige);
            color: var(--mm-deep-royal);
            border: 1px solid var(--mm-border);
            margin-right: 6px;
          }

          .mm-pill-gold {
            background: rgba(214, 184, 121, 0.18);
            border-color: rgba(214, 184, 121, 0.55);
            color: #6B572B;
          }

          /* Streamlit Form & Widget Refinements */
          div[data-testid="stForm"] {
            background-color: var(--mm-white) !important;
            border: 1px solid var(--mm-border) !important;
            border-radius: 16px !important;
            padding: 1.35rem 1.45rem !important;
            box-shadow: 0 8px 24px -18px rgba(23, 41, 74, 0.12) !important;
          }

          .stTextInput > div > div > input,
          .stTextArea > div > div > textarea,
          .stSelectbox > div > div {
            background-color: #FFFFFF !important;
            border: 1px solid var(--mm-border) !important;
            border-radius: 10px !important;
            color: var(--mm-text) !important;
          }

          .stTextInput > div > div > input:focus,
          .stTextArea > div > div > textarea:focus {
            border-color: var(--mm-royal) !important;
            box-shadow: 0 0 0 2px rgba(35, 59, 104, 0.14) !important;
          }

          /* Primary & Secondary Streamlit Buttons */
          .stButton > button[kind="primary"],
          div[data-testid="stFormSubmitButton"] > button[kind="primary"],
          div[data-testid="stFormSubmitButton"] > button {
            background-color: var(--mm-royal) !important;
            color: #FFFFFF !important;
            border: 1px solid var(--mm-royal) !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
            padding: 0.55rem 1.15rem !important;
            transition: background-color 0.18s ease, border-color 0.18s ease !important;
          }

          .stButton > button[kind="primary"]:hover,
          div[data-testid="stFormSubmitButton"] > button:hover {
            background-color: var(--mm-deep-royal) !important;
            border-color: var(--mm-deep-royal) !important;
            color: #FFFFFF !important;
          }

          .stButton > button[kind="secondary"] {
            background-color: #FFFFFF !important;
            color: var(--mm-royal) !important;
            border: 1px solid var(--mm-border) !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
            padding: 0.5rem 1rem !important;
            transition: background-color 0.18s ease, border-color 0.18s ease !important;
          }

          .stButton > button[kind="secondary"]:hover {
            background-color: var(--mm-ivory) !important;
            border-color: var(--mm-champagne) !important;
            color: var(--mm-deep-royal) !important;
          }

          /* Responsive spacing */
          @media (max-width: 768px) {
            .mm-hero-card {
              padding: 1.5rem 1.25rem !important;
            }
            .mm-studio-card {
              min-height: auto;
            }
          }
        </style>
        """,
        unsafe_allow_html=True,
    )
