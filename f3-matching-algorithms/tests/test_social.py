"""F-3：Social Connect（選択）common_neighbor_score・recommend_connections・evaluate_network のテスト。未実装ならスキップ

実行（f3-matching-algorithms ディレクトリで）:  python -m unittest tests.test_social -v
"""

import copy
import unittest

import socialenv
from tests.notebook_tasks import student

G, F = socialenv.TINY_GRAPH, socialenv.TINY_FEATURES


class TestScores(unittest.TestCase):

    def test_common_and_jaccard(self):
        self.assertEqual(student.common_neighbor_score(G, "u1", "u4"), 1)
        self.assertEqual(student.common_neighbor_score(G, "u1", "u7"), 0)
        self.assertAlmostEqual(student.common_neighbor_score(G, "u1", "u2", "jaccard"), 1 / 3)
        self.assertEqual(student.common_neighbor_score({"a": set(), "b": set()}, "a", "b", "jaccard"), 0.0)
        with self.assertRaises(KeyError):
            student.common_neighbor_score(G, "u1", "zz")
        with self.assertRaises(ValueError):
            student.common_neighbor_score(G, "u1", "u2", "adamic")


class TestRecommendConnections(unittest.TestCase):

    def test_exclusions_and_methods(self):
        g = copy.deepcopy(G)
        for method in ["common", "jaccard", "interest", "complement"]:
            recs = student.recommend_connections(g, "u1", 10, method, F)
            with self.subTest(method=method):
                ids = [v for v, _ in recs]
                self.assertNotIn("u1", ids)
                self.assertTrue(not set(ids) & G["u1"])
                self.assertEqual(sorted(ids), ["u4", "u5", "u6", "u7", "u8"])
                self.assertEqual(recs, sorted(recs, key=lambda x: (-x[1], x[0])))
        self.assertEqual(g, G)
        self.assertEqual([v for v, _ in student.recommend_connections(G, "u1", 3)], ["u4", "u5", "u6"])
        self.assertEqual([v for v, _ in student.recommend_connections(G, "u1", 1, rejected={"u4"})], ["u5"])
        self.assertEqual(student.recommend_connections(G, "u1", 1, "interest", F)[0][0], "u7")
        self.assertEqual(student.recommend_connections(G, "u1", 1, "complement", F), [("u4", 0.4)])
        self.assertEqual(student.recommend_connections({"a": set()}, "a", 3), [])


class TestEvaluate(unittest.TestCase):

    def test_tiny(self):
        r = student.evaluate_network(G)
        self.assertEqual((r["nodes"], r["edges"], r["isolated"], r["components"]), (8, 7, 0, 2))
        self.assertAlmostEqual(r["density"], 0.25)
        self.assertAlmostEqual(r["mean_degree"], 1.75)
        self.assertAlmostEqual(r["largest_component_ratio"], 0.75)
        self.assertAlmostEqual(r["clustering"], 7 / 24)

    def test_edge_cases(self):
        r = student.evaluate_network({"a": set(), "b": set(), "c": set()})
        self.assertEqual((r["nodes"], r["edges"], r["isolated"], r["components"], r["density"]), (3, 0, 3, 3, 0.0))
        self.assertEqual(student.evaluate_network({})["nodes"], 0)
        r = student.evaluate_network({"a": {"b"}, "b": {"a"}, "c": set()})
        self.assertEqual((r["nodes"], r["isolated"], r["components"]), (3, 1, 2))
        self.assertAlmostEqual(r["mean_degree"], 2 / 3)
        self.assertAlmostEqual(r["largest_component_ratio"], 2 / 3)
        tri = {"a": {"b", "c"}, "b": {"a", "c"}, "c": {"a", "b"}}
        self.assertAlmostEqual(student.evaluate_network(tri)["clustering"], 1.0)
        self.assertEqual(student.evaluate_network(tri)["edges"], 3)
        for bad in [{"a": {"a"}}, {"a": {"b"}, "b": set()}]:
            with self.assertRaises(ValueError):
                student.evaluate_network(bad)


if __name__ == "__main__":
    unittest.main()
