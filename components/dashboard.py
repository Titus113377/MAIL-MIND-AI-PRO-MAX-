"""Landing dashboard component for MAILMIND AI."""

from __future__ import annotations

import html

import streamlit as st

from utils.gemini import has_configured_api_key
from utils.helpers import navigate_to


def render_dashboard() -> None:
    """Render the Light Royal Editorial landing dashboard."""
    api_ready = has_configured_api_key()
    history = st.session_state.get("history", [])
    total_generated = int(st.session_state.get("total_generated", 0))

    # Hero Section
    st.markdown(
        """
        <section class="mm-hero-card">
          <div class="mm-eyebrow">
            <span>✦</span>
            <span>Royal Editorial Communication Studio</span>
          </div>
          <h1 class="mm-hero-title">MAILMIND AI</h1>
          <p class="mm-hero-tagline">"The art of professional communication."</p>
          <p class="mm-hero-subtitle">
            Turn your thoughts into powerful professional conversations. Craft tailored
            career emails and crisp 300-character LinkedIn outreach powered by Google Gemini.
          </p>
        </section>
        """,
        unsafe_allow_html=True,
    )

    cta_col1, cta_col2, _ = st.columns([1.1, 1.1, 2.2], gap="small")
    with cta_col1:
        st.button(
            "Start Creating →",
            key="hero_start_creating",
            type="primary",
            use_container_width=True,
            on_click=navigate_to,
            args=("Email Studio",),
        )
    with cta_col2:
        st.button(
            "Open LinkedIn Studio",
            key="hero_open_linkedin",
            type="secondary",
            use_container_width=True,
            on_click=navigate_to,
            args=("LinkedIn Studio",),
        )

    st.markdown("<div style='height: 1.25rem;'></div>", unsafe_allow_html=True)

    # Two Feature Studio Cards
    card_col1, card_col2 = st.columns(2, gap="large")
    with card_col1:
        st.markdown(
            """
            <div class="mm-studio-card">
              <div>
                <div class="mm-card-label">Card 01 · Long-Form Correspondence</div>
                <h2 class="mm-card-heading">Professional Email Studio</h2>
                <p class="mm-card-copy">
                  Craft polished, persuasive and professional emails for every opportunity.
                  Choose from 11 career and academic categories, 5 refined tones, and 3 length presets.
                </p>
              </div>
              <div>
                <span class="mm-pill">Subject + Full Body</span>
                <span class="mm-pill mm-pill-gold">5 Tones · 3 Lengths</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("<div style='height: 0.65rem;'></div>", unsafe_allow_html=True)
        st.button(
            "Launch Professional Email Studio",
            key="card_email_studio",
            type="primary",
            use_container_width=True,
            on_click=navigate_to,
            args=("Email Studio",),
        )

    with card_col2:
        st.markdown(
            """
            <div class="mm-studio-card">
              <div>
                <div class="mm-card-label">Card 02 · Concise Networking</div>
                <h2 class="mm-card-heading">LinkedIn Message Studio</h2>
                <p class="mm-card-copy">
                  Build meaningful professional connections with concise, impactful messages.
                  Strictly validated in Python to stay within LinkedIn's 300-character limit.
                </p>
              </div>
              <div>
                <span class="mm-pill">Strict ≤ 300 Chars</span>
                <span class="mm-pill mm-pill-gold">Live Counter + Auto-Shorten</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("<div style='height: 0.65rem;'></div>", unsafe_allow_html=True)
        st.button(
            "Launch LinkedIn Message Studio",
            key="card_linkedin_studio",
            type="primary",
            use_container_width=True,
            on_click=navigate_to,
            args=("LinkedIn Studio",),
        )

    st.markdown("<div style='height: 1.75rem;'></div>", unsafe_allow_html=True)

    # Session Metrics (Real session data only)
    st.markdown(
        "<h3 style='margin-bottom: 0.75rem;'>Current Session Overview</h3>",
        unsafe_allow_html=True,
    )
    stat1, stat2, stat3 = st.columns(3, gap="medium")
    with stat1:
        st.markdown(
            f"""
            <div class="mm-stat-box">
              <div class="mm-stat-value">{total_generated}</div>
              <div class="mm-stat-label">Messages Generated This Session</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with stat2:
        st.markdown(
            f"""
            <div class="mm-stat-box" style="border-left-color: #D6B879;">
              <div class="mm-stat-value">{len(history)}</div>
              <div class="mm-stat-label">Saved in Session History</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with stat3:
        status_text = "Ready" if api_ready else "Setup Needed"
        status_note = "Gemini API Key Detected" if api_ready else "Add GEMINI_API_KEY in Secrets / .env"
        accent = "#233B68" if api_ready else "#A99568"
        st.markdown(
            f"""
            <div class="mm-stat-box" style="border-left-color: {accent};">
              <div class="mm-stat-value" style="font-size: 1.55rem; padding-top: 0.25rem;">{status_text}</div>
              <div class="mm-stat-label">{status_note}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height: 1.75rem;'></div>", unsafe_allow_html=True)

    # Recent Generation History
    header_left, header_right = st.columns([3, 1])
    with header_left:
        st.markdown(
            "<h3 style='margin-bottom: 0.35rem;'>Recent Generation History</h3>",
            unsafe_allow_html=True,
        )
    with header_right:
        if history:
            st.button(
                "View All History →",
                key="dash_view_history",
                type="secondary",
                use_container_width=True,
                on_click=navigate_to,
                args=("History",),
            )

    if not history:
        st.markdown(
            """
            <div class="mm-card" style="text-align: center; padding: 2rem 1.5rem;">
              <div class="mm-card-label">No Drafts Saved Yet</div>
              <p style="color: #77736D; font-size: 0.94rem; margin: 0.25rem auto 0 auto; max-width: 520px;">
                Your session starts with a clean slate. Generate an email or LinkedIn message in either
                studio to see your recent drafts appear here.
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        for entry in history[:3]:
            entry_type = html.escape(str(entry.get("type", "Message")))
            category = html.escape(str(entry.get("category", "")))
            created_at = html.escape(str(entry.get("created_at", "")))
            subject = entry.get("subject")
            content = str(entry.get("content", ""))
            preview = html.escape(content[:180] + ("..." if len(content) > 180 else ""))
            subject_html = (
                f"<div style='font-weight: 600; color: #17294A; margin: 0.45rem 0 0.25rem 0;'>"
                f"Subject: {html.escape(str(subject))}</div>"
                if subject
                else ""
            )

            st.markdown(
                f"""
                <div class="mm-card" style="margin-bottom: 0.85rem; padding: 1.15rem 1.35rem;">
                  <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px;">
                    <div>
                      <span class="mm-pill">{entry_type}</span>
                      <span class="mm-pill mm-pill-gold">{category}</span>
                    </div>
                    <span style="font-size: 0.78rem; color: #77736D;">{created_at}</span>
                  </div>
                  {subject_html}
                  <p style="margin: 0.45rem 0 0 0; font-size: 0.9rem; color: #252833; line-height: 1.55;">
                    {preview}
                  </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
