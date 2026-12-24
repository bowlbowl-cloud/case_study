# 基于知识图谱的职业能力需求与课程培养差距分析及决策支持

——以计算机与数字技术类职业为例

## 一、任务 A：数据处理与成果交接（已完成）

从 O*NET 31.1 数据库中选取了开发、数据、系统分析与运维、数据库、测试、安全 6 个方向的 20 个职业，整理了“职业方向、职业、技能、软件工具、工作任务、知识领域、教育要求”等核心实体及其相关属性。

在 `O_NET_data_preparation.ipynb` 中完成数据审计、清洗、整合与可视化，比较分析了不同方向和职业在技能、软件工具及知识需求上的共性与差异。

| 数据成果 | 存储路径 | 后续用途 |
| --- | --- | --- |
| 8 张业务数据表 | `O_NET_processed_data/business_data/` | 课程能力标注、本体设计、知识图谱构建 |
| 10 张分析与审计表 | `O_NET_processed_data/analysis_audit/` | 数据质量说明、分析结果复核 |
| 任务 A 生成的 6 张图 | `O_NET_processed_data/figures/` | 报告撰写及 PPT 展示 |

### Notebook 环境配置与运行

1. **打开项目**　用 VS Code 打开仓库根目录，确认其中包含 `O_NET_data_preparation.ipynb`、`selected_occupations.csv` 和存放 13 张原始 CSV 表的 `O_NET_raw_data/`。
2. **安装依赖**　安装 Python 3 和 VS Code 的 Python、Jupyter 扩展。在该目录的终端中运行以下命令（本地验证环境为 macOS、Python 3.15.2）。

   ```bash
   python3 -m venv .venv
   .venv/bin/python -m pip install numpy pandas matplotlib ipython ipykernel
   ```

3. **运行分析**　打开 Notebook，点击右上角 **Select Kernel（选择内核）**，选择 `.venv` 中的 Python，点击 **Run All（全部运行）**。运行结束后，`O_NET_processed_data/` 下应生成任务 A 的 18 张 CSV 表和 6 张图，以及下文任务 B 的课程与招聘成果。

> Windows 用户可在 PowerShell 中运行以下命令完成第 2 步。

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install numpy pandas matplotlib ipython ipykernel
```

## 二、任务 B：课程数据获取与能力标注（已完成）

[Notebook](O_NET_data_preparation.ipynb) 的任务 B 接在任务 A 之后。按[四人分工第 3 页](Case%20Study%20四人小组任务分工（总览与个人任务）.pdf)整理了课程证据、国内招聘样本、职业对照及报告内容。**B 侧数据与程序已完成，A 同学的独立标注和双方分歧裁决尚待进行。**

以[上海交通大学 2024 级软件工程培养计划](https://mentor.sjtu.edu.cn/jwc/plans/view/161DAD0CE06506A8E065F8163EE1DCCC/?list_college=&list_grade=2024&list_keyword=&list_page=2)为准，选取 37 门课程。25 门有可追溯的教学或实践材料，生成 62 条技能、25 条工具和 41 条知识关系。11 门缺少可用教学内容，另有 1 门课号冲突，这 12 门保留在课程表中，不参与图谱关联。课程组材料、同名旧大纲、合作课程与学生项目分开记录。方向限选及交叉模块须按培养计划核实，不能假设一名学生可以修读全部课程。

### 运行与数据交接

保留 [course_sources](course_sources/) 下的培养计划摘录、B 标注、32 条智联招聘样本及两张人工复核输入表。使用上文环境从项目根目录运行整本即可，无需联网。已有任务 A 业务表时，也可从任务 B 首个代码单元运行至末尾。输出位于 [O_NET_processed_data/course_data](O_NET_processed_data/course_data/)，共 14 张 CSV 和 2 张 PNG。

| 文件 | 用途与连接方式 |
|---|---|
| [courses.csv](O_NET_processed_data/course_data/courses.csv) | 以 Course ID 为主键，含学分、学期、模块、课程目标、原句、出处和核实状态 |
| [course_skills.csv](O_NET_processed_data/course_data/course_skills.csv)、[course_knowledge.csv](O_NET_processed_data/course_data/course_knowledge.csv) | 按 Course ID 和 Element ID 连接课程与任务 A 的技能、知识，保留映射理由 |
| [course_tools.csv](O_NET_processed_data/course_data/course_tools.csv)、[local_tools.csv](O_NET_processed_data/course_data/local_tools.csv) | 用 Tool Key 连接工具。LOCAL 编号仅用于 A 子集之外的工具，Context 区分讲授、实验环境和项目实现 |
| [job_postings.csv](O_NET_processed_data/course_data/job_postings.csv)、[job_skills.csv](O_NET_processed_data/course_data/job_skills.csv)、[job_tools.csv](O_NET_processed_data/course_data/job_tools.csv) | 以 JD ID 回查学历、经验、原文、采集日与链接，以职业编码和能力键联合查询 IM、LV 或 In Demand |
| [tool_comparison.csv](O_NET_processed_data/course_data/tool_comparison.csv)、[evidence_sensitivity.csv](O_NET_processed_data/course_data/evidence_sensitivity.csv) | 对比岗位工具，检验纳入补充材料对交集的影响 |
| [course_audit.csv](O_NET_processed_data/course_data/course_audit.csv)、[review_materials.csv](O_NET_processed_data/course_data/review_materials.csv) | 逐课检查缺项，向 A 提供不含 B 技能答案的材料 |
| [review_comparison.csv](O_NET_processed_data/course_data/review_comparison.csv)、[review_agreement.csv](O_NET_processed_data/course_data/review_agreement.csv) | 逐项记录分歧和裁决，按课程计算 Jaccard 一致度，未提交时留空 |

### 可用于答辩的两个发现

- [课程技能分布图](O_NET_processed_data/course_data/B1_course_skills.png) 中，25 门有依据的课程里有 15 门涉及编程。面向 [JD007 数据分析师](https://www.zhaopin.com/jobdetail/CC000544460J40829831716.htm) 的多表关联要求，可查 [CS3319 教师介绍](https://faculty.sjtu.edu.cn/zhengweilong/zh_CN/skxx/597373/content/415964.htm)和 [AI3613 课程安排](https://basics.sjtu.edu.cn/~qyin/teaching/db2024/index.html)。两者均提及 SQL，具体练习难度仍须查作业。
- [岗位工具对照图](O_NET_processed_data/course_data/B2_job_tools.png) 中，6 条摘录出现 Python，所配职业均标为高需求。[JD009 数据工程师](https://www.zhaopin.com/jobdetail/CC508365830J40906712513.htm) 还要求 Flink，在 A 的工具子集中未找到。推荐时可单列岗位实践建议。样本来自按关键词检索的公开页面，反映选定摘录，不能外推市场比例。

### 组内复核

A 独立查阅 review_materials.csv 和任务 A 技能词表，在 [review_A.csv](course_sources/review_A.csv) 填写技能编号（多项用竖线隔开）、复核人和理由。重跑后按 review_comparison.csv 的“仅A”“仅B”回查原文，双方确认后在 [resolutions.csv](course_sources/resolutions.csv) 记录采纳或排除及原因。重新运行不会覆盖这两张人工输入表。用于正式认定前还须核实课程版本与个人实作。

## 三、后续工作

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
