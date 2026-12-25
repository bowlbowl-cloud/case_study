"""Render the selected 16-node explanation with a local Chinese font."""
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

from . import OUTPUT, load_graph, gaps


def main():
    fonts = {font.name for font in font_manager.fontManager.ttflist}
    choices = ["Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "SimHei", "Source Han Sans SC"]
    font = next((name for name in choices if name in fonts), None)
    if not font:
        raise RuntimeError("请先安装中文字体，如 Noto Sans CJK SC")
    plt.rcParams["font.family"] = font
    graph = load_graph()
    soc = "15-2051.01"
    job = "Occupation:" + soc
    diff = gaps(graph, soc, in_demand_only=True)
    ink, gray, teal, orange = "#142F46", "#50687C", "#00796C", "#A84A12"
    fig = plt.figure(figsize=(16, 9), dpi=120)
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 1600), ylim=(900, 0))
    ax.axis("off")

    def text(x, y, label, size=14, color=ink, align="center", bold=False):
        ax.text(x, y, label, fontsize=size, color=color, ha=align, va="center",
                weight="bold" if bold else "normal")

    def box(x, y, width, height, fill, stroke):
        ax.add_patch(FancyBboxPatch((x-width/2, y-height/2), width, height,
                     boxstyle="round,pad=0,rounding_size=11", fc=fill, ec=stroke, lw=1.1))

    text(50, 53, "商业智能分析师需要 SQL，哪些选修课有教学依据？", 24, align="left", bold=True)
    text(50, 104, "上海交通大学软件工程 2024 级    /    仅计课程组材料    /    软件工具限 O*NET 高需求项",
         13, gray, "left")
    ax.plot([50, 1550], [139, 139], color="#D3DFE6")
    for x, title in [(177, "职业背景与招聘样本"), (550, "目标职业"),
                     (977, "岗位要求（节选）"), (1397, "课程证据（节选）")]:
        text(x, 176, title, 14, gray, bold=True)

    positions = {}
    def card(key, x, y, width, title, note, style="neutral"):
        colors = {
            "neutral": ("#F3F7FA", "#CFDCE6", ink, gray),
            "job": (ink, ink, "white", "#D9EAF6"),
            "gap": ("#FFF3E7", "#F2BE92", orange, orange),
            "covered": ("#E8F7F2", "#9ED7CB", teal, teal),
        }
        fill, border, top, bottom = colors[style]
        positions[key] = (x, y, width)
        box(x, y, width, 76, fill, border)
        text(x, y-13, title, 14, top, bold=True)
        text(x, y+16, note, 11.5, bottom)

    def arrow(start, end, label="", color=gray, fraction=0.47):
        if not graph.has_edge(start, end):
            raise ValueError(f"Missing case relation {start} -> {end}")
        x1, y1, w1 = positions[start]
        x2, y2, w2 = positions[end]
        sign = 1 if x2 > x1 else -1
        x1 += sign * w1/2
        x2 -= sign * w2/2
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", color=color,
                     mutation_scale=14, linewidth=1.6, zorder=0))
        if label:
            ax.text(x1+(x2-x1)*fraction, y1+(y2-y1)*fraction, label, color=color,
                    fontsize=11, va="center", ha="center", bbox=dict(fc="white", ec="none", pad=1.6))

    card(job, 550, 494, 230, graph.nodes[job]["label"], soc, "job")
    card("Direction:数据", 177, 264, 254, "数据", "职业方向")
    card("Posting:JD007", 177, 410, 254, "数据分析师 · JD007", "原文提及 SQL 多表关联")
    card("Task:16139", 177, 578, 254, "维护商业智能工具", "工作任务 16139（节译）")
    pct = graph[job]["Education:RL-6"]["percentage"]
    card("Education:RL-6", 177, 724, 254, "学士学位", f"教育调查占比 {pct}%")
    arrow("Direction:数据", job, "包含")
    arrow("Posting:JD007", job, "对应")
    arrow(job, "Task:16139", "执行")
    arrow(job, "Education:RL-6", "学历")

    sql = "Tool:structured query language sql"
    for key, label, y in [
        ("Skill:2.B.4.g", "系统分析", 250), (sql, "SQL", 345), ("Tool:python", "Python", 440),
        ("Skill:2.B.3.e", "编程", 548), ("Skill:2.A.1.c", "写作", 643), ("Skill:2.A.1.e", "数学", 738)
    ]:
        kind = graph.nodes[key]["kind"]
        missing = key in diff["missing"][kind]
        metric = "高需求工具" if kind == "Tool" else f"IM {graph[job][key]['im']:.2f}"
        status = "待补" if missing else "已覆盖"
        card(key, 977, y, 224, label, f"{metric}  ·  {status}", "gap" if missing else "covered")
        arrow(job, key, "使用" if kind == "Tool" else "需要", orange if missing else teal, 0.68)

    for code, y, targets in [
        ("AI3613", 265, ["Skill:2.B.4.g", sql]), ("CS3319", 423, [sql, "Tool:python"]),
        ("CS1501", 548, ["Skill:2.B.3.e"]), ("SE2303", 643, ["Skill:2.A.1.c"]),
        ("MATH1207", 738, ["Skill:2.A.1.e"])
    ]:
        course = "Course:" + code
        attrs = graph.nodes[course]
        card(course, 1397, y, 306, attrs["label"], code + "  ·  " + attrs["requirement"])
        for target in targets:
            arrow(course, target, "提及" if target.startswith("Tool:") else "培养")

    ax.plot([50, 1550], [801, 801], color="#D3DFE6")
    text(50, 834, "SQL 的两条证据", 14, ink, "left", True)
    text(260, 834, "AI3613 讲授计划列出 SQL Part I，CS3319 课程介绍列出 Python 编程、数据库及 SQL 语言。", 13, ink, "left")
    text(50, 872, "待补表示当前必修课材料未见覆盖。教学内容与学生熟练程度需分别核实，交叉选修资格以培养计划为准。", 12, gray, "left")
    fig.savefig(OUTPUT / "case.png", dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    main()
