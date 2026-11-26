"""Professional Email Generator component for MAILMIND AI."""

from __future__ import annotations

import html

import streamlit as st

from utils.gemini import GeminiServiceError, generate_email
from utils.helpers import (
    add_history_entry,
    clear_email_workspace,
    record_generation_count,
    render_copy_button,
)
from utils.prompts import (
    EMAIL_CATEGORIES,
    EMAIL_LENGTHS,
    EMAIL_PURPOSE_PLACEHOLDERS,
    EMAIL_TONE_DESCRIPTIONS,
    EMAIL_TONES,
)


def _run_email_generation(*, is_regenerate: bool) -> None:
    """Validate form inputs and invoke Gemini to generate an email."""
    if is_regenerate and isinstance(st.session_state.get("last_email_inputs"), dict):
        params = dict(st.session_state["last_email_inputs"])
    else:
        params = {
            "recipient_name": st.session_state.get("email_recipient_name", ""),
            "recipient_designation": st.session_state.get("email_recipient_designation", ""),
            "company": st.session_state.get("email_company", ""),
            "sender_name": st.session_state.get("email_sender_name", ""),
            "category": st.session_state.get("email_category", EMAIL_CATEGORIES[0]),
            "tone": st.session_state.get("email_tone", "Professional"),
            "length": st.session_state.get("email_length", "Standard"),
            "purpose": st.session_state.get("email_purpose", ""),
            "additional_context": st.session_state.get("email_context", ""),
        }

    st.session_state["email_error"] = None
    try:
        with st.spinner("Composing your tailored professional email with Google Gemini..."):
            result = generate_email(**params, is_regenerate=is_regenerate)
        result["saved_to_history"] = False
        st.session_state["email_result"] = result
        st.session_state["last_email_inputs"] = params
        record_generation_count()
    except ValueError as exc:
        st.session_state["email_error"] = str(exc)
    except GeminiServiceError as exc:
        st.session_state["email_error"] = exc.message


def render_email_generator() -> None:
    """Render the Professional Email Generator studio."""
    st.markdown(
        """
        <div class="mm-page-header">
          <div class="mm-eyebrow">✦ Professional Email Studio</div>
          <h1 class="mm-page-title">Craft Polished Professional Emails</h1>
          <p class="mm-page-desc">
            Provide recipient details, intent, tone, and length to generate an authentic,
            ready-to-send email with a tailored subject line.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    form_col, output_col = st.columns([1.05, 0.95], gap="large")

    with form_col:
        with st.form("email_generator_form", clear_on_submit=False):
            st.markdown(
                "<h3 style='margin-top: 0; margin-bottom: 0.2rem;'>Email Brief</h3>"
                "<p style='font-size: 0.82rem; color: #77736D; margin-bottom: 1rem;'>"
                "Fields marked with * are required.</p>",
                unsafe_allow_html=True,
            )

            row1_a, row1_b = st.columns(2, gap="medium")
            with row1_a:
                st.text_input(
                    "Recipient Name *",
                    key="email_recipient_name",
                    placeholder="e.g., Ananya Mehta",
                )
            with row1_b:
                st.text_input(
                    "Recipient Designation *",
                    key="email_recipient_designation",
                    placeholder="e.g., Engineering Manager",
                )

            row2_a, row2_b = st.columns(2, gap="medium")
            with row2_a:
                st.text_input(
                    "Company or Organization *",
                    key="email_company",
                    placeholder="e.g., Horizon Systems",
                )
            with row2_b:
                st.text_input(
                    "Your Name (Optional sign-off)",
                    key="email_sender_name",
                    placeholder="e.g., Aarav Sharma",
                )

            st.selectbox(
                "Email Category *",
                options=EMAIL_CATEGORIES,
                key="email_category",
            )

            row3_a, row3_b = st.columns(2, gap="medium")
            with row3_a:
                selected_tone = st.selectbox(
                    "Tone *",
                    options=EMAIL_TONES,
                    key="email_tone",
                    help="Controls voice and formality.",
                )
            with row3_b:
                st.selectbox(
                    "Length *",
                    options=EMAIL_LENGTHS,
                    key="email_length",
                )

            tone_hint = EMAIL_TONE_DESCRIPTIONS.get(selected_tone, "")
            if tone_hint:
                st.caption(f"Tone guide: {tone_hint}")

            active_category = st.session_state.get("email_category", EMAIL_CATEGORIES[0])
            purpose_placeholder = EMAIL_PURPOSE_PLACEHOLDERS.get(
                active_category,
                "Describe the core goal, key points, dates, or role details you want included...",
            )
            st.text_area(
                "Purpose of Email *",
                key="email_purpose",
                height=125,
                placeholder=purpose_placeholder,
            )

            st.text_area(
                "Additional Context (Optional)",
                key="email_context",
                height=85,
                placeholder="e.g., Job ID, interview date, portfolio link, attached resume, or specific availability",
            )

            generate_clicked = st.form_submit_button(
                "Generate Email",
                type="primary",
                use_container_width=True,
            )

        if generate_clicked:
            _run_email_generation(is_regenerate=False)

    with output_col:
        error_msg = st.session_state.get("email_error")
        result = st.session_state.get("email_result")

        if error_msg:
            st.error(error_msg)

        if not result:
            st.markdown(
                """
                <div class="mm-output-panel" style="min-height: 430px; display: flex; flex-direction: column; justify-content: center; text-align: center; padding: 2.5rem 1.75rem;">
                  <div class="mm-card-label">Editorial Output Canvas</div>
                  <h3 style="margin: 0.25rem 0 0.6rem 0;">Your Generated Email Will Appear Here</h3>
                  <p style="color: #77736D; font-size: 0.92rem; line-height: 1.6; max-width: 380px; margin: 0 auto;">
                    Complete the brief on the left and click <strong>Generate Email</strong> to receive a tailored
                    subject line and structured correspondence from Google Gemini.
                  </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            return

        gen_id = result["generation_id"]
        subject = result["subject"]
        body = result["body"]
        complete_email = f"Subject: {subject}\n\n{body}"
        is_saved = bool(result.get("saved_to_history", False))

        st.markdown(
            f"""
            <div class="mm-output-panel">
              <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 0.9rem;">
                <div>
                  <span class="mm-pill">{html.escape(result['category'])}</span>
                  <span class="mm-pill mm-pill-gold">{html.escape(result['tone'])} · {html.escape(result['length'])}</span>
                </div>
                <span style="font-size: 0.78rem; color: #77736D;">
                  To {html.escape(result['recipient_name'])} · {html.escape(result['company'])}
                </span>
              </div>
              <div class="mm-subject-box">
                <div class="mm-subject-label">Subject Line</div>
                <p class="mm-subject-text">{html.escape(subject)}</p>
              </div>
              <div class="mm-body-box">{html.escape(body)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)

        # Copy Actions
        copy_col1, copy_col2 = st.columns(2, gap="small")
        with copy_col1:
            render_copy_button(subject, "Copy Subject", key=f"email_subj_{gen_id}", primary=False)
        with copy_col2:
            render_copy_button(complete_email, "Copy Complete Email", key=f"email_full_{gen_id}", primary=True)

        # Workflow Actions: Regenerate, Save to History, Clear Form
        act_col1, act_col2, act_col3 = st.columns(3, gap="small")
        with act_col1:
            if st.button(
                "Regenerate",
                key=f"email_regen_{gen_id}",
                type="secondary",
                use_container_width=True,
            ):
                _run_email_generation(is_regenerate=True)
                st.rerun()

        with act_col2:
            save_label = "Saved to History ✓" if is_saved else "Save to History"
            if st.button(
                save_label,
                key=f"email_save_{gen_id}",
                type="secondary",
                disabled=is_saved,
                use_container_width=True,
            ):
                added = add_history_entry(
                    generation_id=gen_id,
                    generation_type="Email",
                    category=result["category"],
                    tone=result["tone"],
                    subject=subject,
                    content=body,
                    recipient_name=result["recipient_name"],
                    company=result["company"],
                )
                st.session_state["email_result"]["saved_to_history"] = True
                if added:
                    st.toast("Email saved to session history!")
                st.rerun()

        with act_col3:
            st.button(
                "Clear Form",
                key=f"email_clear_{gen_id}",
                type="secondary",
                use_container_width=True,
                on_click=clear_email_workspace,
            )

        with st.expander("Selectable Copy View (Manual Backup)"):
            st.caption("Use the copy icon in the top-right corner of the box below if your browser restricts clipboard buttons.")
            st.code(complete_email, language=None)
