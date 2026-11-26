"""Session generation history component for MAILMIND AI."""

from __future__ import annotations

import html

import streamlit as st

from utils.helpers import clear_history, navigate_to, render_copy_button


def render_history() -> None:
    """Render the session generation history view."""
    st.markdown(
        """
        <div class="mm-page-header">
          <div class="mm-eyebrow">✦ Session Archive</div>
          <h1 class="mm-page-title">Generation History</h1>
          <p class="mm-page-desc">
            Review, copy, and manage emails and LinkedIn messages generated during your current session.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    history = st.session_state.get("history", [])

    if not history:
        st.markdown(
            """
            <div class="mm-card" style="text-align: center; padding: 2.75rem 1.75rem;">
              <div class="mm-card-label">Session History Empty</div>
              <h3 style="margin: 0.25rem 0 0.5rem 0;">No Saved Generations Yet</h3>
              <p style="color: #77736D; font-size: 0.94rem; max-width: 480px; margin: 0 auto;">
                Generate an email and click <strong>Save to History</strong>, or generate a LinkedIn message
                to inspect and copy previous drafts here.
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
        nav1, nav2, _ = st.columns([1.2, 1.2, 2], gap="small")
        with nav1:
            st.button(
                "Go to Email Studio",
                key="hist_empty_email",
                type="primary",
                use_container_width=True,
                on_click=navigate_to,
                args=("Email Studio",),
            )
        with nav2:
            st.button(
                "Go to LinkedIn Studio",
                key="hist_empty_li",
                type="secondary",
                use_container_width=True,
                on_click=navigate_to,
                args=("LinkedIn Studio",),
            )
        return

    top_left, top_right = st.columns([2.4, 1], gap="medium")
    with top_left:
        selected_filter = st.radio(
            "Filter by generation type",
            options=["All", "Email", "LinkedIn Message"],
            horizontal=True,
            key="history_filter_type",
            label_visibility="collapsed",
        )
    with top_right:
        if st.button(
            "Clear History",
            key="history_clear_all",
            type="secondary",
            use_container_width=True,
        ):
            clear_history()
            st.toast("Session history cleared.")
            st.rerun()

    filtered = (
        history
        if selected_filter == "All"
        else [item for item in history if item.get("type") == selected_filter]
    )

    if not filtered:
        st.info(f"No {selected_filter} items in your current session history.")
        return

    st.caption(f"Showing {len(filtered)} of {len(history)} saved item(s) in this session.")

    for idx, entry in enumerate(filtered):
        entry_id = str(entry.get("id", idx))
        entry_type = str(entry.get("type", "Message"))
        category = str(entry.get("category", ""))
        tone = str(entry.get("tone", ""))
        subject = entry.get("subject")
        content = str(entry.get("content", ""))
        recipient = str(entry.get("recipient_name", ""))
        company = str(entry.get("company", ""))
        created_at = str(entry.get("created_at", ""))

        recipient_meta = f"To {recipient} · {company}" if recipient or company else ""
        subject_block = (
            f"""
            <div class="mm-subject-box" style="margin-top: 0.75rem; margin-bottom: 0.75rem;">
              <div class="mm-subject-label">Subject</div>
              <p class="mm-subject-text">{html.escape(str(subject))}</p>
            </div>
            """
            if subject
            else "<div style='height: 0.65rem;'></div>"
        )

        st.markdown(
            f"""
            <div class="mm-card" style="margin-bottom: 0.75rem;">
              <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px;">
                <div>
                  <span class="mm-pill">{html.escape(entry_type)}</span>
                  <span class="mm-pill mm-pill-gold">{html.escape(category)}</span>
                  <span class="mm-pill">{html.escape(tone)}</span>
                </div>
                <span style="font-size: 0.78rem; color: #77736D;">
                  {html.escape(recipient_meta)} &nbsp;·&nbsp; {html.escape(created_at)}
                </span>
              </div>
              {subject_block}
              <div class="mm-body-box">{html.escape(content)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        copy_payload = f"Subject: {subject}\n\n{content}" if subject else content
        copy_label = "Copy Complete Email" if subject else "Copy Message"

        c1, c2 = st.columns([1.2, 2.8], gap="small")
        with c1:
            render_copy_button(copy_payload, copy_label, key=f"hist_copy_{entry_id}_{idx}", primary=False)
        with c2:
            with st.expander("Selectable Copy View"):
                st.code(copy_payload, language=None)
