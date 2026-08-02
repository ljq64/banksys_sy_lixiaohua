# banksys_sy_lixiaohua

银行营销数据分析与认购预测系统。

## 功能

- **数据分析看板**:交互式探索银行营销数据特征分布与客户认购行为
- **在线预测**:基于机器学习模型,点选输入客户特征,实时预测是否会认购定期存款

## 技术栈

Python 3.11 · Streamlit · scikit-learn · plotly · pytest · ruff · Docker

## 快速启动

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 训练模型

```bash
python ml_model/train.py
```

### 3. 启动应用

```bash
streamlit run app/main.py --server.port 8888
```

浏览器打开 `http://localhost:8888`

### 4. Docker 部署

```bash
docker build -t banksys_sy_lixiaohua .
docker run -d --name banksys_sy_lixiaohua -p 8888:8888 banksys_sy_lixiaohua
```

## 项目结构

```text
banksys_sy_lixiaohua/
├── app/                  # Streamlit 应用
│   ├── main.py           # 入口,页面路由
│   ├── analysis_page.py  # 数据分析页面
│   └── prediction_page.py # 预测页面
├── ml_model/             # 模型训练与推理
│   ├── train.py          # 训练脚本
│   └── predict.py        # 预测接口
├── data/                 # 银行营销数据集
├── tests/                # 单元测试
├── standards/            # 项目规范
├── Dockerfile
└── .github/workflows/    # CI
```
