# 基于知识图谱的职业能力需求与课程培养差距分析及决策支持

——以计算机与数字技术类职业为例

### 项目目录结构

```text
case_study/
├── case_study.ipynb
├── README.md
├── O_NET_raw_data/
├── course_sources/
├── knowledge_graph/             # 任务 C 本体、构图、查询与报告
├── selected_occupations.csv
└── processed_data/
    ├── O_NET_processed_data/    # 任务 A
    │   ├── business_data/
    │   ├── analysis_audit/
    │   └── figures/
    ├── course_data/             # 任务 B
    └── knowledge_graph/         # 任务 C
```

**直接使用数据**　任务 A、B、C 的成果分别存放在 [`processed_data/`](processed_data/) 下的三个同级目录中。拉取仓库后即可查看，无需安装 Python 或运行 Notebook。

- **任务 A** · [`O_NET_processed_data/`](processed_data/O_NET_processed_data/) · [O_NET已处理数据表](processed_data/O_NET_processed_data/business_data/) · [分析与审计表](processed_data/O_NET_processed_data/analysis_audit/) · [数据分析可视化图表](processed_data/O_NET_processed_data/figures/)
- **任务 B** · [课程与招聘数据及图表（`course_data/`）](processed_data/course_data/)
- **任务 C** · [本体、字段对照与查询推理报告](knowledge_graph/) · [图谱和校验结果](processed_data/knowledge_graph/) · [答辩小图](processed_data/knowledge_graph/case.png)

**复现或更新分析**　任务 A、B 共用 [case_study.ipynb](case_study.ipynb)。修改输入数据或标注后，按下文步骤重跑相应部分，更新对应的输出文件。


### Notebook 环境配置与运行（仅复现或更新时需要）

1. **打开项目**　用 VS Code 打开仓库根目录，确认其中包含 `case_study.ipynb`、`selected_occupations.csv` 、任务 A 的原始数据目录 `O_NET_raw_data/` 和任务 B 的输入目录 `course_sources/`。
2. **安装依赖**　安装 Python 3 和 VS Code 的 Python、Jupyter 扩展。在该目录的终端中运行以下命令（本地验证环境为 macOS、Python 3.15.2）。

   ```bash
   python3 -m venv .venv
   .venv/bin/python -m pip install numpy pandas matplotlib ipython ipykernel
   ```

3. **运行分析**　打开 Notebook，点击右上角 **Select Kernel（选择内核）**，选择 `.venv` 中的 Python，点击 **Run All（全部运行）**。全部运行会重新生成 `processed_data/` 中任务 A、B 的同名表格和图表。

> Windows 用户可在 PowerShell 中运行以下命令完成第 2 步。

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install numpy pandas matplotlib ipython ipykernel
```

## 一、任务 A：数据处理与成果交接（已完成）

从 O*NET 31.1 数据库中选取了开发、数据、系统分析与运维、数据库、测试、安全 6 个方向的 20 个职业，见[selected_occupations.csv](selected_occupations.csv)。基于[selected_occupations.csv](selected_occupations.csv)，在[case_study.ipynb](case_study.ipynb)中完成对[O_NET_raw_data/](O_NET_raw_data/)数据的审计、清洗、整合与可视化，整理了“职业方向、职业、技能、软件工具、工作任务、知识领域、教育要求”等核心实体及其相关属性，比较分析了不同方向和职业在技能、软件工具及知识需求上的共性与差异。运行notebook内A部分代码，输出位于[`O_NET_processed_data/`](processed_data/O_NET_processed_data/).


| 数据成果 | 存储路径 | 后续用途 |
| --- | --- | --- |
| 8 张已处理O_NET数据表 | processed_data/O_NET_processed_data/business_data/` | 课程能力标注、本体设计、知识图谱构建 |
| 10 张分析与审计表 | `processed_data/O_NET_processed_data/analysis_audit/` | 数据质量说明、分析结果复核 |
| 任务 A 生成的 6 张图 | `processed_data/O_NET_processed_data/figures/` | 报告撰写及 PPT 展示 |



## 二、任务 B：课程数据获取与能力标注（已完成）

[case_study.ipynb](case_study.ipynb) 的任务 B 接在任务 A 之后。按[四人分工第 3 页](Case%20Study%20四人小组任务分工（总览与个人任务）.pdf)整理了课程证据、国内招聘样本、职业对照及报告内容。**B 侧数据与程序已完成，A 同学的独立标注和双方分歧裁决尚待进行。**

以[上海交通大学 2024 级软件工程培养计划](https://mentor.sjtu.edu.cn/jwc/plans/view/161DAD0CE06506A8E065F8163EE1DCCC/?list_college=&list_grade=2024&list_keyword=&list_page=2)为准，选取 37 门课程。25 门有可追溯的教学或实践材料，生成 62 条技能、25 条工具和 41 条知识关系。11 门缺少可用教学内容，另有 1 门课号冲突，这 12 门保留在课程表中，不参与图谱关联。课程组材料、同名旧大纲、合作课程与学生项目分开记录。方向限选及交叉模块须按培养计划核实，不能假设一名学生可以修读全部课程。

### 运行与数据交接

保留 [course_sources](course_sources/) 下的培养计划摘录、B 标注、32 条智联招聘样本及两张人工复核输入表。使用上文环境从项目根目录运行整本即可，无需联网。若只更新课程标注或复核结果，可直接使用仓库中的任务 A 业务表，从任务 B 首个代码单元运行至末尾。输出位于 [processed_data/course_data](processed_data/course_data/)，共 14 张 CSV 和 2 张 PNG。

| 文件 | 用途与连接方式 |
|---|---|
| [courses.csv](processed_data/course_data/courses.csv) | 以 Course ID 为主键，含学分、学期、模块、课程目标、原句、出处和核实状态 |
| [course_skills.csv](processed_data/course_data/course_skills.csv)、[course_knowledge.csv](processed_data/course_data/course_knowledge.csv) | 按 Course ID 和 Element ID 连接课程与任务 A 的技能、知识，保留映射理由 |
| [course_tools.csv](processed_data/course_data/course_tools.csv)、[local_tools.csv](processed_data/course_data/local_tools.csv) | 用 Tool Key 连接工具。LOCAL 编号仅用于 A 子集之外的工具，Context 区分讲授、实验环境和项目实现 |
| [job_postings.csv](processed_data/course_data/job_postings.csv)、[job_skills.csv](processed_data/course_data/job_skills.csv)、[job_tools.csv](processed_data/course_data/job_tools.csv) | 以 JD ID 回查学历、经验、原文、采集日与链接，以职业编码和能力键联合查询 IM、LV 或 In Demand |
| [tool_comparison.csv](processed_data/course_data/tool_comparison.csv)、[evidence_sensitivity.csv](processed_data/course_data/evidence_sensitivity.csv) | 对比岗位工具，检验纳入补充材料对交集的影响 |
| [course_audit.csv](processed_data/course_data/course_audit.csv)、[review_materials.csv](processed_data/course_data/review_materials.csv) | 逐课检查缺项，向 A 提供不含 B 技能答案的材料 |
| [review_comparison.csv](processed_data/course_data/review_comparison.csv)、[review_agreement.csv](processed_data/course_data/review_agreement.csv) | 逐项记录分歧和裁决，按课程计算 Jaccard 一致度，未提交时留空 |

### 可用于答辩的两个发现

- [课程技能分布图](processed_data/course_data/B1_course_skills.png) 中，25 门有依据的课程里有 15 门涉及编程。面向 [JD007 数据分析师](https://www.zhaopin.com/jobdetail/CC000544460J40829831716.htm) 的多表关联要求，可查 [CS3319 教师介绍](https://faculty.sjtu.edu.cn/zhengweilong/zh_CN/skxx/597373/content/415964.htm)和 [AI3613 课程安排](https://basics.sjtu.edu.cn/~qyin/teaching/db2024/index.html)。两者均提及 SQL，具体练习难度仍须查作业。
- [岗位工具对照图](processed_data/course_data/B2_job_tools.png) 中，6 条摘录出现 Python，所配职业均标为高需求。[JD009 数据工程师](https://www.zhaopin.com/jobdetail/CC508365830J40906712513.htm) 还要求 Flink，在 A 的工具子集中未找到。推荐时可单列岗位实践建议。样本来自按关键词检索的公开页面，反映选定摘录，不能外推市场比例。

### 组内复核

A 独立查阅 review_materials.csv 和任务 A 技能词表，在 [review_A.csv](course_sources/review_A.csv) 填写技能编号（多项用竖线隔开）、复核人和理由。重跑后按 review_comparison.csv 的“仅A”“仅B”回查原文，双方确认后在 [resolutions.csv](course_sources/resolutions.csv) 记录采纳或排除及原因。重新运行不会覆盖这两张人工输入表。用于正式认定前还须核实课程版本与个人实作。




## 三、任务 C：本体与知识图谱（已完成）

基于 A、B 的 CSV 构建 9 类实体、12 种关系的有向图，共 1,641 个节点、6,777 条边。查询示例从商业智能分析师的 SQL 需求找到 AI3613 和 CS3319，并保留课程原文和证据位置。[本体及 SHACL 规则](knowledge_graph/ontology.ttl) · [三个查询的完整输出](processed_data/knowledge_graph/queries.json) · [字段映射及推理说明](knowledge_graph/README.md)

### D 调用已有图谱

在项目根目录运行 `python -m pip install "networkx>=3,<4"`。加载 [nodes.jsonl](processed_data/knowledge_graph/nodes.jsonl)、[edges.jsonl](processed_data/knowledge_graph/edges.jsonl) 和 [manifest.json](processed_data/knowledge_graph/manifest.json) 即可查询。Streamlit 可缓存一次 `load_graph()`。

```python
from knowledge_graph import load_graph, requirements, gaps, recommend

graph = load_graph()
soc = "15-2051.01"
facts = requirements(graph, soc, in_demand_only=True)
before = gaps(graph, soc, in_demand_only=True)
choices = recommend(graph, soc, in_demand_only=True)
for course in choices:
    print(course["key"], course["label"], course["evidence"], course["url"])
    print([match["label"] for match in course["matches"]])
selected = before["selected"] + ["AI3613"]
after = gaps(graph, soc, selected, in_demand_only=True)
print(after["covered"]["Tool"], after["missing"]["Tool"])
```

三次调用应使用相同工具范围。默认取全部工具，示例用 `in_demand_only=True` 只取高需求项。`gaps` 和 `recommend` 的第三个参数为完整已选课号列表，省略时取必修，空列表代表尚未修课。默认仅计课程组材料，可传 `include_supplement=True` 比较补充材料。课程目录在 `graph.graph["courses"]`，待核实课程保留在目录中。

`covered` 按能力 ID 去重，值为课程编号列表。`missing` 给出未覆盖 ID，`excluded` 说明哪些课程因证据不足未计入。工具覆盖按唯一工具计数，通用技能可按 `facts["Skill"]` 中可用的 `im` 加权。知识领域单列。每个候选的 `matches` 含职业边和课程边，展示时保留工具语境、技能复核状态及课程选修限制。

### 更新图谱与复现

当 A 或 B 改动数据时，先运行 Notebook 的对应部分，再从仓库根目录执行以下命令。最后一条绘制固定案例，需中文字体。回归测试对应当前提交的数据，换版时应复核示例预期。

```bash
python -m pip install "networkx>=3,<4" "rdflib>=7.1,<8" "pyshacl>=0.30,<0.32" matplotlib
python -m knowledge_graph.build
python -m unittest knowledge_graph.test_queries
python -m knowledge_graph.figure
```

## 四、任务 D：差距分析与决策支持技术演示（已完成）

基于任务 C 的知识图谱（不重新构图，直接调用 `knowledge_graph` 的查询接口），设计并实现单页交互原型 [app.py](app.py)，完成「职业需求查询 → 已修课程 → 能力覆盖率 → 缺口识别 → 选课推荐 → 选课前后的覆盖率对比」的完整流程。指标计算与推荐规则独立放在 [gap_analysis/](gap_analysis/) 中，说明与手算核对见 [gap_analysis/README.md](gap_analysis/README.md)。

### 页面能做什么

| 页面功能 | 内容 | 数据来源 |
|---|---|---|
| 职业需求查询 | 选目标职业，展示其要求的通用技能（IM/LV）、软件工具（是否高需求）、知识领域，以及任务和教育要求 | C 的 `requirements` |
| 课程培养查询 | 已选课程覆盖了哪些岗位要求、依据是哪条课程大纲原文与定位；证据不足的课程会列出排除原因 | C 的 `gaps` + `explain_coverage` |
| 能力差距分析 | 当前选课下的缺口清单（按重要度 / 高需求标注），区分未覆盖与待核实 | `gap_analysis.coverage` |
| 个性化选课推荐 | 从缺口反查可选的方向限选 / 交叉选修，带大纲原文、定位和链接；勾选后并排显示选课前后的覆盖率变化 | `gap_analysis.recommend_courses` + `compare` |

### 覆盖率怎么算

沿用分工表的两条规则，两层口径不同、不简单相加：

| 层级 | 算法 | 说明 |
|---|---|---|
| 软件工具 | 已覆盖工具数 / 岗位要求的工具总数 | 按数量算；同一工具被多门课提到**只计一次** |
| 通用技能 | Σ 已覆盖技能的 IM / Σ 全部所需技能的 IM | 按 O*NET 重要度加权；只计 IM 可用的记录 |
| 知识领域 | 同通用技能，按 IM 加权 | 单列展示 |
| 待核实 | IM 不可用的记录不参与统计，界面标「待核实」 | 证据不足的课程被排除并显示原因 |

工具范围默认只取高需求（`In Demand = Y`），页面可切换“全部工具”；可勾选“允许用补充材料”对比证据口径。

### 运行与验收

```bash
python -m pip install streamlit "networkx>=3,<4"
python -m streamlit run app.py                      # 浏览器打开单页原型
python -m unittest gap_analysis.test_coverage -v    # 8 条数据层测试
python -m gap_analysis.architecture                 # 重新生成架构图
```

架构图：[processed_data/architecture/architecture.png](processed_data/architecture/architecture.png)，标出资料 → 清洗 → 建图 → 查询 → 指标/推荐 → 展示每一层的输入输出。

| 交付物 | 存储路径 |
|---|---|
| 指标计算代码 | [`gap_analysis/__init__.py`](gap_analysis/__init__.py)（`coverage` / `compare` / `recommend_courses` / `explain_coverage`） |
| 演示原型 | [`app.py`](app.py)（Streamlit 单页，三标签页） |
| 测试 | [`gap_analysis/test_coverage.py`](gap_analysis/test_coverage.py)（8 条，全部通过） |
| 架构图 | [`processed_data/architecture/architecture.png`](processed_data/architecture/architecture.png) |
| 手算核对与说明 | [`gap_analysis/README.md`](gap_analysis/README.md) |

### 演示结果（商业智能分析师 `15-2051.01`，仅高需求工具）

| 场景 | 软件工具 | 通用技能（IM 加权） | 知识领域 |
|---|---|---|---|
| 默认必修课 | 0 / 14 = **0.0%** | 22.01 / 89.89 = **24.5%** | 3 / 33 = 15.5% |
| 加选 AI3613《数据库原理》 | 1 / 14 = **7.1%**（补上 SQL） | 24.5% | 15.5% |
| 再加 CS3319《数据科学基础》 | 2 / 14 = **14.3%**（补上 Python；SQL 只计一次） | 25.13 / 89.89 = **28.0%** | 15.5% |

两点需要说明：21 门必修课中只有 4 门有可回查的课程材料，其余 17 门被标为待核实/补充材料待核而不计入——所以工具覆盖 0% 是证据口径的结果，不是计算错误；界面里“允许用补充材料”的开关能把它变成有记录覆盖（例如 SE2321 的说明提到 SQL）。
