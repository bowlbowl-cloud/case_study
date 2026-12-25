"""Rebuild the graph from the checked-in A/B exports. Run as python -m knowledge_graph.build."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote

import networkx as nx
from pyshacl import validate
from rdflib import Graph, Literal, Namespace, RDF, RDFS, URIRef

from . import OUTPUT, requirements, gaps, recommend

A = OUTPUT.parent / "O_NET_processed_data" / "business_data"
B = OUTPUT.parent / "course_data"
SOC = "O*NET-SOC Code"
CID = "Course ID"
EID = "Element ID"
KG = Namespace("urn:case-study:")
SCHEMA = Path(__file__).with_name("ontology.ttl")


def read_table(folder, name, sources):
    path = folder / (name + ".csv")
    # Normalize line endings so Windows and macOS identify the same snapshot.
    text = path.read_text(encoding="utf-8-sig")
    sources[name] = {
        "path": path.relative_to(OUTPUT.parents[1]).as_posix(),
        "sha256_utf8_lf": hashlib.sha256(text.encode()).hexdigest(),
    }
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for number, row in enumerate(csv.DictReader(stream), 2):
            yield {**row, "ref": f"{name}:{number}"}


def node(graph, kind, key, label, **attrs):
    identifier = f"{kind}:{key}"
    if not key.strip() or not label.strip():
        raise ValueError(f"Empty key or label for {identifier}")
    if identifier in graph:
        if graph.nodes[identifier]["label"] != label or kind in {"Occupation", "Course", "Posting"}:
            raise ValueError(f"Conflicting or duplicate node {identifier}")
    else:
        graph.add_node(identifier, kind=kind, key=key, label=label, **attrs)
    return identifier


def link(graph, start, end, relation, row, **attrs):
    if start not in graph or end not in graph or graph.has_edge(start, end):
        raise ValueError(f"{row['ref']}: missing endpoint or duplicate {start} -> {end}")
    graph.add_edge(start, end, relation=relation, ref=row["ref"], **attrs)


def number(row, key):
    return float(row[key]) if row[key] else None


def add_occupations(graph, sources):
    for row in read_table(A, "occupations", sources):
        job = node(graph, "Occupation", row[SOC], row["Title_ZH"], title=row["Title"],
                   description=row["Description"], ref=row["ref"])
        direction = node(graph, "Direction", row["Direction_ZH"], row["Direction_ZH"])
        link(graph, direction, job, "includes", row)

    for table, kind, relation in [("skills", "Skill", "requires"), ("knowledge", "Knowledge", "involves")]:
        for row in read_table(A, table, sources):
            target = node(graph, kind, row[EID], row["Element Name"], description=row["Element Description"])
            link(graph, "Occupation:" + row[SOC], target, relation, row,
                 im=number(row, "importance_value"), lv=number(row, "level_value"),
                 im_status=row["importance_status"], lv_status=row["level_status"])

    for row in read_table(A, "software_tools", sources):
        target = node(graph, "Tool", row["Tool Key"], row["Workplace Example"], origin="O*NET")
        link(graph, "Occupation:" + row[SOC], target, "uses", row, category=row[EID],
             in_demand=row["In Demand"], hot=row["Hot Technology"])

    for row in read_table(A, "tasks", sources):
        task = node(graph, "Task", row["Task ID"], row["Task"], task_type=row["Task Type"])
        link(graph, "Occupation:" + row[SOC], task, "performs", row,
             im=number(row, "importance_value"), im_status=row["importance_status"],
             relevance=number(row, "relevance_value"), relevance_status=row["relevance_status"])

    for row in read_table(A, "education", sources):
        # Category descriptions for RL 10 and 11 vary by survey vintage.
        target = node(graph, "Education", "RL-" + row["Category"], "RL " + row["Category"])
        link(graph, "Occupation:" + row[SOC], target, "education", row, scale="RL",
             description=row["Category Description"], percentage=number(row, "usable_percentage"),
             status=row["Rating status"], date=row["Date ISO"])
    for row in read_table(A, "education_certifications", sources):
        target = node(graph, "Education", row[EID], row["Element Name"])
        link(graph, "Occupation:" + row[SOC], target, "education", row, scale="IM",
             im=number(row, "Usable Value"), status=row["Rating status"], date=row["Date ISO"])


def add_courses(graph, sources):
    catalog = {}
    graph.graph["courses"] = catalog
    for row in read_table(B, "local_tools", sources):
        node(graph, "Tool", row["Tool Key"], row["Mention"], origin=row["Origin"], ref=row["ref"])
    for row in read_table(B, "courses", sources):
        if row[CID] in catalog:
            raise ValueError(f"Duplicate course at {row['ref']}")
        catalog[row[CID]] = {"name": row["Course Name"], "requirement": row["Requirement"],
                             "status": row["Status"], "ref": row["ref"]}
        if row["Status"] == "待核实":
            continue
        node(graph, "Course", row[CID], row["Course Name"], requirement=row["Requirement"],
             module=row["Module"], status=row["Status"], source=row["Source"], ref=row["ref"],
             evidence=row["Evidence"], locator=row["Locator"], url=row["Source URL"],
             plan=row["Plan URL"], credits=number(row, "Credits"), term=row["Term"])

    skills = {}
    for row in read_table(B, "course_skills", sources):
        key = row[CID], row[EID]
        if key in skills:
            raise ValueError(f"Duplicate annotation at {row['ref']}")
        skills[key] = row
    for row in read_table(B, "review_comparison", sources):
        if row["Status"] == "待核实":
            continue
        key = row[CID], row[EID]
        original = skills.pop(key, None)
        if row["Decision"] == "排除":
            continue
        if row["Comparison"] in ("仅A", "仅B") and row["Decision"] != "采纳":
            continue
        if original is None and row["Decision"] != "采纳":
            raise ValueError(f"{row['ref']}: no matching course skill")
        course_link(graph, original or row, "Skill:" + row[EID], "develops",
                    rationale=row["Reason"] or row["Rationale"], review=row["Decision"] or row["Comparison"],
                    review_ref=row["ref"])
    if skills:
        raise ValueError(f"Refresh B review_comparison.csv for {list(skills)}")

    for row in read_table(B, "course_tools", sources):
        course_link(graph, row, "Tool:" + row["Tool Key"], "mentions", context=row["Context"],
                    mention=row["Mention"])
    for row in read_table(B, "course_knowledge", sources):
        course_link(graph, row, "Knowledge:" + row[EID], "covers", rationale=row["Rationale"])


def course_link(graph, row, target, relation, **attrs):
    course = "Course:" + row[CID]
    for field, attr in [("Evidence", "evidence"), ("Source URL", "url"), ("Locator", "locator"), ("Status", "status")]:
        if not row[field].strip() or row[field] != graph.nodes[course][attr]:
            raise ValueError(f"{row['ref']}: missing or inconsistent {field}")
    link(graph, course, target, relation, row, **attrs)


def add_postings(graph, sources):
    for row in read_table(B, "job_postings", sources):
        posting = node(graph, "Posting", row["JD ID"], row["Job Title"], collected=row["Collected"],
                       evidence=row["Evidence"], url=row["Source URL"], ref=row["ref"])
        link(graph, posting, "Occupation:" + row[SOC], "mapsTo", row)
    for table, prefix, column, relation in [
        ("job_skills", "Skill:", EID, "citesSkill"), ("job_tools", "Tool:", "Tool Key", "citesTool")
    ]:
        for row in read_table(B, table, sources):
            posting = "Posting:" + row["JD ID"]
            if not graph.has_edge(posting, "Occupation:" + row[SOC]):
                raise ValueError(f"{row['ref']}: inconsistent job code")
            link(graph, posting, prefix + row[column], relation, row,
                 mention=row.get("Anchor") or row.get("Mention"))


def check_graph(graph):
    schema = Graph().parse(SCHEMA, format="turtle")
    data = Graph()
    ids = {key: URIRef("urn:entity:" + quote(key, safe="")) for key in graph}
    for key, attrs in graph.nodes(data=True):
        subject = ids[key]
        kind = KG[attrs["kind"]]
        if (kind, RDF.type, RDFS.Class) not in schema:
            raise ValueError(key)
        data.add((subject, RDF.type, kind))
        data.add((subject, KG.code, Literal(attrs["key"])))
        if attrs["kind"] == "Course":
            data.add((subject, KG.evidence, Literal(attrs["evidence"])))
            data.add((subject, KG.sourceURL, Literal(attrs["url"])))
    for start, end, edge in graph.edges(data=True):
        prop = KG[edge["relation"]]
        if (prop, RDFS.domain, KG[graph.nodes[start]["kind"]]) not in schema or (
            prop, RDFS.range, KG[graph.nodes[end]["kind"]]
        ) not in schema:
            raise ValueError(f"Invalid domain or range at {edge['ref']}")
        data.add((ids[start], prop, ids[end]))
    conforms, _, report = validate(data, shacl_graph=schema)
    if not conforms:
        raise ValueError(report)
    return report.strip()


def write_records(path, rows):
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            print(json.dumps(row, ensure_ascii=False, allow_nan=False), file=stream)


def main():
    graph = nx.DiGraph()
    sources = {}
    add_occupations(graph, sources)
    add_courses(graph, sources)
    add_postings(graph, sources)
    report = check_graph(graph)
    summary = {
        "nodes": dict(Counter(data["kind"] for _, data in graph.nodes(data=True))),
        "edges": dict(Counter(data["relation"] for _, _, data in graph.edges(data=True))),
        "validation": report, "sources": sources, "courses": graph.graph["courses"],
        "onet_version": "31.1", "curriculum": "上海交通大学 2024 级软件工程",
    }
    soc = "15-2051.01"
    req = requirements(graph, soc, in_demand_only=True)
    gap = gaps(graph, soc, in_demand_only=True)
    choices = recommend(graph, soc, in_demand_only=True)
    examples = {"occupation": soc, "in_demand_only": True, "Q1": req, "Q2": gap, "Q3": choices}
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUTPUT) as temp:
        folder = Path(temp)
        write_records(folder / "nodes.jsonl", ({"id": k, **v} for k, v in graph.nodes(data=True)))
        write_records(folder / "edges.jsonl", ({"from": a, "to": b, **e} for a, b, e in graph.edges(data=True)))
        for name, payload in [("manifest", summary), ("queries", examples)]:
            (folder / f"{name}.json").write_text(
                json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
            )
        for path in folder.iterdir():
            path.replace(OUTPUT / path.name)
    print(graph, report, sep="\n")


if __name__ == "__main__":
    main()
