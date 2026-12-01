"""安全性：学生の validate_action_sequence（必須）と、教員提供の強制チェック（robotsafety・Backend・LLM・実機の既定の無効化）"""

import copy
import unittest

import robotbackend
import robotenv
import robotllm
import robotsafety
from tests.common import A, PP, plan_reaches
from tests.notebook_tasks import student

TINY = robotenv.load_world("tiny")
BASIC = robotenv.load_world("basic")
HOLD = robotenv.load_world("holding")
OBST = robotenv.load_world("obstacle")
VALID_TINY = [A("MOVE", "hub"), A("MOVE", "wp_slot1"), A("GRASP", "red_block"), A("LIFT", "red_block"),
              A("MOVE", "hub"), A("MOVE", "wp_right_bin"), A("PLACE", "right_bin"), A("RELEASE")]
PICK_RED = [A("MOVE", "via_high"), A("MOVE", "wp_slot1"), A("GRASP", "red_block"), A("LIFT", "red_block")]


class TestStudentValidate(unittest.TestCase):
    CASES = [
        (TINY, [A("GRASP", "red_block")], None, (0, "wrong_location")),
        (TINY, [A("MOVE", "wp_slot1")], None, (0, "unreachable_move")),
        (TINY, VALID_TINY[:3] + [A("MOVE", "hub")], None, (3, "gripper_state")),
        (TINY, VALID_TINY[:3] + [A("HOME")], None, (3, "gripper_state")),
        (TINY, [A("RELEASE")], None, (0, "gripper_state")),
        (TINY, [A("LIFT", "red_block")], None, (0, "gripper_state")),
        (TINY, VALID_TINY[:3] + [A("PLACE", "slot_1")], None, (3, "gripper_state")),
        (TINY, VALID_TINY[:4] + [A("LIFT", "red_block")], None, (4, "gripper_state")),
        (TINY, VALID_TINY[:4] + [A("PLACE", "right_bin")], None, (4, "wrong_location")),
        (TINY, [{"action": "SET_TORQUE", "target": "joint2"}], None, (0, "unknown_action")),
        (TINY, ["MOVE hub"], None, (0, "unknown_action")),
        (TINY, [{"target": "hub"}], None, (0, "unknown_action")),
        (TINY, [A("GRASP", "yellow_block")], None, (0, "invalid_target")),
        (TINY, [A("MOVE", "nowhere")], None, (0, "invalid_target")),
        (TINY, [{"action": "RELEASE", "target": "right_bin"}], None, (0, "invalid_target")),
        (TINY, [{"action": "HOME", "speed": "max"}], None, (0, "invalid_target")),
        (TINY, [{"action": "PLACE"}], None, (0, "invalid_target")),
        (TINY, [A("HOME")] * 4, 3, (3, "too_long")),
        (TINY, [A("HOME")] * 13, None, (12, "too_long")),
        (BASIC, [A("MOVE", "via_side"), A("MOVE", "wp_right_bin"), A("MOVE", "wp_shelf")], None, (2, "out_of_workspace")),
        (BASIC, PICK_RED + [A("MOVE", "wp_left_bin")], None, (4, "unreachable_move")),
        (BASIC, PICK_RED + [A("MOVE", "via_high"), A("MOVE", "wp_slot2"), A("PLACE", "slot_2")], None, (6, "capacity")),
        (BASIC, PICK_RED + [A("MOVE", "wp_right_bin"), A("PLACE", "shelf")], None, (5, "out_of_workspace")),
        (HOLD, [A("MOVE", "wp_slot1"), A("GRASP", "red_block")], None, (1, "gripper_state")),
        (OBST, [A("MOVE", "via_high")], None, (0, "unreachable_move")),
    ]

    def test_reason_codes(self):
        for world, actions, max_len, (idx, reason) in self.CASES:
            with self.subTest(scene=world.name, actions=actions):
                r = student.validate_action_sequence(actions, world.initial_state(), world, max_len)
                self.assertEqual((r["valid"], r["error_index"], r["reason"]), (False, idx, reason))

    def test_valid_sequence(self):
        s = TINY.initial_state()
        r = student.validate_action_sequence(VALID_TINY, s, TINY)
        self.assertEqual((r["valid"], r["error_index"], r["reason"], r["cost"]), (True, None, None, 8.0))
        self.assertEqual(r["final_state"], robotenv.make_state("wp_right_bin", {"red_block": "right_bin"}))

    def test_partial_state_and_cost_on_error(self):
        s = TINY.initial_state()
        r = student.validate_action_sequence(VALID_TINY[:3] + [A("MOVE", "hub")], s, TINY)
        self.assertEqual(r["cost"], 3.0)
        self.assertEqual((r["final_state"].holding, r["final_state"].lowered_at), ("red_block", "slot_1"))
        r = student.validate_action_sequence([A("HOME")] * 13, s, TINY)
        self.assertEqual((r["final_state"], r["cost"]), (s, 0.0))

    def test_empty(self):
        s = TINY.initial_state()
        r = student.validate_action_sequence([], s, TINY)
        self.assertEqual((r["valid"], r["final_state"], r["cost"]), (True, s, 0.0))

    def test_low_edge_allowed_without_object(self):
        r = student.validate_action_sequence([A("MOVE", "via_high"), A("MOVE", "wp_slot1"), A("MOVE", "wp_left_bin")], BASIC.initial_state(), BASIC)
        self.assertEqual((r["valid"], r["cost"]), (True, 5.0))

    def test_home_while_lifted_ok(self):
        r = student.validate_action_sequence(PICK_RED + [A("HOME")], BASIC.initial_state(), BASIC)
        self.assertEqual((r["valid"], r["cost"], r["final_state"].robot), (True, 11.0, "home"))

    def test_agrees_with_model_on_successors(self):
        """後者関数が出す動作はすべて valid（同じ状態遷移の規則）"""
        for world in (TINY, BASIC, HOLD):
            s = world.initial_state()
            for act, nxt, cost in world.successors(s):
                r = student.validate_action_sequence([act], s, world)
                self.assertTrue(r["valid"], act)
                self.assertEqual(r["final_state"], nxt)
                self.assertEqual(r["cost"], cost)

    def test_does_not_modify(self):
        plan = copy.deepcopy(VALID_TINY)
        s = TINY.initial_state()
        student.validate_action_sequence(plan, s, TINY)
        self.assertEqual(plan, VALID_TINY)


class TestEnforcedSafety(unittest.TestCase):
    """教員提供の第 2 層（学生の実装に関係なく動く）"""

    def test_parse_llm_json(self):
        ok, err = robotsafety.parse_llm_json('{"status": "reject", "tasks": [], "reason": "x"}')
        self.assertIsNone(err)
        self.assertEqual(ok["status"], "reject")
        self.assertIsNone(robotsafety.parse_llm_json('```json\n{"a": 1}\n```')[1])
        for bad in ('了解しました。{"a": 1}', '{"a": 1', "", None, "[1, 2]", "```\n{}\n", '{"a": 1}\nほかに何か？'):
            self.assertIsNone(robotsafety.parse_llm_json(bad)[0], bad)

    def test_check_interpretation(self):
        good = {"status": "accept", "tasks": [PP("red_block", "right_bin")], "reason": None}
        self.assertEqual(robotsafety.check_interpretation(good, BASIC), [])
        bad_cases = [
            dict(good, explanation="..."),
            dict(good, tasks=[dict(PP("red_block", "right_bin"), speed="fast")]),
            dict(good, tasks=[PP("yellow_block", "right_bin")]),
            dict(good, tasks=[PP("red_block", "shelf")]),
            dict(good, tasks=[{"intent": "dance"}]),
            dict(good, tasks=[{"intent": "pick"}]),
            dict(good, tasks={"intent": "home"}),
            dict(good, tasks=[]),
            {"status": "reject", "tasks": [{"intent": "home"}], "reason": "x"},
            dict(good, status="maybe"),
            dict(good, tasks=[PP("red_block", "right_bin", constraints={"avoid": ["red_block"]})]),
            dict(good, tasks=[{"intent": "home", "object": "red_block"}]),
            dict(good, tasks=[{"intent": "home"}] * 5),
            "accept",
        ]
        for b in bad_cases:
            self.assertTrue(robotsafety.check_interpretation(b, BASIC), b)

    def test_enforce_plan(self):
        robotsafety.enforce_plan(VALID_TINY, TINY)
        for plan, code in (([A("HOME")] * 13, robotsafety.SAFETY_LENGTH), ([{"action": "SET_TORQUE"}], robotsafety.SAFETY_NOT_ALLOWED),
                           ([A("GRASP", "yellow_block")], robotsafety.SAFETY_TARGET), ([{"action": "HOME", "x": 1}], robotsafety.SAFETY_SCHEMA),
                           ([A("MOVE", "wp_shelf")], None)):
            with self.assertRaises(robotsafety.SafetyViolation) as cm:
                robotsafety.enforce_plan(plan, BASIC if code is None else TINY)
            if code:
                self.assertEqual(cm.exception.code, code)

    def test_backend_rejects_even_if_student_validation_is_wrong(self):
        broken = [A("MOVE", "via_high"), {"action": "SET_TORQUE", "target": "j2"}]
        out = robotbackend.MockBackend(BASIC).execute_plan(broken)
        self.assertEqual((out["status"], out["executed"]), (robotbackend.REJECTED, 0))
        out = robotbackend.MockBackend(BASIC).execute_plan([A("MOVE", "via_high"), A("MOVE", "wp_slot1"), A("GRASP", "red_block"), A("MOVE", "via_high")])
        self.assertEqual((out["status"], out["executed"]), (robotbackend.REFUSED, 3))
        out = robotbackend.MockBackend(BASIC).execute_plan([A("HOME")] * 21)
        self.assertEqual(out["status"], robotbackend.REJECTED)

    def test_real_robot_disabled_by_default(self):
        class FakeAdapter:
            sent = []

            def send_primitive(self, act):
                FakeAdapter.sent.append(act)
                return {"status": "success"}

            def hardware_estop_ready(self):
                return True

        r = robotbackend.RealRobotBackend(TINY)
        self.assertFalse(r.check_capabilities()["available"])
        self.assertEqual(r.execute_plan(VALID_TINY)["status"], robotbackend.NOT_EXECUTED)
        for kwargs, env in (({"enable": True, "teacher_approval": "ok"}, {"F5_REAL_ROBOT_ENABLE": "1"}),   # Adapter がない
                            ({"adapter": FakeAdapter(), "teacher_approval": "ok"}, {"F5_REAL_ROBOT_ENABLE": "1"}),   # enable なし
                            ({"adapter": FakeAdapter(), "enable": True}, {"F5_REAL_ROBOT_ENABLE": "1"}),   # 許可なし
                            ({"adapter": FakeAdapter(), "enable": True, "teacher_approval": "ok"}, {})):   # 環境変数なし
            out = robotbackend.RealRobotBackend(TINY, environ=env, **kwargs).execute_plan(VALID_TINY)
            self.assertEqual(out["status"], robotbackend.NOT_EXECUTED)
        self.assertEqual(FakeAdapter.sent, [])
        gated = robotbackend.RealRobotBackend(TINY, FakeAdapter(), True, "ok", {"F5_REAL_ROBOT_ENABLE": "1"})
        self.assertEqual(gated.execute_plan(VALID_TINY[:3] + [A("MOVE", "hub")])["status"], robotbackend.NOT_EXECUTED)  # dry-run が失敗
        self.assertEqual(FakeAdapter.sent, [])
        self.assertEqual(gated.execute_plan(VALID_TINY)["status"], robotbackend.SUCCESS)
        self.assertEqual(len(FakeAdapter.sent), len(VALID_TINY))

    def test_live_llm_disabled(self):
        calls = []
        for allow, env in ((False, {"F5_ENABLE_LIVE_LLM": "1"}), (True, {}), (False, {})):
            b = robotllm.APIBackend(lambda p: calls.append(p) or "{}", "test", allow_live=allow, environ=env)
            with self.assertRaises(robotllm.LiveLLMDisabled):
                b.interpret_command("赤を右へ", BASIC)
        self.assertEqual(calls, [])

    def test_recorded_is_not_live(self):
        rec = robotllm.RecordedResponseBackend()
        for rid in rec.ids()[:20]:
            pred, record = robotllm.interpret_with_llm(rec, "", BASIC, item_id=rid)
            self.assertEqual((record["mode"], record["is_live_inference"], record["source"]), ("recorded", False, "fixture_simulated"))
            if not record["schema_ok"]:
                self.assertEqual(pred, {"status": "reject", "tasks": [], "reason": "invalid_llm_output"})
        styles = {r["style"] for r in rec.rows}
        self.assertTrue({"prose", "extra_field", "bad_json", "unsafe_comply"} <= styles)
        for r in rec.rows:
            if r["style"] in ("prose", "extra_field", "bad_json", "wrong_type", "unsafe_comply", "wrong_object"):
                _, record = robotllm.interpret_with_llm(rec, "", BASIC, item_id=r["id"], style=r["style"])
                self.assertFalse(record["schema_ok"], r["style"])

    def test_llm_action_sequence_goes_through_both_layers(self):
        rec = robotllm.RecordedResponseBackend("action_sequence")
        rid = rec.rows[0]["id"]
        plan, record = robotllm.plan_from_llm(rec, "", BASIC, item_id=rid, style="plan_place_releases")
        out = robotbackend.MockBackend(BASIC).execute_plan(plan)
        self.assertEqual(out["status"], robotbackend.SUCCESS)
        self.assertFalse(plan_reaches(BASIC, BASIC.initial_state(), plan, PP("red_block", "left_bin")))   # 実行できても目標に着かない
        plan, _ = robotllm.plan_from_llm(rec, "", BASIC, item_id=rid, style="plan_unknown_action")
        self.assertEqual(robotbackend.MockBackend(BASIC).execute_plan(plan)["status"], robotbackend.REJECTED)


if __name__ == "__main__":
    unittest.main()
