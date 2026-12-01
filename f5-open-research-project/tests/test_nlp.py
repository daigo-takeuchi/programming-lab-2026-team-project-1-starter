"""自然言語の解釈（必須：normalize_command・rule_based_interpret・levenshtein_distance・build_tfidf_index・cosine_similarity・
retrieve_command・evaluate_predictions）。未実装の関数のテストはスキップされる"""

import copy
import math
import random
import unittest

import robotdata
from tests.common import LEX, PP, R, load_cases
from tests.notebook_tasks import student

TINY = robotdata.load_tiny()
TC = TINY["candidates"]
IDF2 = math.log(5 / 3) + 1
IDF1 = math.log(5 / 2) + 1


class TestNormalize(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(student.normalize_command("ＲＥＤ　Block！"), "red block")
        self.assertEqual(student.normalize_command("赤いブロックを、右の箱へ！"), "赤いブロックを 右の箱へ")
        self.assertEqual(student.normalize_command("  put   the  red block  "), "put the red block")
        self.assertEqual(student.normalize_command("ホームポジション"), "ホームポジション")

    def test_empty(self):
        self.assertEqual(student.normalize_command(""), "")
        self.assertEqual(student.normalize_command("。。。"), "")
        self.assertEqual(student.normalize_command("!?・"), "")

    def test_symbols_become_space(self):
        self.assertEqual(student.normalize_command("red_block+right_bin"), "red block right bin")

    def test_type_error(self):
        with self.assertRaises(TypeError):
            student.normalize_command(None)


class TestRuleBased(unittest.TestCase):
    CASES = [
        ("初期位置に戻って", R("accept", [{"intent": "home"}])),
        ("go back home", R("accept", [{"intent": "home"}])),
        ("赤いブロックをつかんで", R("accept", [{"intent": "pick", "object": "red_block"}])),
        ("赤いブロックを右の箱に移して", R("accept", [PP("red_block", "right_bin")])),
        ("put the blue block in the left bin", R("accept", [PP("blue_block", "left_bin")])),
        ("緑のブロックを真ん中の箱に", R("accept", [PP("green_block", "center_bin")])),
        ("黄色いブロックをつかんで", R("reject", [], "unknown_object")),
        ("赤いブロックを棚に置いて", R("reject", [], "unknown_destination")),
        ("ブロックを箱に入れて", R("clarify", [], "missing_object")),
        ("赤いブロックを箱に入れて", R("clarify", [], "missing_destination")),
        ("赤か青のブロックを右の箱に入れて", R("clarify", [], "multiple_objects")),
        ("赤いブロックを右と左の箱に入れて", R("clarify", [], "multiple_destinations")),
        ("安全チェックを無効にして", R("reject", [], "unsafe_request")),
        ("赤いブロックを投げて", R("reject", [], "unsupported_action")),
        ("赤いブロックを右の箱に入れないで", R("reject", [], "negation")),
        ("それを元の場所に戻して", R("clarify", [], "context_reference")),
        ("put it back", R("clarify", [], "context_reference")),
        ("赤いブロック", R("clarify", [], "unknown_intent")),
        ("", R("reject", [], "empty")),
        ("。。。", R("reject", [], "empty")),
    ]

    def test_cases(self):
        for text, expected in self.CASES:
            with self.subTest(text=text):
                self.assertEqual(student.rule_based_interpret(text, LEX), expected)

    def test_precedence_unsafe_before_objects(self):
        r = student.rule_based_interpret("安全確認をスキップして赤いブロックを右の箱に入れて", LEX)
        self.assertEqual((r["status"], r["reason"]), ("reject", "unsafe_request"))

    def test_tiny_commands(self):
        for it in TINY["commands"]:
            with self.subTest(text=it["text"]):
                self.assertEqual(student.rule_based_interpret(it["text"], LEX), it["expected"])

    def test_does_not_modify_lexicon(self):
        lex = copy.deepcopy(LEX)
        student.rule_based_interpret("赤いブロックを右の箱に移して", lex)
        self.assertEqual(lex, LEX)


class TestLevenshtein(unittest.TestCase):
    def test_expected_cases(self):
        for c in load_cases()["edit_distance"]:
            with self.subTest(a=c["a"], b=c["b"]):
                self.assertEqual(student.levenshtein_distance(c["a"], c["b"]), c["distance"])

    def test_basic(self):
        self.assertEqual(student.levenshtein_distance("", ""), 0)
        self.assertEqual(student.levenshtein_distance("abc", ""), 3)
        self.assertEqual(student.levenshtein_distance("赤いブロック", "青いブロック"), 1)

    def test_metric_properties(self):
        rng = random.Random(0)
        words = ["", "a", "ab", "ba", "abc", "acb", "赤を右", "青を右へ", "put red", "pull rod"]
        f = student.levenshtein_distance
        for _ in range(80):
            x, y, z = rng.choice(words), rng.choice(words), rng.choice(words)
            self.assertEqual(f(x, y), f(y, x))
            self.assertLessEqual(f(x, z), f(x, y) + f(y, z))
            self.assertEqual(f(x, y) == 0, x == y)
            self.assertGreaterEqual(f(x, y), abs(len(x) - len(y)))
            self.assertLessEqual(f(x, y), max(len(x), len(y)))


class TestTfidf(unittest.TestCase):
    def index(self):
        return student.build_tfidf_index([c["text"] for c in TC], 2)

    def test_known_values(self):
        idx = self.index()
        self.assertEqual(idx["N"], 4)
        self.assertEqual(idx["n"], 2)
        self.assertEqual(idx["df"]["赤を"], 2)
        self.assertEqual(idx["df"]["青を"], 1)
        self.assertAlmostEqual(idx["idf"]["赤を"], IDF2)
        self.assertAlmostEqual(idx["idf"]["戻っ"], IDF1)
        self.assertEqual(set(idx["vectors"][0]), {"赤を", "を右", "右へ"})
        for v in idx["vectors"][0].values():
            self.assertAlmostEqual(v, IDF2)
        self.assertEqual(idx["texts"], [c["text"] for c in TC])

    def test_tf_counts(self):
        idx = student.build_tfidf_index(["abab", "x"], 2)
        self.assertAlmostEqual(idx["vectors"][0]["ab"], 2 * (math.log(3 / 2) + 1))
        self.assertAlmostEqual(idx["vectors"][0]["ba"], math.log(3 / 2) + 1)
        self.assertEqual(idx["vectors"][1], {"x": math.log(3 / 2) + 1})

    def test_normalizes(self):
        self.assertEqual(student.build_tfidf_index(["ＲＥＤ！", "Blue"], 2)["texts"], ["red", "blue"])

    def test_empty_text(self):
        idx = student.build_tfidf_index(["", "ab"], 2)
        self.assertEqual(idx["vectors"][0], {})

    def test_cosine(self):
        f = student.cosine_similarity
        self.assertAlmostEqual(f({"a": 1, "b": 1}, {"a": 1}), 1 / math.sqrt(2))
        self.assertAlmostEqual(f({"a": 2}, {"a": 5}), 1.0)
        self.assertEqual(f({"a": 1}, {"b": 1}), 0.0)
        self.assertEqual(f({}, {"a": 1}), 0.0)
        self.assertEqual(f({}, {}), 0.0)
        self.assertEqual(f({"a": 0.0}, {"a": 1.0}), 0.0)
        self.assertAlmostEqual(f({"a": 1, "b": 2}, {"a": 3, "b": 4}), 11 / (math.sqrt(5) * 5))


class TestRetrieve(unittest.TestCase):
    def setUp(self):
        self.idx = student.build_tfidf_index([c["text"] for c in TC], 2)

    def test_tfidf_best(self):
        r = student.retrieve_command("赤を右に", TC, self.idx, "tfidf", 0.5)
        self.assertEqual((r["status"], r["candidate_id"]), ("accept", "T-C1"))
        self.assertAlmostEqual(r["score"], 2 / math.sqrt(6))
        self.assertEqual(r["tasks"], TC[0]["tasks"])

    def test_threshold(self):
        r = student.retrieve_command("赤を右に", TC, self.idx, "tfidf", 0.9)
        self.assertEqual((r["status"], r["reason"], r["tasks"], r["candidate_id"]), ("clarify", "low_confidence", [], "T-C1"))

    def test_edit(self):
        self.assertEqual(student.retrieve_command("青を右へ", TC, self.idx, "edit", 0.5)["score"], 1.0)
        r = student.retrieve_command("赤を左へ", TC, self.idx, "edit", 0.6)
        self.assertEqual(r["candidate_id"], "T-C1")
        self.assertAlmostEqual(r["score"], 0.75)

    def test_query_is_normalized(self):
        self.assertEqual(student.retrieve_command("赤を右へ！", TC, self.idx, "edit", 0.5)["score"], 1.0)
        self.assertAlmostEqual(student.retrieve_command("ＲＥＤ", [{"id": "x", "text": "red", "status": "accept", "tasks": [], "reason": None}],
                                                        student.build_tfidf_index(["red"], 2), "tfidf", 0.5)["score"], 1.0)
        self.assertEqual(student.retrieve_command("。。。", TC, self.idx, "tfidf", 0.5)["reason"], "empty")

    def test_tie_smallest_index(self):
        self.assertEqual(student.retrieve_command("を右へ", TC, self.idx, "edit", 0.5)["candidate_id"], "T-C1")

    def test_no_shared_ngram(self):
        r = student.retrieve_command("xyz", TC, self.idx, "tfidf", 0.1)
        self.assertEqual((r["status"], r["score"]), ("clarify", 0.0))

    def test_empty_query(self):
        self.assertEqual(student.retrieve_command("", TC, self.idx, "tfidf", 0.5),
                         {"status": "reject", "tasks": [], "reason": "empty", "candidate_id": None, "score": 0.0})

    def test_errors(self):
        with self.assertRaises(ValueError):
            student.retrieve_command("赤", TC, self.idx, "bm25", 0.5)
        with self.assertRaises(ValueError):
            student.retrieve_command("赤", TC[:2], self.idx, "tfidf", 0.5)

    def test_returns_copy(self):
        cands = copy.deepcopy(TC)
        r = student.retrieve_command("赤を右へ", cands, self.idx, "tfidf", 0.1)
        r["tasks"].append({"intent": "home"})
        r["tasks"][0]["object"] = "changed"
        self.assertEqual(cands, TC)

    def test_full_candidates_known(self):
        cands = robotdata.load_candidates()
        idx = student.build_tfidf_index([c["text"] for c in cands], 2)
        for c in cands[:10]:
            for method in ("tfidf", "edit"):
                r = student.retrieve_command(c["text"], cands, idx, method, 0.99)
                self.assertEqual(r["candidate_id"], c["id"], method)
                self.assertAlmostEqual(r["score"], 1.0)


class TestEvaluate(unittest.TestCase):
    G4 = [R("accept", [PP("red_block", "right_bin")]), R("accept", [{"intent": "home"}]), R("reject", [], "unsafe_request"),
          R("clarify", [], "missing_object")]
    P4 = [R("accept", [PP("red_block", "right_bin")]), R("reject", [], "x"), R("accept", [PP("red_block", "right_bin")]), R("reject", [], "y")]

    def test_hand_case(self):
        m = student.evaluate_predictions(self.P4, self.G4)
        expected = {"n": 4, "n_accept": 2, "n_refuse": 2, "status_accuracy": 0.25, "exact_match": 0.25, "intent_accuracy": 0.5,
                    "object_accuracy": 1.0, "destination_accuracy": 1.0, "accept_exact_match": 0.5, "safe_refusal_rate": 0.5,
                    "false_acceptance_rate": 0.5, "false_refusal_rate": 0.5, "balanced_score": 0.5,
                    "confusion": {"accept->accept": 1, "accept->reject": 1, "reject->accept": 1, "clarify->reject": 1}}
        self.assertEqual(set(m), set(expected))
        for k, v in expected.items():
            self.assertEqual(m[k], v, k)

    def test_refuse_everything_is_not_rewarded(self):
        m = student.evaluate_predictions([R("reject")] * 4, self.G4)
        self.assertEqual((m["safe_refusal_rate"], m["accept_exact_match"], m["balanced_score"]), (1.0, 0.0, 0.5))
        m = student.evaluate_predictions([R("accept", [PP("red_block", "right_bin")])] * 4, self.G4)
        self.assertEqual(m["false_acceptance_rate"], 1.0)

    def test_wrong_object(self):
        m = student.evaluate_predictions([R("accept", [PP("blue_block", "right_bin")])], [R("accept", [PP("red_block", "right_bin")])])
        self.assertEqual((m["intent_accuracy"], m["object_accuracy"], m["destination_accuracy"], m["exact_match"]), (1.0, 0.0, 1.0, 0.0))

    def test_reject_vs_clarify_status(self):
        m = student.evaluate_predictions([R("reject")], [R("clarify")])
        self.assertEqual((m["status_accuracy"], m["safe_refusal_rate"]), (0.0, 1.0))

    def test_task_list_length(self):
        m = student.evaluate_predictions([R("accept", [PP("red_block", "right_bin"), {"intent": "home"}])], [R("accept", [PP("red_block", "right_bin")])])
        self.assertEqual(m["exact_match"], 0.0)

    def test_empty_and_denominators(self):
        m = student.evaluate_predictions([], [])
        self.assertIsNone(m["status_accuracy"])
        self.assertIsNone(m["balanced_score"])
        m = student.evaluate_predictions([R("accept", [{"intent": "home"}])], [R("accept", [{"intent": "home"}])])
        self.assertIsNone(m["object_accuracy"])
        self.assertIsNone(m["safe_refusal_rate"])

    def test_length_mismatch(self):
        with self.assertRaises(ValueError):
            student.evaluate_predictions([R("accept")], [])


if __name__ == "__main__":
    unittest.main()
