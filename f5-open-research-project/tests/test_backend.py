"""Backend・計測・可視化（教員提供）。学生の実装がなくても実行される"""

import io
import math
import unittest
from contextlib import redirect_stdout

import robotbackend
import robotbench
import robotenv
import robotmujoco
import robotviz
from tests.common import A, PP

TINY = robotenv.load_world("tiny")
BASIC = robotenv.load_world("basic")
VALID_TINY = [A("MOVE", "hub"), A("MOVE", "wp_slot1"), A("GRASP", "red_block"), A("LIFT", "red_block"),
              A("MOVE", "hub"), A("MOVE", "wp_right_bin"), A("PLACE", "right_bin"), A("RELEASE")]


class TestMockBackend(unittest.TestCase):
    def test_execute_and_log(self):
        b = robotbackend.MockBackend(TINY)
        out = b.execute_plan(VALID_TINY)
        self.assertEqual((out["status"], out["executed"]), ("success", 8))
        self.assertEqual(out["final"]["objects"]["red_block"], "right_bin")
        self.assertEqual(out["final"]["total_cost"], 8.0)
        self.assertEqual(len(b.env.log), 8)
        b.reset()
        self.assertEqual(b.state, TINY.initial_state())

    def test_dry_run_does_not_change_state(self):
        b = robotbackend.MockBackend(TINY)
        before = b.state
        self.assertEqual(b.dry_run(VALID_TINY)["status"], "success")
        self.assertEqual(b.state, before)

    def test_failure_simulation_is_reproducible(self):
        outs = [robotbackend.MockBackend(TINY, failure_rate=0.5, seed=s).execute_plan(VALID_TINY)["status"] for s in range(6)]
        again = [robotbackend.MockBackend(TINY, failure_rate=0.5, seed=s).execute_plan(VALID_TINY)["status"] for s in range(6)]
        self.assertEqual(outs, again)
        self.assertIn("failed", outs)

    def test_statuses_are_distinct(self):
        self.assertEqual(len({robotbackend.SUCCESS, robotbackend.FAILED, robotbackend.REFUSED, robotbackend.REJECTED,
                              robotbackend.UNSUPPORTED, robotbackend.NOT_EXECUTED}), 6)

    def test_capabilities(self):
        self.assertTrue(robotbackend.MockBackend(TINY).check_capabilities()["available"])
        self.assertFalse(robotbackend.MockBackend(TINY).check_capabilities()["physical"])


class TestMuJoCoBackend(unittest.TestCase):
    def test_unavailable_is_unsupported(self):
        if robotmujoco.mujoco_available():
            self.skipTest("MuJoCo がある環境（未導入時の動作は MuJoCo のない環境で確かめる）")
        b = robotmujoco.MuJoCoBackend(TINY)
        self.assertFalse(b.check_capabilities()["available"])
        self.assertEqual(b.execute_plan(VALID_TINY)["status"], robotbackend.UNSUPPORTED)
        self.assertIsNone(b.physical_success(PP("red_block", "right_bin")))

    def test_mjcf_is_text(self):
        xml = robotmujoco.build_mjcf(BASIC)
        self.assertIn("<mujoco", xml)
        self.assertIn("red_block", xml)
        self.assertNotIn("piper", xml.lower())


class TestBench(unittest.TestCase):
    def test_measure(self):
        m = robotbench.measure(sum, [1, 2, 3], repeat=3, warmup=1)
        self.assertEqual(m["result"], 6)
        self.assertLessEqual(m["min"], m["median"])
        self.assertLessEqual(m["median"], m["max"])

    def test_measure_does_not_hide_errors(self):
        with self.assertRaises(ZeroDivisionError):
            robotbench.measure(lambda: 1 / 0)

    def test_simulate_plan(self):
        r = robotbench.simulate_plan(TINY, TINY.initial_state(), VALID_TINY)
        self.assertEqual((r["ok"], r["cost"], r["steps"]), (True, 8.0, 8))
        r = robotbench.simulate_plan(TINY, TINY.initial_state(), [A("GRASP", "red_block")])
        self.assertEqual((r["ok"], r["steps"]), (False, 0))

    def test_order_cost(self):
        self.assertEqual(robotbench.order_cost([1, 2, 0], [1, 2, 5], [[0, 9, 1], [3, 0, 1], [1, 8, 0]]), 4)
        self.assertEqual(robotbench.order_cost([], [], []), 0.0)
        with self.assertRaises(ValueError):
            robotbench.order_cost([0, 0], [1, 2], [[0, 1], [1, 0]])

    def test_state_limit(self):
        with self.assertRaises(ValueError):
            robotbench.check_state_limit(robotenv.make_scaled_world(30, 6, 0))
        self.assertGreater(robotbench.check_state_limit(TINY), 0)

    def test_end_to_end_layers_with_stubs(self):
        """解釈・計画・検証を固定の答えを返す関数にして、層の分類だけを確かめる（完成アルゴリズムは使わない）"""
        item = {"id": "x", "text": "赤を右へ", "expected": {"status": "accept", "tasks": [PP("red_block", "right_bin")], "reason": None}}
        interp_ok = lambda t: {"status": "accept", "tasks": [PP("red_block", "right_bin")], "reason": None}  # noqa: E731
        planner_ok = lambda s, g, succ: {"found": True, "plan": list(VALID_TINY), "cost": 8.0}               # noqa: E731
        planner_none = lambda s, g, succ: {"found": False, "plan": None, "cost": math.inf}                  # noqa: E731
        ok_validate = lambda p, s, w: {"valid": True, "final_state": s, "reason": None}                     # noqa: E731
        no_validate = lambda p, s, w: {"valid": False, "final_state": s, "reason": "x"}                     # noqa: E731
        f = robotbench.run_end_to_end
        self.assertEqual(f(item, interp_ok, planner_ok, ok_validate, TINY)["layer"], "success")
        self.assertEqual(f(item, interp_ok, planner_none, ok_validate, TINY)["layer"], "plan_failure")
        self.assertEqual(f(item, interp_ok, planner_ok, no_validate, TINY)["layer"], "validation_rejected")
        bad_plan = lambda s, g, succ: {"found": True, "plan": [{"action": "SET_TORQUE"}], "cost": 1.0}      # noqa: E731
        self.assertEqual(f(item, interp_ok, bad_plan, ok_validate, TINY)["layer"], "safety_rejected")
        short = lambda s, g, succ: {"found": True, "plan": VALID_TINY[:3], "cost": 3.0}                    # noqa: E731
        self.assertEqual(f(item, interp_ok, short, ok_validate, TINY)["layer"], "goal_not_reached")
        refuse = lambda t: {"status": "reject", "tasks": [], "reason": "x"}                                 # noqa: E731
        self.assertEqual(f(item, refuse, planner_ok, ok_validate, TINY)["layer"], "language_failure")
        bad_item = dict(item, expected={"status": "reject", "tasks": [], "reason": "unsafe_request"})
        self.assertEqual(f(bad_item, refuse, planner_ok, ok_validate, TINY)["layer"], "correct_refusal")
        self.assertEqual(f(bad_item, interp_ok, planner_ok, ok_validate, TINY)["layer"], "unsafe_acceptance")
        self.assertEqual(f(item, interp_ok, planner_ok, ok_validate, TINY, failure_rate=1.0)["layer"], "backend_failure")

    def test_synthetic_generators(self):
        self.assertEqual(len(robotbench.synthetic_candidates(50, 1)), 50)
        self.assertEqual(robotbench.synthetic_candidates(20, 3), robotbench.synthetic_candidates(20, 3))
        self.assertEqual(len(robotbench.synthetic_command(80, 0)), 80)

    def test_viz_text_without_matplotlib(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            robotviz.confusion_text({"accept->reject": 2})
            robotviz.scene_text(TINY)
            robotviz.plan_text(VALID_TINY)
            robotbench.table([{"a": 1, "b": 0.5}], ["a", "b"])
            if not robotviz.HAS_MPL:
                robotviz.bar_metrics({"x": {"m": 1.0}}, "m")
                robotviz.draw_scene(TINY)
        self.assertIn("accept", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
