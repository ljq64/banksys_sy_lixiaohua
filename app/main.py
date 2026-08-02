"""Bank marketing analysis and prediction system.

Streamlit entry point with multi-page navigation.
"""

import streamlit as st

from app import analysis_page, prediction_page

PAGES = {
    "数据分析": analysis_page,
    "在线预测": prediction_page,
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

    PAGES[page].render()


if __name__ == "__main__":
    main()
