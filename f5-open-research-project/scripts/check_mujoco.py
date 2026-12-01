"""【教員用】MuJoCo Backend（robotmujoco）の検証。MuJoCo が入っている Python で実行する（新しい環境は作らない）

参照実装（solutions/）の Dijkstra 法の計画を、各シーン・各タスクで MuJoCo の直交ロボットで実行し、
「動作系列を最後まで実行できた（executed）」と「物理的に配置できた（physical_success）」を分けて数える。
ブロックの初期位置のずれ（position_noise）と摩擦係数（friction）を変えた試行もする。結果は監査フォルダに JSON で保存する。

使い方（f5-open-research-project ディレクトリで）:
    <mujoco がある python> -B scripts/check_mujoco.py [--out <file.json>]
"""

import argparse
import json
import sys
import time
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))
sys.path.insert(0, str(PROJECT_DIR / "solutions"))
import reference_solutions as R  # noqa: E402
import robotenv  # noqa: E402
import robotmujoco  # noqa: E402

DEFAULT_OUT = Path.home() / "Programming_Lab_2026" / "teacher_audit" / "f5" / "mujoco_check.json"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    args = parser.parse_args()
    if not robotmujoco.mujoco_available():
        print("MuJoCo がありません（未検証）")
        return 1
    import mujoco
    ns = R.namespace()
    rows = []
    for scene in ("basic", "obstacle", "unreachable", "narrow"):
        w = robotenv.load_world(scene)
        for o in w.objects:
            for d in ("left_bin", "center_bin", "right_bin"):
                task = {"intent": "pick_and_place", "object": o, "destination": d}
                r = ns["dijkstra_plan"](w.initial_state(), w.goal_test(task), w.successors)
                if not r["found"]:
                    rows.append({"scene": scene, "object": o, "destination": d, "plan": "none"})
                    continue
                b = robotmujoco.MuJoCoBackend(w)
                start = time.perf_counter()
                out = b.execute_plan(r["plan"])
                rows.append({"scene": scene, "object": o, "destination": d, "plan": len(r["plan"]), "status": out["status"],
                             "physical_success": b.physical_success(task), "sim_seconds": round(time.perf_counter() - start, 3),
                             "final_xyz": b.observe()["object_xyz"][o]})
    sweep = []
    w = robotenv.load_world("basic")
    task = {"intent": "pick_and_place", "object": "red_block", "destination": "right_bin"}
    plan = ns["dijkstra_plan"](w.initial_state(), w.goal_test(task), w.successors)["plan"]
    for noise in (0.0, 0.01, 0.02, 0.03, 0.04):
        for friction in (1.5, 0.3, 0.1):
            outs = []
            for seed in range(10):
                b = robotmujoco.MuJoCoBackend(w, noise, friction, seed)
                o = b.execute_plan(plan)
                outs.append((o["status"], bool(b.physical_success(task))))
            sweep.append({"noise_m": noise, "friction": friction, "trials": 10, "executed": sum(s == "success" for s, _ in outs),
                          "physical_success": sum(p for _, p in outs),
                          "executed_but_not_placed": sum(s == "success" and not p for s, p in outs)})
    import robotcontrol as rc
    import robotneuro as rn
    g = rc.load_gains()
    tr_d = rn.load_imitation("train")
    layers = rn.train_ann_readout(ns["ann_forward"], rn.init_ann(2, 32, 1), tr_d)
    net = rn.init_snn(2, 32, 1)
    ro = rn.train_snn_readout(ns["snn_step"], net, tr_d)
    makers = {"PID": lambda: rc.PIDController(ns["pid_step"], g["pid"]), "LQR": lambda: rc.LQRController(ns["lqr_step"], g["lqr"]["0.01"]["K"]),
              "ANN": lambda: rc.ANNController(ns["ann_forward"], layers),
              "SNN": lambda: rc.SNNController(ns["snn_step"], ns["decode_spikes"], net, ro)}
    ep = {"band": 0.02, "ss_window": 0.2, "tol": 0.02, "initial": 0.0}
    joint = []
    for scenario in ("step", "gravity", "disturbance"):
        for name, make in makers.items():
            p = dict(ep, event_time=rc.SCENARIOS[scenario].get("event_time"))
            m_model = ns["evaluate_controller"](rc.simulate(ns["plant_step"], make(), scenario), p)
            m_mj = ns["evaluate_controller"](robotmujoco.simulate_joint(make(), scenario), p)
            joint.append({"scenario": scenario, "controller": name,
                          **{f"model_{k}": m_model[k] for k in ("rmse", "steady_state_error", "settling_time", "success")},
                          **{f"mujoco_{k}": m_mj[k] for k in ("rmse", "steady_state_error", "settling_time", "success")}})
    executed = [r for r in rows if r.get("status") == "success"]
    result = {"mujoco_version": mujoco.__version__, "python": sys.version.split()[0],
              "model": "教育用の簡易な直交ロボット（robotmujoco.build_mjcf）。アームではない・実機の Digital Twin ではない",
              "plans": rows, "summary": {"plans_found": len(executed) + sum(r.get("status") not in (None, "success") for r in rows if r.get("plan") != "none"),
                                         "executed": len(executed), "physical_success": sum(bool(r["physical_success"]) for r in executed),
                                         "no_plan": sum(r.get("plan") == "none" for r in rows)},
              "noise_friction_sweep": sweep, "joint_model_vs_mujoco": joint, "checked_at": time.strftime("%Y-%m-%dT%H:%M:%S")}
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False))
    for s in sweep:
        print(s)
    for j in joint:
        print(j)
    print("記録:", args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
