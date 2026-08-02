"""Data analysis page for bank marketing dataset.

Provides interactive charts for exploring feature distributions
and their relationship with the subscribe target variable.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "train.csv"

# ------------------------------------------------------------
# Column definitions
# ------------------------------------------------------------
NUMERIC_COLS = [
    "age",
    "duration",
    "campaign",
    "pdays",
    "previous",
    "emp_var_rate",
    "cons_price_index",
    "cons_conf_index",
    "lending_rate3m",
    "nr_employed",
]

CATEGORICAL_COLS = [
    "job",
    "marital",
    "education",
    "default",
    "housing",
    "loan",
    "contact",
    "month",
    "day_of_week",
    "poutcome",
]

TARGET_COL = "subscribe"


# ------------------------------------------------------------
# Data loading
# ------------------------------------------------------------
@st.cache_data
def load_data(path: Path | None = None) -> pd.DataFrame:
    """Load and cache the training dataset.

    Args:
        path: Path to the CSV file. Defaults to DATA_PATH.

    Returns:
        Loaded DataFrame.

    Raises:
        FileNotFoundError: If the data file does not exist.
    """
    path = path or DATA_PATH
    if not path.exists():
        raise FileNotFoundError(
            f"数据文件不存在: {path}\n请确认 data/train.csv 已正确放置在项目目录中。"
        )
    return pd.read_csv(path)


# ------------------------------------------------------------
# Chart builders  (pure functions, easy to test)
# ------------------------------------------------------------
def build_subscribe_distribution(df: pd.DataFrame) -> go.Figure:
    """Pie + bar chart showing subscribe yes/no distribution."""
    counts = df[TARGET_COL].value_counts().reset_index()
    counts.columns = ["subscribe", "count"]
    counts["pct"] = (counts["count"] / counts["count"].sum() * 100).round(1)

    fig = px.pie(
        counts,
        values="count",
        names="subscribe",
        color="subscribe",
        color_discrete_map={"yes": "#2ca02c", "no": "#d62728"},
        title="认购结果分布 (subscribe)",
    )
    fig.update_traces(textinfo="label+percent")
    return fig


def build_numeric_histogram(df: pd.DataFrame, feature: str) -> go.Figure:
    """Histogram of a numeric feature, colored by subscribe."""
    fig = px.histogram(
        df,
        x=feature,
        color=TARGET_COL,
        barmode="overlay",
        nbins=50,
        opacity=0.7,
        color_discrete_map={"yes": "#2ca02c", "no": "#d62728"},
        title=f"{feature} 分布 · 按认购结果分层",
    )
    fig.update_layout(bargap=0.05)
    return fig


def build_categorical_bar(df: pd.DataFrame, feature: str) -> go.Figure:
    """Grouped bar chart: categorical feature vs subscribe rate."""
    grouped = df.groupby([feature, TARGET_COL]).size().unstack(fill_value=0)
    # Convert to percentages per category
    grouped_pct = grouped.div(grouped.sum(axis=1), axis=0) * 100
    grouped_pct = grouped_pct.reset_index()

    fig = go.Figure()
    for label, color in [("yes", "#2ca02c"), ("no", "#d62728")]:
        if label in grouped_pct.columns:
            fig.add_trace(
                go.Bar(
                    x=grouped_pct[feature],
                    y=grouped_pct[label],
                    name=f"subscribe={label}",
                    marker_color=color,
                )
            )
    fig.update_layout(
        barmode="stack",
        title=f"{feature} · 认购比例",
        xaxis_title=feature,
        yaxis_title="比例 (%)",
    )
    return fig


def build_correlation_heatmap(df: pd.DataFrame) -> go.Figure:
    """Correlation heatmap for numeric features."""
    corr = df[NUMERIC_COLS].corr()
    fig = px.imshow(
        corr,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        title="数值型特征相关性热力图",
    )
    fig.update_layout(height=600)
    return fig


# ------------------------------------------------------------
# Page render
# ------------------------------------------------------------
def render():
    """Render the data analysis page."""
    st.header("数据分析")

    # Load data
    try:
        df = load_data()
    except FileNotFoundError as e:
        st.error(str(e))
        return

    st.caption(f"训练集共 {len(df):,} 条记录, {len(df.columns)} 个特征")

    # ------- Row 1: Subscribe distribution -------
    st.subheader("认购结果分布")
    fig_dist = build_subscribe_distribution(df)
    st.plotly_chart(fig_dist, use_container_width=True)

    # Show counts as metric cards
    yes_count = (df[TARGET_COL] == "yes").sum()
    no_count = (df[TARGET_COL] == "no").sum()
    c1, c2 = st.columns(2)
    c1.metric("会认购 (yes)", f"{yes_count:,}", f"{yes_count / len(df):.1%}")
    c2.metric("不会认购 (no)", f"{no_count:,}", f"{no_count / len(df):.1%}")

    st.markdown("---")

    # ------- Row 2: Numeric feature histogram -------
    st.subheader("数值型特征分布")
    num_feature = st.selectbox(
        "选择数值特征",
        NUMERIC_COLS,
        key="num_feature",
    )
    fig_hist = build_numeric_histogram(df, num_feature)
    st.plotly_chart(fig_hist, use_container_width=True)

    st.markdown("---")

    # ------- Row 3: Categorical feature vs subscribe -------
    st.subheader("类别型特征与认购关系")
    cat_feature = st.selectbox(
        "选择类别特征",
        CATEGORICAL_COLS,
        key="cat_feature",
    )
    fig_bar = build_categorical_bar(df, cat_feature)
    st.plotly_chart(fig_bar, use_container_width=True)

    st.markdown("---")

    # ------- Row 4: Correlation heatmap -------
    st.subheader("特征相关性")
    fig_corr = build_correlation_heatmap(df)
    st.plotly_chart(fig_corr, use_container_width=True)
