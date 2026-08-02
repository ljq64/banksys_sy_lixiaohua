# 00 · 项目上下文 〔本项目活记忆 · AI 维护〕

> **作用**:这是项目的"身份档案"。AI 接管项目时先读这里,了解项目目标、技术栈、目录、部署取值。
> **更新时机**:架构、技术栈、目录结构、端口、部署目录、重要约束变化时更新。

---

## 1. 项目是什么

- **项目名称**:`banksys_sy_lixiaohua`
- **一句话目标**:基于银行营销数据,提供交互式数据分析看板与在线认购预测系统。
- **使用者/受益者**:银行业务分析师、营销人员,用于理解客户特征、预测客户是否会认购定期存款产品。
- **核心功能**:
  - **数据分析交互页面**:对银行营销数据做可视化探索分析(特征分布、目标变量关系、相关性等),用户可通过 Streamlit 页面交互式筛选与查看。
  - **在线预测系统**:基于离线训练的分类模型,用户以点选形式输入客户特征,系统实时返回"是否会认购"的预测结果。
- **输入/数据**:
  - 来源:`data/train.csv`(训练集 22500 行)、`data/test.csv`(测试集 7500 行)
  - 规模:约 3.7 MB,共计 30000 行
  - 是否敏感:否(公开银行营销数据集,UCI Bank Marketing)
  - 是否进 Git:是(数据量小且公开,直接入库方便 CI 与本地复现)

## 2. 技术栈

| 层 | 选型 | 理由 |
|---|---|---|
| 语言/运行时 | Python 3.11 | 课程指定版本,生态成熟(数据科学 + Web) |
| Web/应用框架 | Streamlit | 纯 Python 快速构建数据仪表盘与交互表单,无需前后端分离 |
| ML 框架 | scikit-learn | 分类模型训练与评估,生态成熟、文档丰富 |
| 数据处理 | pandas + numpy | 数据分析与特征工程标准工具 |
| 可视化 | plotly / matplotlib | plotly 用于交互式图表,matplotlib 作补充 |
| 测试 | pytest | 课程指定,Python 标准测试框架 |
| 格式/静态检查 | ruff | 课程指定,替代 flake8+isort+black 的统一工具 |
| 打包/运行 | Docker | 课程指定,本地部署为容器 |
| CI/CD | GitHub Actions | 通用、可视化、适合教学与团队协作 |

## 3. 目录地图

```text
banksys_sy_lixiaohua/
├── standards/                    # AI 项目记忆与通用规范
├── data/                         # 银行营销数据集(公开,入库)
│   ├── train.csv                 # 训练集 22500 行
│   └── test.csv                  # 测试集 7500 行
├── app/                          # Streamlit 应用主代码
│   ├── __init__.py
│   ├── main.py                   # Streamlit 入口,页面路由
│   ├── analysis_page.py          # 数据分析交互页面(功能一)
│   └── prediction_page.py        # 在线预测页面(功能二)
├── ml_model/                     # 模型训练与推理
│   ├── __init__.py
│   ├── train.py                  # 离线训练脚本(产出模型文件)
│   ├── predict.py                # 模型加载与预测接口
│   └── model.pkl                 # 训练产出的模型文件(不入 Git,由训练脚本生成)
├── tests/                        # 测试目录
│   ├── __init__.py
│   ├── test_analysis.py          # 数据分析相关测试
│   ├── test_prediction.py        # 预测逻辑测试
│   └── test_model.py             # 模型训练与评估测试
├── requirements.txt              # 生产运行依赖
├── requirements-dev.txt          # 本地/CI 检查依赖
├── Dockerfile                    # 容器化部署
├── .github/workflows/
│   └── ci.yml                    # CI 门禁(rufff + pytest + docker build)
├── .gitignore
└── README.md
```

> 新增目录前先更新本节,避免项目越做越散。

## 4. 质量门槛

| 类型 | 本项目标准 |
|---|---|
| 格式检查 | `ruff format --check .` |
| 静态检查 | `ruff check .` |
| 单元测试 | `pytest` |
| 覆盖率 | ≥ 80% |
| 模型指标 | 准确率 ≥ 85%、AUC ≥ 0.87、F1 ≥ 0.55(针对 subscribe=yes,数据集高度不均衡) |
| 构建 | `docker build` 成功 |
| 页面健康 | Streamlit 应用启动后可访问,无 JS 报错 |

## 5. 不变约束

- 密钥、密码、私钥、Token **绝不写进代码或文档**,只进 GitHub Secrets / 环境变量。
- 数据集较小且公开,直接入库参与 CI;**模型产物(`model.pkl`)不入 Git**,由训练脚本在本地/CI 中生成。
- `main` 分支受保护,日常开发必须走 feature 分支 + PR。
- CI 红灯不合并。
- 本项目不做 CD,仅本地 Docker 部署,端口 8888。

## 6. 部署/CI 占位符取值

> `guides/` 和 workflow 里的通用占位符,在本项目里的真实值只写这里。

| 占位符 | 本项目取值 | 说明 |
|---|---|---|
| `<APP>` | `banksys_sy_lixiaohua` | 应用名 / 镜像名 / 容器名 |
| `<DEPLOY_DIR>` | `/opt/banksys_sy_lixiaohua` | 服务器部署目录(如有) |
| `<PORT>` | `8888` | 服务端口 |
| `<PYVER>` | `3.11` | Python 版本 |
| `<HEALTHCHECK>` | `/_stcore/health` | Streamlit 内置健康检查端点 |
| `<SSH_USER>` | `root` | 部署用户(按实际服务器调整) |
| `<SSH_HOST>` | `<服务器公网 IP>` | 不写真实 IP 或密钥 |
