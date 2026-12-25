"""Regression cases for the committed A/B snapshot. Run with python -m unittest knowledge_graph.test_queries."""
import json
import unittest

from . import OUTPUT, gaps, load_graph, recommend, requirements

SOC = "15-2051.01"
SQL = "Tool:structured query language sql"


class QueryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = load_graph()

    def test_export_replays(self):
        example = json.loads((OUTPUT / "queries.json").read_text(encoding="utf-8"))
        for key, query in [("Q1", requirements), ("Q2", gaps), ("Q3", recommend)]:
            self.assertEqual(query(self.graph, SOC, in_demand_only=True), example[key])

    def test_evidence_scope(self):
        baseline = gaps(self.graph, SOC)
        self.assertIn(SQL, baseline["missing"]["Tool"])
        pending = gaps(self.graph, SOC, ["SE3356"])
        self.assertEqual(pending["excluded"]["SE3356"], "待核实")
        expanded = gaps(self.graph, SOC, include_supplement=True)
        self.assertEqual(expanded["covered"]["Tool"][SQL], ["SE2321"])
        self.assertNotIn("Course:SE3356", self.graph)
        self.assertFalse(gaps(self.graph, SOC, [])["covered"]["Skill"])

    def test_two_courses_cover_sql_once(self):
        selected = gaps(self.graph, SOC)["selected"]
        choices = recommend(self.graph, SOC, in_demand_only=True)
        sql_courses = {c["key"] for c in choices if any(m["id"] == SQL for m in c["matches"])}
        self.assertEqual(sql_courses, {"AI3613", "CS3319"})
        after = recommend(self.graph, SOC, selected + ["AI3613"], in_demand_only=True)
        other = next(c for c in after if c["key"] == "CS3319")
        self.assertEqual([m["id"] for m in other["matches"]], ["Tool:python"])
        final = gaps(self.graph, SOC, selected + ["AI3613", "CS3319", "CS3319"], in_demand_only=True)
        self.assertEqual(final["covered"]["Tool"][SQL], ["AI3613", "CS3319"])
        self.assertEqual(len(final["covered"]["Tool"]), 2)

    def test_all_occupations(self):
        for _, job in self.graph.nodes(data=True):
            if job["kind"] != "Occupation":
                continue
            soc = job["key"]
            with self.subTest(soc=soc):
                facts = requirements(self.graph, soc)
                self.assertFalse(any(item["key"].startswith("LOCAL-") for item in facts["Tool"]))
                self.assertTrue(facts["Task"])
                for candidate in recommend(self.graph, soc):
                    self.assertTrue(candidate["evidence"] and candidate["url"])
                    self.assertNotEqual(candidate["requirement"], "必修")
                    for match in candidate["matches"]:
                        self.assertIn(match["id"], self.graph["Occupation:" + soc])
                        self.assertIn(match["id"], self.graph["Course:" + candidate["key"]])


if __name__ == "__main__":
    unittest.main()
