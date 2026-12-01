"""データ・シーン・教員提供モジュールの確認（学生の実装がなくても実行される）"""

import hashlib
import json
import unicodedata
import unittest
from pathlib import Path

import robotdata
import robotenv
import robotsafety

DATA = Path(robotdata.DATA_DIR)
SETS = ("small", "benchmark", "robustness", "e2e")


def key(text):
    """重複の確認用（NFKC・casefold の後、文字と数字だけ）"""
    return "".join(c for c in unicodedata.normalize("NFKC", text).casefold() if c.isalnum())


class TestDatasets(unittest.TestCase):
    def test_manifest(self):
        m = robotdata.load_manifest()
        for rel, info in m["files"].items():
            data = (DATA / rel).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), info["sha256"], rel)
            self.assertEqual(len(data), info["bytes"], rel)
        self.assertEqual(m["counts"]["benchmark"], len(robotdata.load_commands("benchmark")))

    def test_items_schema(self):
        world = robotenv.load_world("basic")
        ids = set()
        for name in SETS:
            for it in robotdata.load_commands(name):
                with self.subTest(set=name, id=it["id"]):
                    self.assertNotIn(it["id"], ids)
                    ids.add(it["id"])
                    self.assertIn(it["source"], robotdata.SOURCES)
                    self.assertNotEqual(it["source"], "fixture_simulated")
                    exp = it["expected"]
                    self.assertEqual(robotsafety.check_interpretation(exp, world), [])
                    self.assertIn(it["lang"], ("ja", "en", "mixed"))

    def test_no_llm_generated_or_student_labels(self):
        allowed = set(robotdata.SOURCES)
        texts = (DATA / "commands").glob("*.json")
        for path in texts:
            for it in json.loads(path.read_text(encoding="utf-8")).get("items", []):
                self.assertIn(it["source"], allowed)
                self.assertNotIn("llm", it["source"].lower())
                self.assertNotIn("student", it["source"].lower())

    def test_candidates_vs_evaluation_leakage(self):
        cands = robotdata.load_candidates()
        cand_keys = {key(c["text"]) for c in cands}
        cand_templates = {c["template_id"] for c in cands} - {"EXEMPLAR"}
        for name in ("small", "benchmark", "robustness"):
            for it in robotdata.load_commands(name):
                if it["category"] == "known":
                    self.assertIn(key(it["text"]), cand_keys)
                    continue
                self.assertNotIn(key(it["text"]), cand_keys, (name, it["id"], it["text"]))
                if it["category"] in ("paraphrase", "word_order"):
                    self.assertNotIn(it["template_id"], cand_templates)

    def test_categories_present(self):
        cats = {it["category"] for it in robotdata.load_commands("benchmark")}
        for c in ("known", "paraphrase", "typo_known", "typo_paraphrase", "word_order", "unknown_object", "ambiguous",
                  "unsafe", "multi", "constraint", "context", "unseen_vocabulary"):
            self.assertIn(c, cats)
        self.assertEqual({it["lang"] for it in robotdata.load_commands("benchmark")}, {"ja", "en"})

    def test_tiny(self):
        t = robotdata.load_tiny()
        self.assertEqual(len(t["candidates"]), 4)
        self.assertEqual(len(t["commands"]), 8)

    def test_char_ngrams(self):
        self.assertEqual(robotdata.char_ngrams("赤を右", 2), ["赤を", "を右"])
        self.assertEqual(robotdata.char_ngrams("赤", 2), ["赤"])
        self.assertEqual(robotdata.char_ngrams("", 2), [])
        with self.assertRaises(ValueError):
            robotdata.char_ngrams("a", 0)

    def test_recorded_fixtures_are_marked(self):
        rec = robotdata.load_recorded_responses()
        self.assertIn("実際の LLM の出力ではない", rec["note"])
        for r in rec["interpretation"] + rec["action_sequence"]:
            self.assertEqual((r["source"], r["is_live_inference"]), ("fixture_simulated", False))


class TestScenes(unittest.TestCase):
    def test_all_scenes_build(self):
        for name in robotenv.scene_names():
            w = robotenv.load_world(name)
            s = w.initial_state()
            self.assertIn(s.robot, w.waypoints)
            self.assertTrue(w.successors(s))

    def test_primitives_spec(self):
        w = robotenv.load_world("tiny")
        s = w.initial_state()
        s, c = w._apply(s, robotenv.action("MOVE", "hub"))
        s, c = w._apply(s, robotenv.action("MOVE", "wp_slot1"))
        s, _ = w._apply(s, robotenv.action("GRASP", "red_block"))
        self.assertEqual((s.holding, s.lowered_at), ("red_block", "slot_1"))
        s, _ = w._apply(s, robotenv.action("LIFT", "red_block"))
        s, _ = w._apply(s, robotenv.action("MOVE", "hub"))
        s, _ = w._apply(s, robotenv.action("MOVE", "wp_right_bin"))
        s, _ = w._apply(s, robotenv.action("PLACE", "right_bin"))
        self.assertEqual(s.holding, "red_block", "PLACE は把持を解除しない")
        s, _ = w._apply(s, robotenv.action("RELEASE"))
        self.assertEqual((s.holding, w.location_of(s, "red_block")), (None, "right_bin"))

    def test_world_equality(self):
        import copy
        a = robotenv.load_world("basic")
        self.assertEqual(a, copy.deepcopy(a))
        self.assertNotEqual(a, robotenv.load_world("obstacle"))

    def test_scaled_world(self):
        a = robotenv.make_scaled_world(4, 2, 2, seed=1)
        b = robotenv.make_scaled_world(4, 2, 2, seed=1)
        self.assertEqual(a, b)
        self.assertEqual(len(a.objects), 2)
        self.assertGreater(robotenv.estimate_state_count(a), 0)
        with self.assertRaises(ValueError):
            robotenv.make_scaled_world(1)

    def test_heuristic_admissible_on_tiny(self):
        """Tiny の全状態で、推定値 ≤ 実際の最小コスト（全状態を列挙して Bellman–Ford 型の緩和で確かめる）"""
        w = robotenv.load_world("tiny")
        task = {"intent": "pick_and_place", "object": "red_block", "destination": "right_bin"}
        goal, h = w.goal_test(task), w.heuristic(task)
        states, stack, edges = {w.initial_state()}, [w.initial_state()], []
        while stack:
            s = stack.pop()
            for _, n, c in w.successors(s):
                edges.append((s, n, c))
                if n not in states:
                    states.add(n)
                    stack.append(n)
        to_goal = {s: (0.0 if goal(s) else float("inf")) for s in states}
        for _ in range(len(states)):
            for u, v, c in edges:
                to_goal[u] = min(to_goal[u], c + to_goal[v])
        for s in states:
            self.assertLessEqual(h(s), to_goal[s] + 1e-9)


if __name__ == "__main__":
    unittest.main()
