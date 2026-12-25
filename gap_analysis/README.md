# 任务 D · 差距分析与系统集成

## 这个模块做什么

任务 D 把 A（职业数据）、B（课程标注）、C（本体与图谱）的成果组装成**能算、能看、能解释**的演示：

1. **两种覆盖率**：软件工具按数量算，通用技能按重要度（IM）加权算；
2. **缺口与推荐**：缺口 = 职业要求 − 已选课程覆盖；沿缺口反查能补的选修课，带大纲原文；
3. **选课前后的变化**：勾一门课，看覆盖率从多少变多少；
4. **单页界面**：`app.py`，选职业 → 已修课程 → 覆盖率 → 缺口 → 推荐 → 前后对比。

## 文件

| 文件 | 内容 |
|---|---|
| `gap_analysis/__init__.py` | 覆盖率计算 `coverage`、前后对比 `compare`、推荐 `recommend_courses`、覆盖明细 `explain_coverage` |
| `app.py` | Streamlit 单页演示原型 |
| `gap_analysis/test_coverage.py` | 数据层回归测试（8 条） |
| `gap_analysis/architecture.py` | 生成架构图 → `processed_data/architecture/architecture.png` |

## 运行

```bash
python -m pip install streamlit "networkx>=3,<4"
python -m streamlit run app.py            # 打开浏览器看演示
python -m unittest gap_analysis.test_coverage -v   # 跑测试
python -m gap_analysis.architecture       # 重新生成架构图
```

## 覆盖率怎么算

- **软件工具**：`已覆盖的高需求工具数 / 岗位要求的高需求工具总数`。同一工具被多门课提到只计一次。
- **通用技能**：`Σ(已覆盖技能的 IM) / Σ(全部所需技能的 IM)`，只计 IM 可用的记录；不可用标为“待核实”。
- **知识领域**：同通用技能，按 IM 加权。
- 工具范围默认只取高需求（In Demand = Y），界面可切换“全部工具”。

## 手算核对（商业智能分析师 15-2051.01，仅高需求工具）

| 步骤 | 数值 |
|---|---|
| 岗位要求的高需求工具数 | 14 |
| 必修课已覆盖的高需求工具 | 0 → 覆盖率 **0 / 14 = 0.0%** |
| 加选《AI3613 数据库原理》后 | 补上 SQL（1/14 = **7.1%**） |
| 再加《CS3319 数据科学基础》 | 补上 Python，**SQL 只计一次** → 2/14 = **14.3%** |
| 必修课已覆盖的通用技能 IM 之和 | 22.01 / 89.89 → **24.5%** |
| 加选两门后通用技能加权覆盖率 | 25.13 / 89.89 → **28.0%**（新增 1 项技能 Systems Analysis，IM +3.12） |

软件工具覆盖率 0% 的原因：21 门必修课中只有 4 门有可回查的课程材料，其余 17 门（如 SE2321 互联网应用开发技术）证据不足，被排除并标注原因。这是“证据敏感性”的直接体现，不是计算错误。

## 测试覆盖了什么

- 工具按数量算、技能按重要度加权；
- 同一能力多门课覆盖只计一次；
- 选课前后的对比与“补上的能力”；
- 证据不足的课程被排除并给出原因（`excluded`）；
- 一门课都不选时覆盖率为 0、不报错；
- 推荐的选修课必须带大纲原文与链接；
- 覆盖明细能对应到课程原文。

## 验收记录（D 自查）

- 数据层测试：`python -m unittest gap_analysis.test_coverage -v`，8 条通过；C 的 `python -m unittest knowledge_graph.test_queries`，4 条通过。
- 原型交互（Streamlit AppTest）：默认商业智能分析师 + 全部必修课 → 三个指标（通用技能 24.5% / 软件工具 0.0% / 知识领域 15.5%）；勾选 AI3613 → 软件工具 7.1%；再勾 CS3319 → 14.3%。全程无异常。
- 手算核对：按 A 的职业数据与 B 的课程表各手算一次，结果与程序一致（见上表）。
- 证据边界：证据不足课程在 `excluded` 中显示原因（待核实 / 补充材料待核），不计覆盖率；界面“允许补充材料”可对比。
- 同学试用：说明“选职业 → 看缺口 → 勾选修课 → 看前后对比”四步，如果同学能照此说出推荐理由即通过；记录在交付时补。

## 依赖与更新

- 全部查询调用 C 的 `knowledge_graph` 接口，不重新构图；A/B 数据更新后：先跑 notebook → `python -m knowledge_graph.build` → 重新跑 `python -m unittest gap_analysis.test_coverage` 确认演示数字仍一致。
- 课程材料更新时按 B 的复核结果更新，再重跑 `gap_analysis` 的测试与 `app.py` 的示例路径。

- 所有查询都调用 C 的 `knowledge_graph` 接口（`load_graph / requirements / gaps / recommend`），不重新构图。
- 若 A/B 的数据更新：先在 notebook 重跑 → `python -m knowledge_graph.build` → 重新跑 `python -m unittest gap_analysis.test_coverage` 确认覆盖率示例仍一致。
- 课程大纲更新后，与 B 约定谁核实反馈、谁更新数据；更新后重跑三个演示确认前后对比仍符合新材料。
