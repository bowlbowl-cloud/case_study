# 基于知识图谱的职业能力需求与课程培养差距分析及决策支持

——以计算机与数字技术类职业为例

## 一、任务 A：数据处理与成果交接（已完成）

从 O*NET 31.1 数据库中选取了开发、数据、系统分析与运维、数据库、测试、安全 6 个方向的 20 个职业，整理了“职业方向、职业、技能、软件工具、工作任务、知识领域、教育要求”等核心实体及其相关属性。

在 `O_NET_data_preparation.ipynb` 中完成数据审计、清洗、整合与可视化，比较分析了不同方向和职业在技能、软件工具及知识需求上的共性与差异。

| 数据成果 | 存储路径 | 后续用途 |
| --- | --- | --- |
| 8 张业务数据表 | `O_NET_processed_data/business_data/` | 课程能力标注、本体设计、知识图谱构建 |
| 10 张分析与审计表 | `O_NET_processed_data/analysis_audit/` | 数据质量说明、分析结果复核 |
| 本版 Notebook 生成的 6 张图 | `O_NET_processed_data/figures/` | 报告撰写及 PPT 展示 |

### Notebook 环境配置与运行

1. **打开项目**　用 VS Code 打开仓库根目录，确认其中包含 `O_NET_data_preparation.ipynb`、`selected_occupations.csv` 和存放 13 张原始 CSV 表的 `O_NET_raw_data/`。
2. **安装依赖**　安装 Python 3 和 VS Code 的 Python、Jupyter 扩展。在该目录的终端中运行以下命令（本地验证环境为 macOS、Python 3.15.2）。

   ```bash
   python3 -m venv .venv
   .venv/bin/python -m pip install numpy pandas matplotlib ipython ipykernel
   ```

3. **运行分析**　打开 Notebook，点击右上角 **Select Kernel（选择内核）**，选择 `.venv` 中的 Python，点击 **Run All（全部运行）**。运行结束后，`O_NET_processed_data/` 下应生成上表中的 18 张 CSV 表和 6 张图。

> Windows 用户可在 PowerShell 中运行以下命令完成第 2 步。

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install numpy pandas matplotlib ipython ipykernel
```

## 二、后续工作

### 任务 B：课程数据获取与能力标注

- 收集专业培养方案、课程大纲及课程描述，选取 20–40 门相关课程。
- 提取每门课程培养的技能、涉及的软件工具及知识领域。
- 优先与任务 A 整理的以下三张表中的已存在的技能、软件工具、知识领域进行对齐。

| 对齐内容 | 参考数据表 | 对齐依据 |
|---|---|---|
| 技能 | `O_NET_processed_data/business_data/skills.csv` | `Element ID`、`Element Name`、`Element Description` |
| 软件工具 | `O_NET_processed_data/business_data/software_tools.csv` | `Workplace Example`、`Tool Key` |
| 知识领域 | `O_NET_processed_data/business_data/knowledge.csv` | `Element ID`、`Element Name`、`Element Description` |

- 对于现有数据中未包含的概念，可新增相应实体，赋予独立编号并标明来源，与 O*NET 原有实体进行区分。
- 最终形成课程信息表及课程与技能、软件工具、知识领域之间的关联表。

### 任务 C：领域本体设计与知识图谱构建

基于任务 A、B 整理的数据，设计一个小型领域本体或概念知识模型，构建知识图谱。

重点考虑以下实体关系：

- 职业方向 → 包含 → 职业
- 职业 → 需要 → 技能
- 职业 → 使用 → 软件工具
- 职业 → 涉及 → 知识领域
- 职业 → 执行 → 工作任务
- 职业 → 具有 → 教育要求
- 课程 → 培养 → 技能
- 课程 → 使用 → 软件工具
- 课程 → 涵盖 → 知识领域

保留职业与技能、知识领域之间的重要度（IM）和水平（LV）等关系属性，以及职业与软件工具之间的需求标记（In Demand），为后续差距分析与决策支持提供依据。

### 任务 D：差距分析与决策支持技术演示

基于知识图谱设计并实现可交互的查询与分析页面，重点考虑以下功能：

- **职业需求查询**：选择目标职业，展示其所需的技能、软件工具、知识领域及相关要求。
- **课程培养查询**：选择课程，展示其培养的能力及关联职业。
- **能力差距分析**：输入目标职业及已修课程，计算课程能力覆盖率，识别尚未覆盖的职业能力需求。
- **个性化选课推荐**：根据能力缺口推荐相关课程或建议自学，并展示选课前后的能力覆盖率变化及推荐理由。

最终的技术演示至少应该体现以下过程：

```text
选择目标职业
      ↓
输入已修课程
      ↓
获取职业能力需求与课程培养内容
      ↓
计算能力覆盖率
      ↓
识别尚未覆盖的能力
      ↓
推荐相关课程
      ↓
展示推荐前后的覆盖率变化
```
