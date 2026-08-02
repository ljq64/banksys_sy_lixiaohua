"""Bank marketing analysis and prediction system.

Streamlit entry point with multi-page navigation.
"""

import streamlit as st

# Import render functions — works both as package (local/pytest) and
# as script-dir (Docker where app/ is the scripts directory).
try:
    from app.analysis_page import render as analysis_render
    from app.prediction_page import render as prediction_render
except ImportError:
    import analysis_page  # type: ignore[import-not-found]
    import prediction_page  # type: ignore[import-not-found]

    analysis_render = analysis_page.render
    prediction_render = prediction_page.render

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
