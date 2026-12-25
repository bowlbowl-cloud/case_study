"""Task D. Coverage metrics and gap analysis built on the task C graph.

The graph (``knowledge_graph.load_graph``) already knows which occupation needs
which capability and which course teaches it.  This module turns that into the
numbers the demo shows: coverage before/after selecting courses, the remaining
gaps, and the recommended electives with their evidence.

Two coverage rules (from the team task sheet):

* Software tools  -> count based (covered tools / required tools).
* General skills  -> importance weighted (sum of covered IM / sum of IM).

The denominator always uses the same tool scope as the query (``in_demand_only``),
and a capability is counted once even if several courses mention it.
"""
from collections import defaultdict

CAPABILITY_LABELS = {"Skill": "通用技能", "Tool": "软件工具", "Knowledge": "知识领域"}
CAPABILITY_ORDER = ("Skill", "Tool", "Knowledge")


def _covered_once(covered_by):
    """Collapse the id -> [course, ...] map into id -> [course, ...] (deduped)."""
    return {key: sorted(set(courses)) for key, courses in covered_by.items()}


def coverage(graph, soc, course_ids=None, *, in_demand_only=False, include_supplement=False):
    """Return coverage numbers for one occupation under one course selection.

    ``course_ids=None`` means "the required courses"; an empty list means no course.
    """
    from knowledge_graph import gaps

    result = gaps(graph, soc, course_ids, in_demand_only=in_demand_only,
                  include_supplement=include_supplement)
    facts = {
        "Skill": {s["id"]: s for s in _facts(graph, soc, in_demand_only)["Skill"]},
        "Tool": {t["id"]: t for t in _facts(graph, soc, in_demand_only)["Tool"]},
        "Knowledge": {k["id"]: k for k in _facts(graph, soc, in_demand_only)["Knowledge"]},
    }

    summary = {}
    for kind in CAPABILITY_ORDER:
        covered = _covered_once(result["covered"][kind])
        missing = list(result["missing"][kind])

        if kind == "Tool":
            # count based
            total = len(facts["Tool"])
            n_covered = len(covered)
            rate = n_covered / total if total else None
            detail = {"covered": n_covered, "total": total}
        else:
            # importance weighted, only over usable IM
            usable = {k: v for k, v in facts[kind].items()
                      if v.get("im") is not None and v.get("im_status") == "usable"}
            total_im = sum(v["im"] for v in usable.values())
            covered_im = sum(usable[k]["im"] for k in covered if k in usable)
            rate = covered_im / total_im if total_im else None
            detail = {
                "covered": len(covered),
                "total": len(usable),
                "covered_im": round(covered_im, 4),
                "total_im": round(total_im, 4),
            }

        summary[kind] = {
            "rate": rate,
            "count": detail,
            "covered": covered,
            "missing": missing,
        }

    return {
        "occupation": soc,
        "label": graph.nodes["Occupation:" + soc]["label"],
        "selected": result["selected"],
        "excluded": result["excluded"],
        "unknown": result["unknown"],
        "summary": summary,
    }


def _facts(graph, soc, in_demand_only=False):
    from knowledge_graph import requirements

    return requirements(graph, soc, in_demand_only=in_demand_only)


def compare(graph, soc, add_course_ids=(), *, base=None, in_demand_only=False,
            include_supplement=False):
    """Compare coverage before and after adding ``add_course_ids``.

    ``base`` is the course list the student already has; ``None`` means required courses.
    Returns before/after coverage plus what was gained and what remains missing.
    """
    from knowledge_graph import gaps

    before = coverage(graph, soc, base, in_demand_only=in_demand_only,
                      include_supplement=include_supplement)
    after_ids = sorted(set(before["selected"]) | set(add_course_ids))
    after = coverage(graph, soc, after_ids, in_demand_only=in_demand_only,
                     include_supplement=include_supplement)

    gained = {}
    for kind in CAPABILITY_ORDER:
        gained[kind] = sorted(set(after["summary"][kind]["covered"]) -
                              set(before["summary"][kind]["covered"]))

    return {"before": before, "after": after, "gained": gained,
            "added": sorted(set(add_course_ids) - set(before["selected"]))}


def recommend_courses(graph, soc, course_ids=None, *, in_demand_only=False,
                      include_supplement=False):
    """Wrap task C's recommendation and attach a human readable reason per course."""
    from knowledge_graph import recommend

    facts = _facts(graph, soc, in_demand_only)
    fact_labels = {}
    for kind in CAPABILITY_ORDER:
        for row in facts[kind]:
            fact_labels[row["id"]] = row["label"]

    out = []
    for course in recommend(graph, soc, course_ids, in_demand_only=in_demand_only,
                            include_supplement=include_supplement):
        labels = [m["label"] for m in course["matches"]]
        out.append({
            "key": course["key"],
            "label": course["label"],
            "requirement": course.get("requirement"),
            "evidence": course.get("evidence"),
            "locator": course.get("locator"),
            "url": course.get("url"),
            "matches": course["matches"],
            "reason": "补充：" + "、".join(labels) if labels else "",
        })
    return out


def explain_coverage(graph, soc, course_ids, kind, *, in_demand_only=False):
    """Which selected course covers which required capability (for the detail view)."""
    from knowledge_graph import gaps

    result = gaps(graph, soc, course_ids, in_demand_only=in_demand_only)
    covered = _covered_once(result["covered"][kind])
    rows = []
    for cap_id, course_list in covered.items():
        node = graph.nodes[cap_id]
        for code in course_list:
            edge = graph["Course:" + code][cap_id]
            rows.append({
                "capability_id": cap_id,
                "capability": node["label"],
                "course_id": code,
                "course": graph.nodes["Course:" + code]["label"],
                "evidence": graph.nodes["Course:" + code].get("evidence"),
                "detail": edge.get("rationale") or edge.get("mention") or edge.get("context") or "",
            })
    return rows
