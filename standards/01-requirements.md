# 01 · 需求 / 活 PRD 〔本项目活记忆 · AI 维护〕

> **作用**:这是本项目唯一的需求文档。所有新功能、缺陷、技术债都追加到这里,不要另起多个 PRD 文件。
> **更新时机**:每次有新需求、需求变更、验收标准变化时更新。

---

## 1. 需求来源

| 类型 | 来源 | 进入方式 |
|---|---|---|
| 功能需求 Feature | 课程任务 / 用户 | 写成用户故事 |
| 缺陷 Bug | 测试 / 线上日志 / 用户反馈 | 写复现步骤和期望结果 |
| 技术债 Tech Debt | 开发 / Review / CI/CD 故障 | 写影响和修复目标 |

---

## 2. Issue 生命周期

| 阶段 | 状态 | 动作 |
|---|---|---|
| 提出 | Open | 写清场景、目标、验收标准 |
| 排期 | Backlog / Todo | 决定优先级和负责人 |
| 开发 | In Progress | 从 main 开 feature 分支 |
| 评审 | In Review | 提 PR,等待 CI 和 Review |
| 合并 | Done | PR 合并 main,自动关闭 Issue |
| 验收 | Verified | 按验收标准确认 |

**追踪规则**:分支名带 Issue 号,PR 描述写 `closes #<编号>`。

---

## 3. 用户故事模板

```text
### US-<编号> <一句话标题> · 状态: Backlog
作为 <角色>,
我想要 <能力>,
以便 <价值>。

验收标准:
- AC1: Given <前提>,When <动作>,Then <可验证结果>。
- AC2: <补充标准>

技术备注:
- <可选:约束、边界、风险>
```

---

## 4. 需求清单

---

### US-1 初始化项目工程结构与 CI 门禁 · 状态: Backlog

作为 **项目开发者**,
我想要 项目具备标准工程结构、依赖管理、测试框架、代码检查工具与 CI 流水线,
以便 后续每次提交都能自动检查质量,保障代码可维护、可复现。

验收标准:
- AC1: Given 项目根目录,When 查看目录结构,Then 符合 `00-project-context.md` 第 3 节定义的目录地图。
- AC2: Given 安装了 `requirements.txt` 和 `requirements-dev.txt`,When 执行 `pytest`,Then 至少有 1 条占位测试通过(避免空跑)。
- AC3: Given 代码已提交到 feature 分支,When 执行 `ruff format --check . && ruff check .`,Then 全部通过,零告警。
- AC4: Given 代码已推送,When 创建 PR,Then CI 自动运行 ruff 格式检查、静态检查、pytest、覆盖率检查、docker build,全部通过。
- AC5: Given Dockerfile 存在,When 执行 `docker build -t banksys_sy_lixiaohua .`,Then 构建成功(CI 验证)。
- AC6: Given 项目含 `.gitignore`,Then `model.pkl`、`__pycache__/`、`.pytest_cache/`、`*.pyc` 均被排除。

技术备注:
- 使用 Python 3.11 + Streamlit + scikit-learn + pytest + ruff + Docker。
- 仓库名称与 Docker 容器名称均为 `banksys_sy_lixiaohua`,端口 8888。
- 本地不强制 Docker,但 CI 必须验证 docker build。模型产物不入 Git。
- 数据集 `data/train.csv`、`data/test.csv` 入 Git(公开且小)。

---

### US-2 数据分析交互页面 · 状态: Backlog

作为 **银行业务分析师**,
我想要 在 Web 页面上交互式地探索银行营销数据的特征分布与客户认购行为,
以便 直观了解哪些特征与认购结果相关,辅助制定营销策略。

验收标准:
- AC1: Given 应用已启动,When 在浏览器打开 `http://localhost:8888`,Then 默认展示数据分析页面,包含以下图表区域:
  - 认购结果分布(饼图/柱状图:subscribe=yes/no 的数量与占比)
  - 数值型特征分布(至少 age、duration、campaign 可切换查看直方图)
  - 类别型特征与认购关系(至少 job、marital、education 可切换查看分组柱状图)
  - 特征相关性热力图(数值型特征之间的相关系数矩阵)
- AC2: Given 数据分析页面,When 用户从侧边栏下拉框选择不同特征,Then 图表实时更新,不出现空白或报错。
- AC3: Given 数据分析页面,When 用户切换特征选项,Then 页面响应时间 ≤ 3 秒。
- AC4: Given 缺少数据文件 `data/train.csv`,When 应用启动,Then 页面显示明确的错误提示而非崩溃。

技术备注:
- 使用 plotly 作为交互式图表库(支持缩放、hover tooltip、图例切换)。
- 数据加载后缓存在 `st.cache_data` 中,避免每次切换都重新读取文件。
- 特征列表从数据列名动态生成,不硬编码。

---

### US-3 模型离线训练 · 状态: Backlog

作为 **数据科学家**,
我想要 对银行营销数据离线训练一个二分类模型,
以便 后续用于在线预测客户是否会认购定期存款。

验收标准:
- AC1: Given `data/train.csv`,When 执行 `python ml_model/train.py`,Then 完成以下步骤:
  - 数据加载与清洗(处理缺失值、类别编码)
  - 训练集/验证集划分(如 80/20)
  - 模型训练(至少尝试 LogisticRegression + RandomForest,选优)
  - 模型评估并输出指标(准确率、精确率、召回率、F1、AUC)
  - 保存最优模型到 `ml_model/model.pkl`
- AC2: Given 训练完成,Then 在验证集上准确率 ≥ 85%、AUC ≥ 0.88、F1(subscribe=yes) ≥ 0.80。
- AC3: Given 模型训练脚本,When 执行,Then 所有步骤日志清晰可读(包含每步耗时与结果)。
- AC4: Given 训练数据,When 执行训练,Then 特征工程逻辑封装为可复用的 transformer / pipeline,训练和预测阶段使用同一套预处理。

技术备注:
- 目标列 `subscribe`(yes/no)为二分类标签。
- 类别特征使用 OneHotEncoder 或 OrdinalEncoder,数值特征使用 StandardScaler。
- 模型 pipeline 保存完整预处理+模型链路,预测时直接加载即可,无需重复编码。
- 训练脚本可用 `python ml_model/train.py` 独立运行,也可在 CI 中作为项目特有门禁执行。

---

### US-4 在线预测系统 · 状态: Backlog

作为 **银行营销人员**,
我想要 在 Web 页面上通过点选输入客户特征(无需手动写代码),
以便 系统实时告诉我该客户是否会认购,辅助我进行精准营销决策。

验收标准:
- AC1: Given 应用已启动且模型已训练,When 在浏览器打开 `http://localhost:8888`,Then 可通过导航切换到预测页面。
- AC2: Given 预测页面,When 用户通过下拉框/单选框/滑动条选择各项特征值后点击"预测"按钮,Then 页面显示预测结果("会认购 ✓"或"不会认购 ✗")及置信度。
- AC3: Given 预测页面,Then 输入控件类型与特征类型匹配:
  - 数值特征(age、duration、campaign 等):数字输入框或滑动条,带合理范围限制
  - 类别特征(job、marital、education 等):下拉框,选项来源于训练数据中的唯一值
  - 二值特征(default、housing、loan、contact):单选按钮
- AC4: Given 用户未填写全部必填字段即点击预测,Then 页面提示缺失字段,不发起无效预测。
- AC5: Given 模型文件 `ml_model/model.pkl` 不存在,When 进入预测页面,Then 显示友好提示"模型尚未训练,请先执行训练脚本",而非崩溃。
- AC6: Given 预测请求,Then 单次预测响应时间 ≤ 2 秒。

技术备注:
- 模型加载使用 `st.cache_resource` 缓存,只在首次访问时加载一次。
- 输入控件的值范围和选项从训练数据中提取并保存为配置文件(json),预测时读取以确保前后一致。

---

### US-5 本地 Docker 部署与验证 · 状态: Backlog

作为 **项目使用者**,
我想要 使用一条 Docker 命令在本地启动整个应用,
以便 无需配置 Python 环境即可访问完整功能。

验收标准:
- AC1: Given Docker 已安装,When 执行 `docker build -t banksys_sy_lixiaohua . && docker run -d --name banksys_sy_lixiaohua -p 8888:8888 banksys_sy_lixiaohua`,Then 容器启动成功,无报错退出。
- AC2: Given 容器运行中,When 访问 `http://localhost:8888`,Then 应用正常加载,可切换两个页面。
- AC3: Given 容器运行中,When 执行 `docker logs banksys_sy_lixiaohua`,Then 日志无异常错误。
- AC4: Given 容器已启动,When 执行 `docker stop banksys_sy_lixiaohua && docker start banksys_sy_lixiaohua`,Then 重启后应用仍可正常访问。

技术备注:
- Dockerfile 基于 `python:3.11-slim`,安装 requirements.txt。
- CMD 执行 `streamlit run app/main.py --server.port=8888 --server.address=0.0.0.0`。
- 容器内端口固定 8888,Dockerfile 中用 EXPOSE 8888。
- 训练脚本独立于应用运行:用户可先在宿主机或 CI 中运行训练,产出的 `model.pkl` 随镜像打包进容器。

---

## 5. 非功能需求

- **安全**:密钥只进 Secrets,不进 Git。本项目无外部 API 调用,无用户认证需求。
- **可维护**:一需求一小 PR,避免大爆炸式提交。需求只写本文档,进度只写 PROGRESS.md。
- **可测试**:核心逻辑必须有单元测试。至少覆盖数据加载、特征工程、模型训练与推理。
- **可部署**:本项目仅本地 Docker 部署,不做 CD。启动后输出 URL 地址供验证。
