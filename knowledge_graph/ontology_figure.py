"""Draw the class and property diagram directly from ontology.ttl."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from rdflib import Graph, Namespace, RDF, RDFS

from . import OUTPUT

KG = Namespace("urn:case-study:")
NAVY, TEAL, OCHRE, GRAY = "#142F46", "#00796C", "#A84A12", "#48657D"

# Centres in the 16:9 layout. The recruitment sample sits inside the
# occupation–skill–tool triangle so that its three links cross no other edge.
CENTRES = {
    "Direction": (165, 208), "Task": (165, 508), "Education": (165, 808),
    "Occupation": (510, 508), "Posting": (828, 368),
    "Skill": (1070, 208), "Tool": (1070, 508), "Knowledge": (1070, 808),
    "Course": (1450, 508),
}

# Anchor points on the source and target boxes, in domain-to-range order.
ANCHORS = {
    ("Direction", "Occupation"): ((280, 208), (442, 460)),
    ("Occupation", "Task"): ((409, 508), (280, 508)),
    ("Occupation", "Education"): ((442, 556), (280, 808)),
    ("Occupation", "Skill"): ((480, 460), (960, 190)),
    ("Occupation", "Tool"): ((611, 508), (960, 508)),
    ("Occupation", "Knowledge"): ((540, 556), (960, 808)),
    ("Posting", "Occupation"): ((736, 368), (584, 460)),
    ("Posting", "Skill"): ((900, 330), (1020, 256)),
    ("Posting", "Tool"): ((900, 406), (1020, 460)),
    ("Course", "Skill"): ((1400, 460), (1180, 208)),
    ("Course", "Tool"): ((1349, 508), (1180, 508)),
    ("Course", "Knowledge"): ((1400, 556), (1180, 808)),
}


def main():
    schema = Graph().parse(Path(__file__).with_name("ontology.ttl"), format="turtle")
    classes = set(schema.subjects(RDF.type, RDFS.Class))
    properties = set(schema.subjects(RDF.type, RDF.Property))
    if classes != {KG[key] for key in CENTRES}:
        raise ValueError("Update CENTRES for the classes in ontology.ttl")
    anchors = {(KG[start], KG[end]): points for (start, end), points in ANCHORS.items()}
    fonts = {font.name for font in font_manager.fontManager.ttflist}
    choices = ["Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "SimHei", "Source Han Sans SC"]
    font = next((name for name in choices if name in fonts), None)
    if not font:
        raise RuntimeError("请先安装中文字体，如 Noto Sans CJK SC")
    plt.rcParams["font.family"] = font
    fig = plt.figure(figsize=(16, 9))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 1600), ylim=(900, 0))
    ax.axis("off")

    ax.text(50, 57, "课程与岗位技能差距分析 · 本体结构图", fontsize=24,
            color=NAVY, weight="bold", va="center")
    ax.text(1550, 57, f"{len(classes)} 类实体   /   {len(properties)} 种关系", fontsize=15,
            color=TEAL, ha="right", va="center")
    ax.text(50, 107, "职业和课程通过通用技能、软件工具、知识领域相连。箭头从关系的起点指向终点。",
            fontsize=14, color=GRAY, va="center")
    ax.plot([50, 1550], [139, 139], color="#D3DFE6")

    for prop in sorted(properties):
        domain = schema.value(prop, RDFS.domain, any=False)
        target = schema.value(prop, RDFS.range, any=False)
        start, end = anchors.pop((domain, target))
        color = {KG.Course: TEAL, KG.Posting: OCHRE}.get(domain, GRAY)
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=17,
                                    color=color, linewidth=1.8, shrinkA=1, shrinkB=3))
        # Leave room for the posting box next to the occupation-to-skill link.
        fraction = 0.70 if prop == KG.requires else 0.50
        x = start[0] + fraction * (end[0] - start[0])
        y = start[1] + fraction * (end[1] - start[1])
        ax.text(x, y, str(schema.value(prop, RDFS.label)), va="center", ha="center",
                fontsize=13, color=color, bbox=dict(facecolor="white", edgecolor="none", pad=2.5))
    if anchors:
        raise ValueError(f"Relationships missing in ontology.ttl: {list(anchors)}")

    for key, (x, y) in CENTRES.items():
        width, height, fill, border, title, subtitle = 230, 96, "#F3F7FA", "#CFDCE6", NAVY, GRAY
        if key in {"Occupation", "Course"}:
            fill = border = NAVY if key == "Occupation" else TEAL
            width, title, subtitle = 202, "white", "#E2F1F5"
        elif key == "Posting":
            width, height, fill, border, title = 184, 76, "#FFF3E7", "#F2BE92", OCHRE
        elif key in {"Skill", "Tool", "Knowledge"}:
            width, fill, border, title = 220, "#E8F7F2", "#9ED7CB", TEAL
        ax.add_patch(FancyBboxPatch((x-width/2, y-height/2), width, height,
                                    boxstyle="round,pad=0,rounding_size=12",
                                    facecolor=fill, edgecolor=border, lw=1.2))
        ax.text(x, y-13, str(schema.value(KG[key], RDFS.label)), va="center", ha="center",
                color=title, fontsize=16, weight="bold")
        ax.text(x, y+17, key, va="center", ha="center", color=subtitle, fontsize=12)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT / "ontology.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
