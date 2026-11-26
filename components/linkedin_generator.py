"""LinkedIn Message Generator component with strict 300-character enforcement."""

from __future__ import annotations

import html

import streamlit as st

from utils.gemini import GeminiServiceError, generate_linkedin_message
from utils.helpers import (
    add_history_entry,
    clear_linkedin_workspace,
    record_generation_count,
    render_copy_button,
)
from utils.prompts import (
    LINKEDIN_CATEGORIES,
    LINKEDIN_MAX_CHARS,
    LINKEDIN_PURPOSE_PLACEHOLDERS,
    LINKEDIN_TONES,
)


def _run_linkedin_generation(*, is_regenerate: bool) -> None:
    """Validate inputs, generate a LinkedIn message <= 300 chars, and record history."""
    if is_regenerate and isinstance(st.session_state.get("last_linkedin_inputs"), dict):
        params = dict(st.session_state["last_linkedin_inputs"])
    else:
        params = {
            "recipient_name": st.session_state.get("li_recipient_name", ""),
            "recipient_designation": st.session_state.get("li_recipient_designation", ""),
            "company": st.session_state.get("li_company", ""),
            "sender_name": st.session_state.get("li_sender_name", ""),
            "category": st.session_state.get("li_category", LINKEDIN_CATEGORIES[0]),
            "tone": st.session_state.get("li_tone", "Professional"),
            "purpose": st.session_state.get("li_purpose", ""),
            "additional_context": st.session_state.get("li_context", ""),
        }

    st.session_state["linkedin_error"] = None
    try:
        with st.spinner("Crafting a concise LinkedIn message (strictly ≤ 300 characters)..."):
            result = generate_linkedin_message(**params, is_regenerate=is_regenerate)

        # Final defensive check before rendering
        if len(result.get("message", "")) > LINKEDIN_MAX_CHARS:
            raise GeminiServiceError(
                "Generated message exceeded the strict 300-character limit and was blocked.",
                code="LENGTH_LIMIT_EXCEEDED",
            )

        st.session_state["linkedin_result"] = result
        st.session_state["last_linkedin_inputs"] = params
        record_generation_count()
        add_history_entry(
            generation_id=result["generation_id"],
            generation_type="LinkedIn Message",
            category=result["category"],
            tone=result["tone"],
            subject=None,
            content=result["message"],
            recipient_name=result["recipient_name"],
            company=result["company"],
        )
    except ValueError as exc:
        st.session_state["linkedin_error"] = str(exc)
    except GeminiServiceError as exc:
        st.session_state["linkedin_error"] = exc.message


def render_linkedin_generator() -> None:
    """Render the LinkedIn Message Generator studio."""
    st.markdown(
        f"""
        <div class="mm-page-header">
          <div class="mm-eyebrow">✦ LinkedIn Message Studio · Max {LINKEDIN_MAX_CHARS} Characters</div>
          <h1 class="mm-page-title">Concise, High-Impact LinkedIn Outreach</h1>
          <p class="mm-page-desc">
            Every generated message is strictly validated in Python to stay within LinkedIn's
            {LINKEDIN_MAX_CHARS}-character limit, automatically asking Gemini to condense if needed.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    form_col, output_col = st.columns([1.05, 0.95], gap="large")

    with form_col:
        with st.form("linkedin_generator_form", clear_on_submit=False):
            st.markdown(
                "<h3 style='margin-top: 0; margin-bottom: 0.2rem;'>Outreach Brief</h3>"
                "<p style='font-size: 0.82rem; color: #77736D; margin-bottom: 1rem;'>"
                "Fields marked with * are required.</p>",
                unsafe_allow_html=True,
            )

            row1_a, row1_b = st.columns(2, gap="medium")
            with row1_a:
                st.text_input(
                    "Recipient Name *",
                    key="li_recipient_name",
                    placeholder="e.g., Vikram Nair",
                )
            with row1_b:
                st.text_input(
                    "Recipient Designation *",
                    key="li_recipient_designation",
                    placeholder="e.g., Senior Recruiter",
                )

            row2_a, row2_b = st.columns(2, gap="medium")
            with row2_a:
                st.text_input(
                    "Organization *",
                    key="li_company",
                    placeholder="e.g., Crestline AI",
                )
            with row2_b:
                st.text_input(
                    "Your Name (Optional sign-off)",
                    key="li_sender_name",
                    placeholder="e.g., Priya Nair",
                )

            row3_a, row3_b = st.columns(2, gap="medium")
            with row3_a:
                st.selectbox(
                    "Category *",
                    options=LINKEDIN_CATEGORIES,
                    key="li_category",
                )
            with row3_b:
                st.selectbox(
                    "Tone *",
                    options=LINKEDIN_TONES,
                    key="li_tone",
                )

            active_category = st.session_state.get("li_category", LINKEDIN_CATEGORIES[0])
            purpose_placeholder = LINKEDIN_PURPOSE_PLACEHOLDERS.get(
                active_category,
                "Describe the core goal of your LinkedIn message...",
            )
            st.text_area(
                "Purpose *",
                key="li_purpose",
                height=115,
                placeholder=purpose_placeholder,
            )

            st.text_area(
                "Additional Context (Optional)",
                key="li_context",
                height=80,
                placeholder="e.g., Shared university alumni network, event you both attended, or job ID",
            )

            generate_clicked = st.form_submit_button(
                "Generate LinkedIn Message",
                type="primary",
                use_container_width=True,
            )

        if generate_clicked:
            _run_linkedin_generation(is_regenerate=False)

    with output_col:
        error_msg = st.session_state.get("linkedin_error")
        result = st.session_state.get("linkedin_result")

        if error_msg:
            st.error(error_msg)

        if not result:
            st.markdown(
                f"""
                <div class="mm-output-panel" style="min-height: 400px; display: flex; flex-direction: column; justify-content: center; text-align: center; padding: 2.5rem 1.75rem;">
                  <div class="mm-card-label">Maximum {LINKEDIN_MAX_CHARS}-Character Guarantee</div>
                  <h3 style="margin: 0.25rem 0 0.6rem 0;">Your LinkedIn Note Will Appear Here</h3>
                  <p style="color: #77736D; font-size: 0.92rem; line-height: 1.6; max-width: 380px; margin: 0 auto;">
                    Fill in your outreach brief and click <strong>Generate LinkedIn Message</strong>.
                    A live character counter and strict {LINKEDIN_MAX_CHARS}-character verification badge
                    will accompany your draft.
                  </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            return

        gen_id = result["generation_id"]
        message = result["message"]
        char_count = len(message)
        pct = min(100, round((char_count / LINKEDIN_MAX_CHARS) * 100))
        remaining = LINKEDIN_MAX_CHARS - char_count
        bar_color = "#233B68" if char_count <= 270 else "#A99568"
        retries = int(result.get("shorten_retries", 0))
        retry_note = (
            f" · Auto-condensed in {retries} pass{'es' if retries > 1 else ''}"
            if retries > 0
            else ""
        )

        st.markdown(
            f"""
            <div class="mm-output-panel">
              <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 0.9rem;">
                <div>
                  <span class="mm-pill">{html.escape(result['category'])}</span>
                  <span class="mm-pill mm-pill-gold">Max {LINKEDIN_MAX_CHARS} Chars ✓</span>
                </div>
                <span style="font-size: 0.78rem; color: #77736D;">
                  To {html.escape(result['recipient_name'])} · {html.escape(result['company'])}
                </span>
              </div>

              <div class="mm-body-box" style="font-size: 0.98rem;">{html.escape(message)}</div>

              <div class="mm-meter-wrap">
                <div style="display: flex; justify-content: space-between; align-items: center; gap: 8px;">
                  <span style="font-size: 0.8rem; font-weight: 600; color: #252833;">
                    Strict {LINKEDIN_MAX_CHARS}-Character Limit{retry_note}
                  </span>
                  <span class="mm-mono" style="font-size: 0.84rem; font-weight: 600; color: #233B68;">
                    {char_count} / {LINKEDIN_MAX_CHARS} characters ({remaining} left)
                  </span>
                </div>
                <div class="mm-meter-bar-bg">
                  <div class="mm-meter-bar-fill" style="width: {pct}%; background-color: {bar_color};"></div>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)

        btn_col1, btn_col2, btn_col3 = st.columns([1.2, 1, 0.9], gap="small")
        with btn_col1:
            render_copy_button(message, "Copy Message", key=f"li_copy_{gen_id}", primary=True)
        with btn_col2:
            if st.button(
                "Regenerate",
                key=f"li_regen_{gen_id}",
                type="secondary",
                use_container_width=True,
            ):
                _run_linkedin_generation(is_regenerate=True)
                st.rerun()
        with btn_col3:
            st.button(
                "Clear",
                key=f"li_clear_{gen_id}",
                type="secondary",
                use_container_width=True,
                on_click=clear_linkedin_workspace,
            )

        with st.expander("Selectable Copy View (Manual Backup)"):
            st.caption("Use the copy icon in the top-right corner of the box below if needed.")
            st.code(message, language=None)
