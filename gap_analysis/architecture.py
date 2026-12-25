"""绘制任务 D 的架构图（资料 -> 清洗 -> 建图 -> 查询 -> 展示）。

Run from repo root:  python -m gap_analysis.architecture
Output: processed_data/architecture/architecture.png
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parents[1] / "processed_data" / "architecture"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["PingFang SC", "Heiti SC", "STHeiti", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False


def box(ax, x, y, w, h, title, sub, color, tsize=10.5, ssize=8.0):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.10",
                                linewidth=1.2, edgecolor=color, facecolor=color + "1a"))
    ax.text(x + w / 2, y + h * 0.64, title, ha="center", va="center", fontsize=tsize, weight="bold")
    ax.text(x + w / 2, y + h * 0.28, sub, ha="center", va="center", fontsize=ssize, color="#444")


def arrow(ax, x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", lw=1.4, color="#555", shrinkA=0, shrinkB=0))


def main():
    fig, ax = plt.subplots(figsize=(13.2, 7.6))
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0, 7.6)
    ax.axis("off")

    ax.text(0.2, 7.25, "任务 D 综合技术架构：从资料到决策", fontsize=14, weight="bold")

    # ---- 第一行：数据来源（三列，互不重叠） ----
    src = [("O*NET 数据库", "20 个职业\n任务 / 技能 / 工具 / 知识", 0.2, 3.2),
           ("培养计划 + 课程材料", "37 门课程\n大纲原文 / 链接", 4.0, 3.2),
           ("国内招聘 JD", "32 条\n岗位要求原文", 7.8, 3.2)]
    for title, sub, x, w in src:
        box(ax, x, 5.75, w, 0.95, title, sub, "#2f6fb0")

    # ---- 第二行：A / B ----
    box(ax, 0.2, 4.4, 3.6, 0.95, "A 职业数据处理", "清洗、整合、审计\n-> business_data/*.csv", "#3d8a5a")
    box(ax, 4.0, 4.4, 3.6, 0.95, "B 课程与能力标注", "课程-技能/工具/知识映射\n+ JD 对照", "#3d8a5a")
    arrow(ax, 1.8, 5.75, 1.8, 5.37)
    arrow(ax, 5.6, 5.75, 5.6, 5.37)
    arrow(ax, 9.4, 5.75, 8.2, 5.37)

    # ---- 第三行：C ----
    box(ax, 0.2, 3.05, 3.6, 0.95, "C 本体 + 知识图谱", "9 类实体 · 12 种关系 · SHACL 校验\n1641 节点 / 6777 边", "#8a5a9a")
    box(ax, 4.0, 3.05, 3.6, 0.95, "图谱查询接口", "load_graph / requirements\n/ gaps / recommend", "#8a5a9a")
    arrow(ax, 2.0, 4.4, 2.0, 4.02)
    arrow(ax, 3.8, 3.52, 4.0, 3.52)

    # ---- 第四行：D ----
    box(ax, 0.2, 1.7, 3.6, 0.95, "D 指标计算", "覆盖率：工具按数量\n技能按 IM 加权", "#c07a1c")
    box(ax, 4.0, 1.7, 3.6, 0.95, "D 选课推荐", "沿缺口反查选修课\n带大纲原文与链接", "#c07a1c")
    arrow(ax, 2.0, 3.05, 2.0, 2.67)
    arrow(ax, 5.8, 3.05, 5.8, 2.67)

    # ---- 第五行：展示 ----
    box(ax, 0.2, 0.15, 7.4, 0.75, "Streamlit 单页演示",
        "选职业 -> 已修课程 -> 覆盖率 -> 缺口 -> 推荐 -> 前后对比  |  app.py", "#c0392b", tsize=10.5, ssize=7.8)
    arrow(ax, 2.0, 1.7, 2.0, 0.9)
    arrow(ax, 5.8, 1.7, 5.8, 0.9)

    # ---- 右侧说明 ----
    ax.text(8.3, 3.7, "输入 / 输出", fontsize=10, weight="bold")
    notes = [
        "每条边带 ref，可回查来源表",
        "课程边存原文、定位与链接",
        "缺口 = 职业要求 − 已选课程覆盖",
        "工具范围：全部 / 仅高需求",
        "证据不足的课程标“待核实”",
    ]
    for i, note in enumerate(notes):
        ax.text(8.3, 3.3 - i * 0.34, "· " + note, fontsize=8.2, color="#333")

    fig.tight_layout()
    fig.savefig(OUT / "architecture.png", dpi=170)
    print("saved", OUT / "architecture.png")


if __name__ == "__main__":
    main()
