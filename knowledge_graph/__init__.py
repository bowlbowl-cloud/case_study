"""Task C. Public queries accept the original SOC and course codes."""
import json
from pathlib import Path

import networkx as nx

OUTPUT = Path(__file__).resolve().parents[1] / "processed_data" / "knowledge_graph"
CAPABILITIES = ("Skill", "Tool", "Knowledge")


def load_graph(folder=OUTPUT):
    folder = Path(folder)
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    graph = nx.DiGraph(courses=manifest["courses"])
    with (folder / "nodes.jsonl").open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            graph.add_node(row.pop("id"), **row)
    with (folder / "edges.jsonl").open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            graph.add_edge(row.pop("from"), row.pop("to"), **row)
    return graph


def requirements(graph, soc, *, in_demand_only=False):
    """Q1. Return occupational facts grouped by type, including their source records."""
    job = "Occupation:" + soc
    result = {kind: [] for kind in (*CAPABILITIES, "Task", "Education")}
    for target, edge in graph[job].items():
        item = graph.nodes[target]
        kind = item["kind"]
        if kind == "Tool" and in_demand_only and edge["in_demand"] != "Y":
            continue
        result[kind].append({"id": target, "key": item["key"], "label": item["label"], **edge})
    for kind in ("Skill", "Knowledge", "Task"):
        result[kind].sort(key=lambda row: (row["im"] is None, -(row["im"] or 0), row["id"]))
    return result


def gaps(graph, soc, course_ids=None, *, in_demand_only=False, include_supplement=False):
    """Q2. None selects required courses. An empty list selects no courses."""
    facts = requirements(graph, soc, in_demand_only=in_demand_only)
    courses = graph.graph["courses"]
    if course_ids is None:
        course_ids = [key for key, row in courses.items() if row["requirement"] == "必修"]
    elif isinstance(course_ids, str):
        course_ids = [course_ids]
    selected = sorted(set(course_ids))
    covered_by = {}
    excluded = {}
    for code in selected:
        if code not in courses:
            raise ValueError(f"Unknown Course ID: {code}")
        course = "Course:" + code
        if course not in graph:
            excluded[code] = "待核实"
            continue
        status = graph.nodes[course]["status"]
        if status != "课程组材料" and not include_supplement:
            excluded[code] = status
            continue
        for target in graph[course]:
            covered_by.setdefault(target, []).append(code)

    result = {"selected": selected, "excluded": excluded, "covered": {}, "missing": {}, "unknown": []}
    for kind in CAPABILITIES:
        result["covered"][kind] = {}
        result["missing"][kind] = []
        for item in facts[kind]:
            key = item["id"]
            if kind != "Tool" and (item["im"] is None or item["im_status"] != "usable"):
                result["unknown"].append(key)
            elif key in covered_by:
                result["covered"][kind][key] = covered_by[key]
            else:
                result["missing"][kind].append(key)
    return result


def recommend(graph, soc, course_ids=None, *, in_demand_only=False, include_supplement=False):
    """Q3. Follow occupation -> uncovered capability <- elective, with evidence per match."""
    gap = gaps(graph, soc, course_ids, in_demand_only=in_demand_only,
               include_supplement=include_supplement)
    job = "Occupation:" + soc
    candidates = {}
    for targets in gap["missing"].values():
        for target in targets:
            for source, edge in graph.pred[target].items():
                course = graph.nodes[source]
                if course["kind"] != "Course" or course["key"] in gap["selected"]:
                    continue
                if course["requirement"] not in ("方向限选", "交叉选修"):
                    continue
                if course["status"] != "课程组材料" and not include_supplement:
                    continue
                candidate = candidates.setdefault(course["key"], {**course, "matches": []})
                candidate["matches"].append({
                    "id": target, "label": graph.nodes[target]["label"],
                    "occupation_edge": graph[job][target], "course_edge": edge,
                })
    return [candidates[code] for code in sorted(candidates)]
