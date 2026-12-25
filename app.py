"""任务 D · 课程-岗位技能差距分析与选课推荐（Streamlit 单页原型）

运行：
    python -m pip install streamlit "networkx>=3,<4"
    python -m streamlit run app.py

数据全部来自任务 C 的知识图谱（processed_data/knowledge_graph），不重新构图。
页面流程：选择目标职业 -> 输入已修课程 -> 查看需求与覆盖 -> 识别缺口
          -> 推荐选修课 -> 对比选课前后的覆盖率。
"""
from functools import lru_cache

import streamlit as st

from knowledge_graph import load_graph
from gap_analysis import (
    CAPABILITY_LABELS,
    CAPABILITY_ORDER,
    compare,
    coverage,
    explain_coverage,
    recommend_courses,
)

st.set_page_config(page_title="课程-岗位技能差距分析", layout="wide")


@lru_cache(maxsize=1)
def get_graph():
    return load_graph()


def pct(value):
    return "—（无可用数据）" if value is None else f"{value:.1%}"


def bar(value):
    return 0.0 if value is None else min(max(value, 0.0), 1.0)


def occupation_options(graph):
    rows = []
    for _, data in graph.nodes(data=True):
        if data["kind"] == "Occupation":
            rows.append((data["key"], f"{data['label']}（{data['key']}）"))
    return sorted(rows)


def course_options(graph):
    rows = []
    for code, meta in graph.graph["courses"].items():
        node = graph.nodes.get("Course:" + code)
        status = meta.get("status") or (node or {}).get("status") or ""
        label = f"{code} {meta['name']} · {meta.get('requirement', '')}"
        if status and status != "课程组材料":
            label += f"（{status}）"
        rows.append((code, label))
    return sorted(rows)


def main():
    graph = get_graph()
    occs = occupation_options(graph)
    courses = course_options(graph)

    st.title("课程-岗位技能差距分析")
    st.caption("基于知识图谱 · 任务 D 演示原型")

    # ---------- 侧边栏：三个输入 ----------
    with st.sidebar:
        st.header("输入")
        soc = st.selectbox("目标职业", [k for k, _ in occs],
                           format_func=dict(occs).get, index=0)

        st.subheader("已修课程")
        default_codes = [code for code, meta in graph.graph["courses"].items()
                         if meta.get("requirement") == "必修"]
        picked = st.multiselect(
            "默认是全部必修课，可增删（勾选后点下方按钮计算）",
            [c for c, _ in courses],
            default=default_codes,
            format_func=dict(courses).get,
        )

        st.subheader("工具范围")
        in_demand_only = st.checkbox("只看高需求工具（In Demand）", value=True,
                                     help="软件工具只统计 O*NET 标为高需求的条目")

        st.subheader("补充材料")
        include_supplement = st.checkbox("允许用补充材料（待核）", value=False,
                                         help="勾选后把“补充材料待核”的课程也计入覆盖")

        run = st.button("开始分析", type="primary", width="stretch")

    if not run and "done" not in st.session_state:
        st.info("请在左侧选择职业与课程，然后点击“开始分析”。")
        return

    if run:
        st.session_state["done"] = True
        st.session_state["soc"] = soc
        st.session_state["picked"] = picked
        st.session_state["in_demand_only"] = in_demand_only
        st.session_state["include_supplement"] = include_supplement

    soc = st.session_state.get("soc", soc)
    picked = st.session_state.get("picked", picked)
    in_demand_only = st.session_state.get("in_demand_only", in_demand_only)
    include_supplement = st.session_state.get("include_supplement", include_supplement)

    _render(graph, soc, picked, in_demand_only, include_supplement)


def _render(graph, soc, picked, in_demand_only, include_supplement):
    from knowledge_graph import requirements

    occ = graph.nodes["Occupation:" + soc]
    st.subheader(f"目标职业：{occ['label']}　{soc}")
    if occ.get("title"):
        st.caption(occ["title"])

    facts = requirements(graph, soc, in_demand_only=in_demand_only)
    cov = coverage(graph, soc, picked, in_demand_only=in_demand_only,
                   include_supplement=include_supplement)

    # ---------- 顶部指标 ----------
    cols = st.columns(3)
    for col, kind in zip(cols, CAPABILITY_ORDER):
        s = cov["summary"][kind]
        col.metric(CAPABILITY_LABELS[kind], pct(s["rate"]),
                   f"{s['count']['covered']} / {s['count']['total']}")

    st.divider()

    # ---------- 三个标签页 ----------
    tab1, tab2, tab3 = st.tabs(["① 职业需求", "② 已选课程覆盖了什么", "③ 缺口与选课推荐"])

    with tab1:
        st.markdown("职业要求的技能、软件工具和知识领域（按重要度排序）。")
        c1, c2, c3 = st.columns(3)
        for col, kind in zip((c1, c3), ("Skill", "Knowledge")):
            with col:
                rows = [{"能力": f["label"], "重要度 IM": f.get("im"), "等级 LV": f.get("lv")}
                        for f in facts[kind]]
                st.markdown(f"**{CAPABILITY_LABELS[kind]}（{len(rows)}）**")
                st.dataframe(rows, width="stretch", height=320)
        with c2:
            tools = [{"工具": t["label"], "高需求": "是" if t.get("in_demand") == "Y" else "否"}
                     for t in facts["Tool"]]
            st.markdown(f"**{CAPABILITY_LABELS['Tool']}（{len(tools)}）**")
            st.dataframe(tools, width="stretch", height=320)
        with st.expander("查看工作任务与教育要求"):
            st.markdown(f"**工作任务 {len(facts['Task'])} 项**")
            st.dataframe([{"任务": t["label"]} for t in facts["Task"]],
                         width="stretch")
            st.markdown(f"**教育要求 {len(facts['Education'])} 条**")
            st.dataframe([{"类别": e["label"], "描述": e.get("description", ""),
                           "比例/规模": e.get("percentage")} for e in facts["Education"]],
                         width="stretch")

    with tab2:
        st.markdown("已选课程覆盖了哪些岗位要求、依据是哪条课程材料。")
        excluded = cov["excluded"]
        if excluded:
            st.warning(f"以下 {len(excluded)} 门已选课程因证据不足未计入，请点开查看原因：")
            st.json(excluded)
        total = sum(len(cov["summary"][k]["covered"]) for k in CAPABILITY_ORDER)
        if total == 0:
            st.info("当前选课下，没有任何职业要求在课程材料中有依据。")
        for kind in CAPABILITY_ORDER:
            rows = explain_coverage(graph, soc, picked, kind, in_demand_only=in_demand_only)
            st.markdown(f"**{CAPABILITY_LABELS[kind]}**：{len(rows)} 条覆盖关系")
            if rows:
                st.dataframe(
                    [{"能力": r["capability"], "课程": f"{r['course_id']} {r['course']}",
                      "依据/理由": r["detail"], "课程原文": r.get("evidence", "")} for r in rows],
                    width="stretch")

    with tab3:
        rates = cov["summary"]
        st.markdown("#### 当前缺口")
        gap_rows = []
        for kind in CAPABILITY_ORDER:
            for cap_id in rates[kind]["missing"]:
                node = graph.nodes[cap_id]
                edge = graph["Occupation:" + soc][cap_id]
                gap_rows.append({
                    "类别": CAPABILITY_LABELS[kind],
                    "能力": node["label"],
                    "重要度 IM": edge.get("im"),
                    "高需求": edge.get("in_demand", ""),
                })
        if gap_rows:
            st.dataframe(gap_rows, width="stretch", height=260)
        else:
            st.success("当前选课下，所选口径的岗位要求已全部被课程材料覆盖。")

        st.markdown("#### 可选选修课（能补当前缺口）")
        recs = recommend_courses(graph, soc, picked, in_demand_only=in_demand_only,
                                 include_supplement=include_supplement)
        if not recs:
            st.warning("没有找到能补当前缺口的选修课。可尝试放宽工具范围，或把缺口列为“需项目/自学”。")
            return

        rec_by_code = {r["key"]: r for r in recs}
        st.dataframe(
            [{"课程编号": r["key"], "课程": r["label"], "选课属性": r["requirement"],
              "可补缺口": "、".join(m["label"] for m in r["matches"]),
              "推荐理由": r["reason"], "大纲原文": r.get("evidence", ""),
              "定位": r.get("locator", ""), "链接": r.get("url", "")} for r in recs],
            width="stretch")

        st.markdown("#### 选课前后的覆盖率变化")
        add = st.multiselect("勾选要追加的选修课（可多选，看效果）",
                             list(rec_by_code), format_func=lambda c: f"{c} {rec_by_code[c]['label']}")
        if add:
            cmp = compare(graph, soc, add, base=picked, in_demand_only=in_demand_only,
                          include_supplement=include_supplement)
            for kind in CAPABILITY_ORDER:
                b = cmp["before"]["summary"][kind]["rate"]
                a = cmp["after"]["summary"][kind]["rate"]
                delta = None if (a is None or b is None) else a - b
                st.metric(f"{CAPABILITY_LABELS[kind]}覆盖率", pct(a),
                          None if delta is None else f"{delta:+.1%}")
            st.markdown("**补上的能力**：")
            st.json({CAPABILITY_LABELS[k]: [graph.nodes[i]["label"] for i in v]
                     for k, v in cmp["gained"].items()})
            st.markdown("**补完之后还剩什么缺口**：")
            st.json({CAPABILITY_LABELS[k]: [graph.nodes[i]["label"]
                                          for i in cmp["after"]["summary"][k]["missing"]]
                     for k in CAPABILITY_ORDER})
        else:
            st.caption("勾选上方任意一门选修课，这里会显示覆盖率从多少变成多少。")


if __name__ == "__main__":
    main()
