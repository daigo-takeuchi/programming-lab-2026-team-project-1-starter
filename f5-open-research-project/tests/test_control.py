"""Route E：運動制御（plant_step・pid_step・lqr_step・evaluate_controller）と、教員提供の robotcontrol。未実装の課題はスキップ"""

import copy
import math
import unittest

import robotcontrol as rc
from tests.notebook_tasks import student

P0 = {"J": 0.02, "b": 0.05, "g_l": 0.0}
GAINS = {"kp": 2.0, "ki": 1.0, "kd": 0.5, "i_limit": 10.0}
S0 = {"integral": 0.0, "prev_error": None}
EP = {"band": 0.02, "ss_window": 0.3, "tol": 0.02, "initial": 0.0}


def hand_trace(theta, ref, period=0.1, diverged=False):
    n = len(theta)
    return {"t": [k * period for k in range(n)], "theta": theta, "ref": ref, "u": [0.5] * n, "saturated": [k < 2 for k in range(n)],
            "diverged": diverged, "period": period}


class TestPlant(unittest.TestCase):
    def test_values(self):
        f = student.plant_step
        self.assertEqual(f([0.0, 0.0], 0.0, P0, 0.001), [0.0, 0.0])
        for got, exp in zip(f([0.0, 0.0], 1.0, P0, 0.001), [5e-05, 0.05]):
            self.assertAlmostEqual(got, exp)
        for got, exp in zip(f([0.0, 2.0], 0.0, P0, 0.01), [0.0195, 1.95]):
            self.assertAlmostEqual(got, exp)
        for got, exp in zip(f([math.pi / 2, 0.0], 0.0, {"J": 0.02, "b": 0.0, "g_l": 0.3}, 0.01), [math.pi / 2 - 0.0015, -0.15]):
            self.assertAlmostEqual(got, exp)

    def test_semi_implicit(self):
        """θ は新しい ω で進める（陽的 Euler 法なら θ は 0 のまま）"""
        th, om = student.plant_step([0.0, 0.0], 1.0, P0, 0.01)
        self.assertAlmostEqual(th, 0.01 * om)
        self.assertGreater(th, 0.0)

    def test_sign_and_errors(self):
        self.assertLess(student.plant_step([0.0, 0.0], -1.0, P0, 0.001)[1], 0)
        with self.assertRaises(ValueError):
            student.plant_step([0.0, 0.0], 0.0, P0, 0.0)
        x = [0.1, 0.2]
        student.plant_step(x, 0.5, P0, 0.001)
        self.assertEqual(x, [0.1, 0.2])

    def test_energy_decays_without_input(self):
        x = [0.0, 3.0]
        for _ in range(2000):
            x = student.plant_step(x, 0.0, P0, 0.001)
        self.assertLess(abs(x[1]), 3.0 * math.exp(-0.05 / 0.02 * 2.0) * 1.05)


class TestPID(unittest.TestCase):
    def test_sequence(self):
        u, s = student.pid_step(0.5, S0, GAINS, 0.1)
        self.assertAlmostEqual(u, 1.05)
        self.assertEqual(s["prev_error"], 0.5)
        self.assertAlmostEqual(s["integral"], 0.05)
        u, s = student.pid_step(0.3, s, GAINS, 0.1)
        self.assertAlmostEqual(u, -0.32)
        self.assertAlmostEqual(s["integral"], 0.08)

    def test_zero_sign_limit(self):
        self.assertEqual(student.pid_step(0.0, S0, GAINS, 0.1)[0], 0.0)
        self.assertGreater(student.pid_step(0.2, S0, GAINS, 0.01)[0], 0)
        self.assertLess(student.pid_step(-0.2, S0, GAINS, 0.01)[0], 0)
        self.assertAlmostEqual(student.pid_step(10.0, S0, dict(GAINS, i_limit=0.1), 0.1)[1]["integral"], 0.1)
        self.assertAlmostEqual(student.pid_step(-10.0, S0, dict(GAINS, i_limit=0.1), 0.1)[1]["integral"], -0.1)
        no_limit = {"kp": 0.0, "ki": 1.0, "kd": 0.0}
        self.assertAlmostEqual(student.pid_step(10.0, S0, no_limit, 0.1)[0], 1.0)

    def test_state_not_modified_and_errors(self):
        s = {"integral": 0.2, "prev_error": 0.1}
        before = copy.deepcopy(s)
        student.pid_step(0.3, s, GAINS, 0.1)
        self.assertEqual(s, before)
        with self.assertRaises(ValueError):
            student.pid_step(0.1, S0, GAINS, 0.0)


class TestLQR(unittest.TestCase):
    def test_values(self):
        self.assertAlmostEqual(student.lqr_step([0.1, -0.2], [0.5, 0.0], [[2.0, 0.5]]), 0.9)
        self.assertEqual(student.lqr_step([0.5, 0.0], [0.5, 0.0], [[2.0, 0.5]]), 0.0)
        self.assertLess(student.lqr_step([0.6, 0.0], [0.5, 0.0], [[2.0, 0.5]]), 0)
        with self.assertRaises(ValueError):
            student.lqr_step([0.1], [0.5, 0.0], [[2.0, 0.5]])

    def test_closed_loop_with_teacher_gain(self):
        K = rc.load_gains()["lqr"]["0.01"]["K"]
        tr = rc.simulate(student.plant_step, rc.LQRController(student.lqr_step, K), "step")
        self.assertFalse(tr["diverged"])
        self.assertLess(abs(tr["ref"][-1] - tr["theta"][-1]), 1e-3)


class TestEvaluate(unittest.TestCase):
    TH = [0.2, 0.6, 0.9, 1.1, 1.05, 1.0, 0.99, 1.0, 1.0, 1.0]

    def test_hand_trace(self):
        m = student.evaluate_controller(hand_trace(self.TH, [1.0] * 10), EP)
        self.assertEqual(set(m), {"rmse", "steady_state_error", "overshoot_pct", "settling_time", "recovery_time", "control_effort",
                                  "saturation_rate", "diverged", "success"})
        self.assertAlmostEqual(m["rmse"], math.sqrt(0.08226))
        self.assertAlmostEqual(m["steady_state_error"], 0.0)
        self.assertAlmostEqual(m["overshoot_pct"], 10.0)
        self.assertAlmostEqual(m["settling_time"], 0.5)
        self.assertAlmostEqual(m["control_effort"], 0.25)
        self.assertAlmostEqual(m["saturation_rate"], 0.2)
        self.assertIsNone(m["recovery_time"])
        self.assertTrue(m["success"])

    def test_recovery_and_special_cases(self):
        self.assertAlmostEqual(student.evaluate_controller(hand_trace(self.TH, [1.0] * 10), dict(EP, event_time=0.3))["recovery_time"], 0.2)
        m = student.evaluate_controller(hand_trace(self.TH, [0.1 * k for k in range(10)]), EP)
        self.assertEqual((m["overshoot_pct"], m["settling_time"]), (None, None))
        self.assertFalse(student.evaluate_controller(hand_trace(self.TH, [1.0] * 10, diverged=True), EP)["success"])
        self.assertEqual(student.evaluate_controller(hand_trace([0.0] * 10, [1.0] * 10), EP)["settling_time"], math.inf)
        self.assertEqual(student.evaluate_controller(hand_trace([1.0] * 10, [1.0] * 10), EP)["settling_time"], 0.0)
        # 一度許容幅に入ってから外れる場合は、最後に外れた後の時刻
        self.assertAlmostEqual(student.evaluate_controller(hand_trace([0.5, 0.99, 1.05, 1.0, 1.0, 1.0], [1.0] * 6), EP)["settling_time"], 0.3)
        neg = student.evaluate_controller(hand_trace([-v for v in self.TH], [-1.0] * 10), EP)
        self.assertAlmostEqual(neg["overshoot_pct"], 10.0)
        self.assertGreater(student.evaluate_controller(hand_trace(self.TH, [1.0] * 10), dict(EP, ss_window=1.0))["steady_state_error"], 0.0)
        with self.assertRaises(ValueError):
            student.evaluate_controller(hand_trace([], []), EP)


class TestTeacherControl(unittest.TestCase):
    """教員提供の robotcontrol（学生の実装がなくても実行される）"""

    def test_dlqr_matches_stored_gains(self):
        g = rc.load_gains()
        A, B = rc.linear_model(rc.plant_params())
        for T, v in g["lqr"].items():
            Ad, Bd = rc.discretize(A, B, float(T))
            K, P = rc.dlqr(Ad, Bd, g["Q"], g["R"])
            for a, b in zip(K[0], v["K"][0]):
                self.assertAlmostEqual(a, b, places=8)

    def test_discretization_exact_for_simple_system(self):
        """A=0、B=1（積分器）なら Ad=1、Bd=T"""
        Ad, Bd = rc.discretize([[0.0]], [[1.0]], 0.1)
        self.assertAlmostEqual(Ad[0][0], 1.0)
        self.assertAlmostEqual(Bd[0][0], 0.1)

    def test_saturation_and_nan(self):
        class Big(rc.Controller):
            def raw(self, x, r):
                return 5.0
        c = Big()
        self.assertEqual(c.step((0, 0), (0, 0)), 1.0)
        self.assertTrue(c.saturated)

        class Bad(rc.Controller):
            def raw(self, x, r):
                return float("nan")
        with self.assertRaises(FloatingPointError):
            Bad().step((0, 0), (0, 0))

    def test_simulate_detects_divergence(self):
        explode = lambda x, u, p, dt: [x[0] + 1000.0, x[1]]    # noqa: E731
        lqr = rc.LQRController(lambda x, r, K: 0.0, [[0.0, 0.0]])
        tr = rc.simulate(explode, lqr, "step")
        self.assertTrue(tr["diverged"])
        self.assertEqual(len(tr["t"]), 1)

    def test_limits_and_timing(self):
        with self.assertRaises(ValueError):
            rc.simulate(lambda x, u, p, dt: x, rc.LQRController(lambda x, r, K: 0.0, [[0, 0]]),
                        dict(rc.SCENARIOS["step"], duration=1000.0))
        s = rc.timing_summary([0.001, 0.002, 0.003, 0.004], 0.01, 0.25)
        self.assertEqual((s["n"], s["deadline_miss_rate"]), (4, 0.5))
        self.assertAlmostEqual(s["max_us"], 4000.0)

    def test_controller_reset_and_reproducible(self):
        pid = rc.PIDController(lambda e, s, g, dt: (e, {"integral": s["integral"] + e, "prev_error": e}), {"kp": 1})
        pid.step((0, 0), (1, 0))
        self.assertNotEqual(pid.state["integral"], 0.0)
        pid.reset()
        self.assertEqual(pid.state, {"integral": 0.0, "prev_error": None})
        plant = lambda x, u, p, dt: [x[0] + dt * x[1], x[1] + dt * (u - p["b"] * x[1]) / p["J"]]   # noqa: E731
        a = rc.simulate(plant, rc.LQRController(lambda x, r, K: -sum(k * (xi - ri) for k, xi, ri in zip(K[0], x, r)), [[2.0, 0.2]]), "noise", seed=3)
        b = rc.simulate(plant, rc.LQRController(lambda x, r, K: -sum(k * (xi - ri) for k, xi, ri in zip(K[0], x, r)), [[2.0, 0.2]]), "noise", seed=3)
        self.assertEqual(a["theta"], b["theta"])


if __name__ == "__main__":
    unittest.main()
