"""Regression tests for task D coverage rules. Run with python -m unittest gap_analysis.test_coverage."""
import unittest

from knowledge_graph import gaps, load_graph, requirements
from gap_analysis import compare, coverage, explain_coverage, recommend_courses

SOC = "15-2051.01"            # 商业智能分析师
SQL = "Tool:structured query language sql"
REQUIRED = None               # None == all required courses


class CoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = load_graph()

    def test_tool_coverage_is_count_based(self):
        """工具按数量算：已覆盖高需求工具数 / 岗位要求的高需求工具总数。"""
        facts = requirements(self.graph, SOC, in_demand_only=True)
        cov = coverage(self.graph, SOC, REQUIRED, in_demand_only=True)
        tool = cov["summary"]["Tool"]
        self.assertEqual(tool["count"]["total"], len(facts["Tool"]))
        self.assertEqual(tool["count"]["covered"], 0)
        self.assertEqual(tool["rate"], 0.0)

        # 加 AI3613 后只补上 SQL，覆盖率 = 1/14
        cov2 = coverage(self.graph, SOC, ["AI3613"], in_demand_only=True)
        self.assertEqual(cov2["summary"]["Tool"]["covered"], {SQL: ["AI3613"]})
        self.assertAlmostEqual(cov2["summary"]["Tool"]["rate"], 1 / 14)

    def test_skill_coverage_is_weighted_by_importance(self):
        """通用技能按重要度加权：已覆盖 IM 之和 / 全部 IM 之和。"""
        facts = requirements(self.graph, SOC, in_demand_only=True)
        usable = {s["id"]: s for s in facts["Skill"]
                  if s.get("im") is not None and s.get("im_status") == "usable"}
        total = sum(s["im"] for s in usable.values())
        cov = coverage(self.graph, SOC, REQUIRED, in_demand_only=True)
        covered = cov["summary"]["Skill"]["covered"]
        expect = sum(usable[k]["im"] for k in covered if k in usable) / total
        self.assertAlmostEqual(cov["summary"]["Skill"]["rate"], expect, places=9)
        self.assertGreater(cov["summary"]["Skill"]["rate"], 0)

    def test_same_capability_counted_once(self):
        """两门课都提到 SQL，覆盖率只算一次。"""
        one = coverage(self.graph, SOC, ["AI3613"], in_demand_only=True)
        both = coverage(self.graph, SOC, ["AI3613", "CS3319"], in_demand_only=True)
        self.assertEqual(one["summary"]["Tool"]["covered"][SQL], ["AI3613"])
        self.assertEqual(both["summary"]["Tool"]["covered"][SQL], ["AI3613", "CS3319"])
        self.assertEqual(both["summary"]["Tool"]["count"]["covered"], 2)   # SQL + Python
        self.assertAlmostEqual(both["summary"]["Tool"]["rate"], 2 / 14)

    def test_compare_before_after(self):
        """选课前后的覆盖率与补上的能力。"""
        cmp = compare(self.graph, SOC, ["AI3613", "CS3319"], base=REQUIRED,
                      in_demand_only=True)
        self.assertAlmostEqual(cmp["before"]["summary"]["Tool"]["rate"], 0.0)
        self.assertAlmostEqual(cmp["after"]["summary"]["Tool"]["rate"], 2 / 14)
        self.assertEqual(set(cmp["gained"]["Tool"]), {SQL, "Tool:python"})
        self.assertEqual(cmp["added"], ["AI3613", "CS3319"])

    def test_unknown_evidence_is_marked_not_counted(self):
        """证据不足的课程被排除并在 excluded 中说明原因。"""
        cov = coverage(self.graph, SOC, ["SE3356"], in_demand_only=True)
        self.assertIn("SE3356", cov["excluded"])
        self.assertEqual(cov["summary"]["Tool"]["count"]["covered"], 0)

    def test_empty_selection(self):
        """一门课都不选时覆盖率为 0，不报错。"""
        cov = coverage(self.graph, SOC, [], in_demand_only=True)
        for kind in ("Skill", "Tool", "Knowledge"):
            self.assertEqual(cov["summary"][kind]["count"]["covered"], 0)
            self.assertEqual(cov["summary"][kind]["rate"], 0.0)

    def test_recommend_has_evidence(self):
        """推荐选修课必须带大纲原文和链接。"""
        for course in recommend_courses(self.graph, SOC, REQUIRED, in_demand_only=True):
            self.assertNotEqual(course["requirement"], "必修")
            self.assertTrue(course["evidence"])
            self.assertTrue(course["url"])
            self.assertTrue(course["reason"].startswith("补充："))

    def test_explain_lists_course_and_evidence(self):
        rows = explain_coverage(self.graph, SOC, ["AI3613"], "Tool", in_demand_only=True)
        self.assertTrue(rows)
        self.assertTrue(all(r["course_id"] == "AI3613" for r in rows))
        self.assertTrue(all(r["evidence"] for r in rows))


if __name__ == "__main__":
    unittest.main()
