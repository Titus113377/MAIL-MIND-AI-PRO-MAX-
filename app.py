"""MAILMIND AI — Main Streamlit Application Entrypoint."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from components.dashboard import render_dashboard
from components.email_generator import render_email_generator
from components.history import render_history
from components.linkedin_generator import render_linkedin_generator
from utils.helpers import (
    NAV_PAGES,
    init_session_state,
    inject_custom_css,
    navigate_to,
)

ASSETS_LOGO_PATH = Path(__file__).resolve().parent / "assets" / "logo.png"

st.set_page_config(
    page_title="MAILMIND AI — The Art of Professional Communication",
    page_icon=str(ASSETS_LOGO_PATH) if ASSETS_LOGO_PATH.exists() else "✉️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _render_sidebar() -> None:
    """Render the Light Royal Editorial navigation sidebar."""
    with st.sidebar:
        if ASSETS_LOGO_PATH.exists():
            st.image(str(ASSETS_LOGO_PATH), width=56)

        st.markdown(
            """
            <div style="margin-top: 0.35rem; margin-bottom: 1.2rem;">
              <div style="font-family: 'Cormorant Garamond', Georgia, serif; font-size: 1.55rem; font-weight: 700; color: #17294A; line-height: 1.1;">
                MAILMIND AI
              </div>
              <div style="font-size: 0.78rem; font-style: italic; color: #77736D; margin-top: 0.2rem;">
                The art of professional communication.
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            "<div style='font-size: 0.7rem; font-weight: 700; letter-spacing: 0.14em; "
            "text-transform: uppercase; color: #A99568; margin-bottom: 0.5rem;'>Navigation</div>",
            unsafe_allow_html=True,
        )

        current_page = st.session_state.get("current_page", "Dashboard")
        nav_labels = {
            "Dashboard": "Dashboard",
            "Email Studio": "Email Studio",
            "LinkedIn Studio": "LinkedIn Studio",
            "History": f"History ({len(st.session_state.get('history', []))})",
        }

        for page in NAV_PAGES:
            is_active = current_page == page
            st.button(
                nav_labels[page],
                key=f"nav_btn_{page}",
                type="primary" if is_active else "secondary",
                use_container_width=True,
                on_click=navigate_to,
                args=(page,),
            )

        st.markdown("<hr style='border-color: #E8E0D4; margin: 1.15rem 0;' />", unsafe_allow_html=True)

        total_gen = int(st.session_state.get("total_generated", 0))
        saved_count = len(st.session_state.get("history", []))

        st.markdown(
            f"""
            <div style="background: #F8F5EF; border: 1px solid #E8E0D4; border-radius: 12px; padding: 0.85rem 0.95rem;">
              <div style="font-size: 0.72rem; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; color: #A99568;">
                Session Status
              </div>
              <div style="margin-top: 0.45rem; font-size: 0.85rem; color: #252833;">
                Generated this session: <strong>{total_gen}</strong>
              </div>
              <div style="margin-top: 0.25rem; font-size: 0.85rem; color: #77736D;">
                Saved in history: <strong>{saved_count}</strong>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def main() -> None:
    """Initialize state, apply theme, and route to the active studio view."""
    init_session_state()
    inject_custom_css()
    _render_sidebar()

    page = st.session_state.get("current_page", "Dashboard")
    if page == "Email Studio":
        render_email_generator()
    elif page == "LinkedIn Studio":
        render_linkedin_generator()
    elif page == "History":
        render_history()
    else:
        render_dashboard()


if __name__ == "__main__":
    main()
