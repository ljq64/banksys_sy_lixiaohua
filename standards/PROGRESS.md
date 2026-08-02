# PROGRESS · banksys_sy_lixiaohua 〔本项目活记忆 · 状态机〕

> **作用**:这是项目的"存档点"。任意 AI、任意重启会话,读它即可知道当前做到哪、下一步做什么、踩过什么坑。
> **更新时机**:每完成一个有意义步骤、每次会话结束前。
> **格式要求**:时间倒序,最新在上;短、准、可接力。

---

## 当前状态 (最后更新: 2026-08-02 · by ljq64)

- **阶段**:`初始化`
- **上一步完成**:已填写 `00-project-context.md` 与 `01-requirements.md`,定义了 5 条用户故事。
- **下一步 (TODO 第一条)**:开 feature 分支,初始化项目工程结构(依赖、目录、CI)。
- **阻塞项**:无

---

## 待办清单 (TODO,按优先级)

- [ ] **阶段一:工程初始化 (US-1)**
  - [ ] 从 `main` 开 `feature/1-project-init` 分支
  - [ ] 创建 `app/`、`ml_model/`、`tests/` 目录及 `__init__.py`
  - [ ] 编写 `requirements.txt`(streamlit、pandas、numpy、scikit-learn、plotly、joblib)
  - [ ] 编写 `requirements-dev.txt`(pytest、pytest-cov、ruff)
  - [ ] 编写 `.gitignore`(排除 model.pkl、pycache、.pytest_cache)
  - [ ] 编写 `Dockerfile`(python:3.11-slim + streamlit run,端口 8888)
  - [ ] 编写 `.github/workflows/ci.yml`(ruff + pytest + docker build)
  - [ ] 编写 `README.md`(项目说明、启动方式)
  - [ ] 添加占位测试 `tests/test_init.py` 确保 pytest 不空跑
  - [ ] 本地自检:ruff + pytest 全绿
  - [ ] 推送、创建 PR、CI 全绿后合并 main

- [ ] **阶段二:数据分析页面 (US-2)**
  - [ ] 开 `feature/2-analysis-page` 分支
  - [ ] 实现 `app/main.py`(Streamlit 入口,页面路由/侧边导航)
  - [ ] 实现 `app/analysis_page.py`(数据加载、图表渲染、特征选择交互)
  - [ ] 编写 `tests/test_analysis.py`
  - [ ] 本地自检 + PR + 合并

- [ ] **阶段三:模型离线训练 (US-3)**
  - [ ] 开 `feature/3-model-training` 分支
  - [ ] 实现 `ml_model/train.py`(数据加载 → 特征工程 → 训练 → 评估 → 保存)
  - [ ] 编写 `tests/test_model.py`
  - [ ] 运行训练,产出 `model.pkl`,验证指标达标
  - [ ] 本地自检 + PR + 合并

- [ ] **阶段四:在线预测系统 (US-4)**
  - [ ] 开 `feature/4-prediction-page` 分支
  - [ ] 实现 `ml_model/predict.py`(模型加载与预测接口)
  - [ ] 实现 `app/prediction_page.py`(表单输入 + 结果展示)
  - [ ] 编写 `tests/test_prediction.py`
  - [ ] 本地自检 + PR + 合并

- [ ] **阶段五:Docker 部署验证 (US-5)**
  - [ ] 开 `feature/5-docker-deploy` 分支
  - [ ] 最终确认 Dockerfile、端口配置无误
  - [ ] 本地 `docker build` + `docker run`,验证两个页面均可访问
  - [ ] 汇报最终访问 URL
  - [ ] 本地自检 + PR + 合并

---

## 关键决策记录 (ADR)

| 日期 | 决策 | 理由 |
|---|---|---|
| 2026-08-02 | 数据入 Git,模型不入 Git | 数据约 3.7MB 且公开,入库避免 CI 找不到文件;模型约几 MB 且可重新训练,入 Git 无意义 |
| 2026-08-02 | 使用 plotly 而非 matplotlib | 需要交互式图表(hover/缩放/图例),plotly 与 Streamlit 集成更好 |
| 2026-08-02 | Streamlit 作为统一框架 | 前后端不分离,Python 一条龙,降低复杂度;数据分析与预测表单用同一框架天然统一 |
| 2026-08-02 | 不做 CD,仅本地 Docker | 课程目标为跑通 CI 并本地部署,不需要远程服务器 CD |
| 2026-08-02 | 模型用 LogisticRegression + RandomForest 选优 | 入门级二分类,不需要深度学习;sklearn pipeline 易于保存和复用 |
| 2026-08-02 | 端口 8888,容器名 banksys_sy_lixiaohua | 课程指定,避免与其他服务冲突 |

---

## 已知坑 (GOTCHAS)

- 暂无(项目初始化阶段,尚未遇到)

---

## 里程碑 (DONE)

- [x] 填写 `00-project-context.md`(2026-08-02)
- [x] 填写 `01-requirements.md`:5 条用户故事,含验收标准(2026-08-02)
- [x] 初始化 `PROGRESS.md`:第一批 TODO(2026-08-02)

> 反臃肿:里程碑超过 15 条时,把更早内容合并成一行摘要,保持本文件可快速阅读。
