"""Bank marketing analysis and prediction system.

Streamlit entry point with multi-page navigation.
"""

import sys
from pathlib import Path

# Ensure project root is on sys.path (needed in Docker where Streamlit
# only adds the script directory, not the project root).
_project_root = Path(__file__).resolve().parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

import streamlit as st

from app.analysis_page import render as analysis_render
from app.prediction_page import render as prediction_render

PAGES = {
    "数据分析": analysis_render,
    "在线预测": prediction_render,
}


def main():
    """Main entry point for the Streamlit application."""
    st.set_page_config(
        page_title="银行营销数据分析与预测",
        page_icon=":bank:",
        layout="wide",
    )

    st.sidebar.title("导航")
    page = st.sidebar.radio(
        "选择页面",
        list(PAGES.keys()),
    )

    st.title("银行营销数据分析与预测系统")

    PAGES[page]()


if __name__ == "__main__":
    main()
