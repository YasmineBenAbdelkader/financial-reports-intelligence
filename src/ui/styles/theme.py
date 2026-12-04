
from pathlib import Path

import streamlit as st


def load_theme() -> None:
    """
    Load the application's global CSS theme.
    """

    project_root = Path(__file__).resolve().parents[3]

    css_path = project_root / "assets" / "styles.css"

    if not css_path.exists():
        raise FileNotFoundError(
            f"CSS theme not found: {css_path}"
        )

    css_content = css_path.read_text(encoding="utf-8")

    st.markdown(
        f"<style>{css_content}</style>",
        unsafe_allow_html=True
    )
