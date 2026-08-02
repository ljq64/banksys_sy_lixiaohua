"""Online prediction page — point-and-click input for subscribe prediction."""

import streamlit as st

from ml_model.predict import (
    FEATURE_COLS,
    NUMERIC_COLS,
    load_model,
    predict,
)

# Feature labels in Chinese for display
FEATURE_LABELS: dict[str, str] = {
    "age": "年龄",
    "job": "职业",
    "marital": "婚姻状况",
    "education": "教育水平",
    "default": "是否有违约",
    "housing": "是否有住房贷款",
    "loan": "是否有个人贷款",
    "contact": "联系方式",
    "month": "最后联系月份",
    "day_of_week": "最后联系星期",
    "duration": "通话时长 (秒)",
    "campaign": "营销活动联系次数",
    "pdays": "上次联系间隔 (天)",
    "previous": "之前联系次数",
    "poutcome": "上次营销结果",
    "emp_var_rate": "就业变动率",
    "cons_price_index": "消费者物价指数",
    "cons_conf_index": "消费者信心指数",
    "lending_rate3m": "3个月贷款利率",
    "nr_employed": "就业人数",
}

# Binary features — use radio buttons (yes/no)
BINARY_FEATURES = {"default", "housing", "loan"}


def _build_inputs(metadata: dict) -> dict:
    """Render input widgets and return a dict of feature values."""
    inputs = {}
    num_meta = metadata.get("numeric", {})
    cat_meta = metadata.get("categorical", {})

    col1, col2 = st.columns(2)

    # Split columns between left / right for compact layout
    features_list = list(FEATURE_COLS)
    mid = len(features_list) // 2

    for idx, col_def in enumerate(
        [(col1, features_list[:mid]), (col2, features_list[mid:])]
    ):
        container, feats = col_def
        with container:
            for feature in feats:
                label = FEATURE_LABELS.get(feature, feature)
                if feature in NUMERIC_COLS:
                    info = num_meta.get(feature, {})
                    inputs[feature] = st.number_input(
                        label,
                        min_value=float(info.get("min", 0)),
                        max_value=float(info.get("max", 999999)),
                        value=float(info.get("default", 0)),
                        step=1.0 if feature in ("age", "campaign", "previous") else 0.1,
                        key=feature,
                    )
                elif feature in BINARY_FEATURES:
                    options = cat_meta.get(feature, ["no", "yes"])
                    inputs[feature] = st.radio(
                        label,
                        options=options,
                        horizontal=True,
                        key=feature,
                    )
                else:
                    options = cat_meta.get(feature, [])
                    default_idx = 0 if options else None
                    inputs[feature] = st.selectbox(
                        label,
                        options=options,
                        index=default_idx,
                        key=feature,
                    )
    return inputs


def render():
    """Render the prediction page."""
    st.header("在线预测")

    # Load model
    model_bundle = load_model()
    if model_bundle is None:
        st.warning("模型尚未训练。请先运行 `python ml_model/train.py` 训练模型。")
        return

    feature_metadata = model_bundle.get("feature_metadata", {})
    model_name = model_bundle.get("model_name", "unknown")

    st.caption(f"当前模型: **{model_name}** · 请填写以下客户特征后点击「开始预测」")

    st.markdown("---")

    # Build input form
    with st.form("prediction_form"):
        features = _build_inputs(feature_metadata)

        submitted = st.form_submit_button(
            "开始预测", type="primary", use_container_width=True
        )

    # Show result
    if submitted:
        result = predict(features, model_bundle)
        label = result["label"]
        confidence = result["confidence"]

        st.markdown("---")
        if label == "yes":
            st.success(
                f":white_check_mark: **预测结果: 会认购**\n\n置信度: {confidence:.1%}"
            )
        else:
            st.info(f":x: **预测结果: 不会认购**\n\n置信度: {confidence:.1%}")
