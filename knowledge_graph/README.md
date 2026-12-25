# 任务 C · 从岗位要求追溯选课依据

[本体与约束](ontology.ttl) · [图谱数据](../processed_data/knowledge_graph/) · [三次查询结果](../processed_data/knowledge_graph/queries.json) · [答辩图原图](../processed_data/knowledge_graph/case.png)

## 研究问题与设计

学生想做商业智能分析，必修课已经覆盖了哪些岗位要求？还有哪些要求在课程材料中找不到？哪些选修课能补上？如何从一条推荐查回岗位记录和课程原文？

本体将职业需求和课程内容分别记录在有向边上，两端共享同一套技能、工具和知识编号。职业方向、职业、任务、教育要求、招聘样本和课程与这三类能力合计构成 **9 类实体、12 种关系**。例如，SQL 在全图只有一个工具节点。不同职业对 SQL 的需求标记保存在各自的使用关系上，每门课提到 SQL 的语境也各自保留。这样既能查询某个岗位需要哪些工具，也能沿反向关系找出提及这些工具的课程。

### 本体结构图

![本体结构图，9 类实体通过 12 种有向关系相连](../processed_data/knowledge_graph/ontology.png)

从“职业”沿“使用”找到软件工具，再逆着“提及或使用”找到课程。招聘样本通过“对应”连接职业，橙色箭头标出可供对照的招聘信息。图中英文类名与 [ontology.ttl](ontology.ttl) 一致。更新本体后，在仓库根目录运行 `python -m knowledge_graph.ontology_figure` 可重新生成该图。

### 图谱实例与推荐路径

图谱使用 NetworkX 有向图，包含 **1,641 个节点和 6,777 条边**。职业侧来自 O*NET 31.1 的 20 个职业，另有 32 条招聘样本用于对照。课程侧来自上海交通大学 2024 级软件工程培养计划。37 门课程中有 25 门能回查材料，形成 62 条技能、25 条工具和 41 条知识关系。其余 12 门仅在课程目录中保留，包含课号冲突的 SE3356。

![商业智能分析师的 SQL 推荐路径，节选 16 个实体](../processed_data/knowledge_graph/case.png)

## 三个查询与一次选课推理

本例固定职业 `15-2051.01`，工具取 `In Demand = Y`。技能与知识分别使用可用的重要度记录。课程仅取“课程组材料”。下表的原始记录编号从 CSV 表头为 1 开始计数。完整输入表路径和版本摘要见 [manifest.json](../processed_data/knowledge_graph/manifest.json)。

| 查询 | 使用的记录与路径 | 本次结果 | 解释边界 |
|---|---|---|---|
| Q1 职业有哪些要求？ | 从 occupations:8 出发，沿 performs、requires、uses、involves、education 查询。skills:198 为批判性思维，software_tools:4435 为 SQL | 17 项任务、35 项技能、14 项高需求工具、33 项知识和 13 条教育及证书记录。批判性思维 IM 3.88、LV 4.25 | 该职业共列 203 个工具。14 是筛选后的工具数。教育类别是调查分布 |
| Q2 必修课覆盖了什么？ | 沿课程的 develops、mentions、covers 取并集，再与 Q1 分类别求交集和差集。course_skills:8、28 同时连接批判性思维 | 21 门必修课中 4 门有课程组材料。覆盖 7 项技能、0 项高需求工具、3 项知识。对应的材料缺口为 28、14、30 | 其余 17 门必修的证据不足或仅有补充材料。0 项指所选口径下无交集，不能据此判断学生掌握程度 |
| Q3 哪些选修能补 SQL？ | 从 SQL 反查 mentions 的起点，匹配 course_tools:2、5，再查 courses:2、8 提取原文和定位 | 在全部 6 门候选中，AI3613 和 CS3319 均涉及 SQL。前者还关联系统分析，后者还提到 Python | 两门均为交叉选修，需核实选课资格和实际训练深度。候选按课程编号展示 |

**推荐的推理过程。** 职业表将 SQL 标为高需求，招聘样本 JD007 也提到多表关联。首先确认 SQL 属于职业要求，然后检查有课程组材料的已选课中能否找到通向同一工具的边。若找不到，便将 SQL 记为当前材料下的缺口。最后沿 SQL 节点的入边反查未选的方向限选、交叉选修，保留每条匹配的职业与课程证据。缺口和候选均为查询时推导的结论。JD007 只作对照，不增加职业需求项。[招聘原文](https://www.zhaopin.com/jobdetail/CC000544460J40829831716.htm)

AI3613《数据库原理》的讲授计划列出 “SQL: Part (I)”。CS3319《数据科学基础》的介绍写有“Python编程、数据库及SQL语言”。选择 AI3613 后，CS3319 能新增的高需求工具只剩 Python。两门都选时，高需求工具覆盖数从 0 变为 2，SQL 只计一次。两段材料都不足以确认学生能独立完成多表关联。[AI3613 讲授安排](https://basics.sjtu.edu.cn/~qyin/teaching/db2024/index.html) · [CS3319 课程介绍](https://faculty.sjtu.edu.cn/zhengweilong/zh_CN/skxx/597373/content/415964.htm)

**证据敏感性。** 若纳入补充材料，必修课 SE2321 的项目脚本或答辩记录也提到 SQL，SQL 便从缺口变为有记录覆盖。使用工具可能代表讲授、实验环境或个人项目，界面应同时展示 `context`。当前技能标注仍待 A 独立复核。图谱中“待独立标注”保留 B 的映射，分歧出现后仅保留一致或裁决采纳的关系。

## 原表字段与图谱对照

[职业侧输入 A](../processed_data/O_NET_processed_data/business_data/) 和 [课程侧输入 B](../processed_data/course_data/) 的键均按字符串处理。节点 ID 由类型、冒号和原键组成，例如 `Occupation:15-2051.01` 与 `Tool:structured query language sql`。每条边的 `ref` 可定位到来源表与记录。共享的课程原文存于课程节点，构图逐条核对课程边与节点的原文、定位、状态和链接。

| 输入表 | 起点与原列 | 关系 | 终点与原列 | 关系或节点属性 |
|---|---|---|---|---|
| A occupations | Direction_ZH → Direction | includes | O*NET-SOC Code → Occupation | Title_ZH、Title、Description |
| A tasks | 职业编码 | performs | Task ID → Task | Task、Task Type、重要度、相关性及状态 |
| A skills | 职业编码 | requires | Element ID → Skill | Element Name、importance_value → im、level_value → lv 及各自状态 |
| A software_tools | 职业编码 | uses | Tool Key → Tool | Workplace Example、In Demand → in_demand、Hot Technology、Element ID |
| A knowledge | 职业编码 | involves | Element ID → Knowledge | Element Name、IM、LV 和可用状态 |
| A education、education_certifications | 职业编码 | education | RL 类别或证书 Element ID → Education | 可用比例或重要度、日期、状态。RL 10 和 11 的描述随年份变化，原文随边保留 |
| B courses | Course ID → Course | 课程节点 | — | 名称、模块、选课属性、学期、学分、Status、Source、Evidence、Locator、Source URL、Plan URL |
| B course_skills、review_comparison | Course ID | develops | Element ID → Skill | Rationale、Comparison、Decision、Reason 和复核记录编号 |
| B course_tools、local_tools | Course ID | mentions | Tool Key → Tool | Mention、Context。LOCAL 编号只用于本地词表 |
| B course_knowledge | Course ID | covers | Element ID → Knowledge | Rationale |
| B job_postings | JD ID → Posting | mapsTo | 职业编码 → Occupation | Job Title、Evidence、Source URL、Collected |
| B job_skills | JD ID | citesSkill | Element ID → Skill | Anchor |
| B job_tools | JD ID | citesTool | Tool Key → Tool | Mention |

## 校验和更新

构图时检查主键、引用、重复边、关系起终点类型和课程证据。RDFLib 将图的节点类型、编号、关系、原文与链接投影到 RDF，pySHACL 按本体检查职业码格式和方向唯一性、关联课程的原文与链接、招聘样本的职业唯一性。校验通过后才写出数据。当前结果为 `Conforms: True`。缺失或抑制的分数保留为空，重要度不可用的项目进入 `unknown`。

课程大纲更新时，先由 B 复核原句、定位和来源，再按课程编号重查涉及的技能、工具和知识三类边。技能分歧需更新复核和裁决记录。若 O*NET 换版，应核对 SOC、Element ID、Tool Key 和评分状态。重跑 A/B 相应单元后重建图谱，检查查询结果与示例图是否仍符合新材料。复现与调用命令见[项目说明](../README.md)。
