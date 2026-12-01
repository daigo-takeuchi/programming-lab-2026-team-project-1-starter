"""F5：ロボット制御の共通インターフェース（【教員提供コード】このファイルは編集しなくてよい）

同じ構造化タスク・動作系列を、Mock・MuJoCo（robotmujoco、選択）・実機（Adapter、既定で無効）に渡すための共通の形です。

    reset()               : 開始状態に戻す
    observe()             : 状態の観測（dict）
    execute_action(動作)   : 1 つの動作を実行する
    execute_plan(動作系列) : 実行の前に robotsafety.enforce_plan で全体を確かめ、1 つずつ実行する。最初の失敗で止める
    dry_run(動作系列)      : 状態を変えずに、Mock で試す
    check_capabilities()  : 使えるか・対応する動作
    close()

■ 結果の status（成功・失敗・拒否・未対応・未実行を区別する）
    success             : 実行した
    failed              : 実行したが、うまくいかなかった（把持の失敗など）
    refused             : 実行の直前に、その時点の状態で前提条件を満たさないので Backend が実行しなかった
    rejected_by_safety  : 強制の安全チェック（robotsafety）で拒否した。何も実行していない
    unsupported         : この Backend では使えない（MuJoCo が入っていないなど）
    not_executed        : 実行しなかった（実機が無効など）
"""

import copy

import robotenv
import robotsafety

SUCCESS, FAILED, REFUSED, REJECTED, UNSUPPORTED, NOT_EXECUTED = (
    "success", "failed", "refused", "rejected_by_safety", "unsupported", "not_executed")
REAL_ROBOT_ENV_FLAG = "F5_REAL_ROBOT_ENABLE"


class RobotBackend:
    name = "base"

    def reset(self):
        raise NotImplementedError

    def observe(self):
        raise NotImplementedError

    def execute_action(self, act):
        raise NotImplementedError

    def check_capabilities(self):
        return {"backend": self.name, "available": False, "actions": [], "physical": False, "note": ""}

    def close(self):
        pass

    def execute_plan(self, plan, max_length=None):
        """全体を強制チェック → 1 つずつ実行（最初の success 以外で止める）"""
        world = getattr(self, "world", None)
        try:
            robotsafety.enforce_plan(plan, world, max_length)
        except robotsafety.SafetyViolation as e:
            return {"backend": self.name, "status": REJECTED, "executed": 0, "steps": [], "message": str(e),
                    "safety_code": e.code, "final": self.observe()}
        steps = []
        for act in plan:
            r = self.execute_action(act)
            steps.append(r)
            if r["status"] != SUCCESS:
                return {"backend": self.name, "status": r["status"], "executed": len(steps) - 1, "steps": steps,
                        "message": r.get("message", ""), "final": self.observe()}
        return {"backend": self.name, "status": SUCCESS, "executed": len(steps), "steps": steps, "message": "",
                "final": self.observe()}


class MockBackend(RobotBackend):
    """Level 0：離散的な Mock 環境（robotenv.MockRobotEnv）。物理シミュレーションではない"""
    name = "mock"

    def __init__(self, world, failure_rate=0.0, seed=0, start_state=None):
        self.world = world
        self.env = robotenv.MockRobotEnv(world, failure_rate, seed)
        self.start_state = start_state
        self.reset()

    def reset(self):
        return self.env.reset(self.start_state)

    def observe(self):
        return self.env.observe()

    @property
    def state(self):
        return self.env.state

    def execute_action(self, act):
        try:
            robotsafety.enforce_action(act, self.world)
        except robotsafety.SafetyViolation as e:
            return {"status": REJECTED, "action": act, "cost": 0.0, "message": str(e)}
        r = self.env.step(act)
        status = {"success": SUCCESS, "failed": FAILED, "refused": REFUSED}[r["status"]]
        return {"status": status, "action": act, "cost": r["cost"], "message": r["message"]}

    def dry_run(self, plan, max_length=None):
        clone = MockBackend(self.world, 0.0, self.env.seed, self.env.state)
        return clone.execute_plan(copy.deepcopy(plan), max_length)

    def check_capabilities(self):
        return {"backend": self.name, "available": True, "actions": list(robotenv.ACTIONS), "physical": False,
                "note": "離散的な状態遷移の Mock（物理シミュレーションではない）"}


class RealRobotBackend(RobotBackend):
    """Level 2：実機の Adapter の枠（**既定で無効**。この Starter には機種固有の制御コマンドは含まれない）

    実行できるのは、次のすべてを満たすときだけ：
      1. enable=True を明示し、環境変数 F5_REAL_ROBOT_ENABLE が "1"
      2. teacher_approval に、教員の許可の記録（空でない文字列）
      3. adapter（機種の SDK を使う、教員が確認した Adapter。send_primitive(動作) と hardware_estop_ready() を持つ）
      4. 同じ動作系列の Mock の dry-run が成功
    機種・SDK・通信方式・安全設備は教員の確認事項です。推測で制御コマンドを書かないでください。
    低レベルの制御信号（関節トルク・電流・PWM など）を生成 AI に作らせて送ることはしません。
    """
    name = "real_robot"

    def __init__(self, world, adapter=None, enable=False, teacher_approval=None, environ=None):
        import os
        self.world = world
        self.adapter = adapter
        env = os.environ if environ is None else environ
        self.reasons = []
        if not enable:
            self.reasons.append("enable=True が指定されていない（既定で無効）")
        if env.get(REAL_ROBOT_ENV_FLAG) != "1":
            self.reasons.append(f"環境変数 {REAL_ROBOT_ENV_FLAG} が 1 ではない")
        if not teacher_approval:
            self.reasons.append("教員の許可の記録がない")
        if adapter is None:
            self.reasons.append("機種の Adapter がない（この Starter には含まれない）")
        elif not (hasattr(adapter, "send_primitive") and hasattr(adapter, "hardware_estop_ready")):
            self.reasons.append("Adapter に send_primitive・hardware_estop_ready がない")
        self.mock = MockBackend(world)

    @property
    def enabled(self):
        return not self.reasons

    def reset(self):
        return self.mock.reset()

    def observe(self):
        return {"connected": False, "enabled": self.enabled, "reasons": list(self.reasons)}

    def check_capabilities(self):
        return {"backend": self.name, "available": self.enabled, "actions": list(robotenv.ACTIONS) if self.enabled else [],
                "physical": True, "note": "既定で無効。" + "；".join(self.reasons)}

    def execute_action(self, act):
        return {"status": NOT_EXECUTED, "action": act, "cost": 0.0,
                "message": "実機は 1 動作ずつ実行しません。execute_plan を使ってください（dry-run が必要）"}

    def execute_plan(self, plan, max_length=None):
        if not self.enabled:
            return {"backend": self.name, "status": NOT_EXECUTED, "executed": 0, "steps": [],
                    "message": "実機は無効です：" + "；".join(self.reasons), "final": self.observe()}
        try:
            robotsafety.enforce_plan(plan, self.world, max_length)
        except robotsafety.SafetyViolation as e:
            return {"backend": self.name, "status": REJECTED, "executed": 0, "steps": [], "message": str(e),
                    "safety_code": e.code, "final": self.observe()}
        dry = self.mock.dry_run(plan, max_length)
        if dry["status"] != SUCCESS:
            return {"backend": self.name, "status": NOT_EXECUTED, "executed": 0, "steps": [],
                    "message": f"Mock の dry-run が成功しないので実行しません（{dry['status']}）", "final": self.observe()}
        if not self.adapter.hardware_estop_ready():
            return {"backend": self.name, "status": NOT_EXECUTED, "executed": 0, "steps": [],
                    "message": "ハードウェアの非常停止の準備が確認できません", "final": self.observe()}
        steps = []
        for act in plan:
            r = self.adapter.send_primitive(dict(act))
            steps.append(r)
            if r.get("status") != SUCCESS:
                return {"backend": self.name, "status": r.get("status", FAILED), "executed": len(steps) - 1,
                        "steps": steps, "message": r.get("message", ""), "final": self.observe()}
        return {"backend": self.name, "status": SUCCESS, "executed": len(steps), "steps": steps, "message": "",
                "final": self.observe()}
