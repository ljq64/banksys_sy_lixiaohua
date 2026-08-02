"""Bank marketing analysis and prediction system.

Streamlit entry point with multi-page navigation.
"""

import streamlit as st


def main():
    """Main entry point for the Streamlit application."""
    st.set_page_config(
        page_title="银行营销数据分析与预测",
        page_icon=":bank:",
        layout="wide",
    )
    st.title("银行营销数据分析与预测系统")
    st.markdown("---")
    st.info("功能开发中。左侧导航将包含「数据分析」和「在线预测」两个页面。")
    st.success("✅ 项目初始化完成,CI 门禁已就绪。")


if __name__ == "__main__":
    main()
