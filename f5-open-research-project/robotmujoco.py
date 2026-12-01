"""F5：MuJoCo Backend（Level 1・選択。【教員提供コード】このファイルは編集しなくてよい）

MuJoCo（https://mujoco.org/ 、Apache License 2.0）が入っている環境でだけ動きます。入っていなければ
check_capabilities() が available=False を返し、execute_* は status="unsupported" を返します（エラーにしない）。

■ モデル：**教育用の簡易な直交ロボット（ガントリー）**
  x・y・z の 3 つの直動関節と、2 本の指（直動）のグリッパーです。モデルはこのファイルの中で MJCF の文字列として作ります
  （外部のモデルファイル・ダウンロードは使わない）。
  - **ロボットアームではありません。** PiPER などの実機の形状・自由度・動特性とは違います。実機の Digital Twin ではありません。
  - 関節の制御（位置制御のアクチュエータ）と軌道の補間（直線補間）は、このモジュールが担当します。学生の課題ではありません。
  - ブロックは自由に動く剛体で、把持・持ち上げ・配置は**物理シミュレーションの接触と摩擦**で行います
    （物体の位置を直接書き換えて「成功」にすることはしません）。
  - 障害物（通れない位置）は、離散的なモデルの中だけのものです（MuJoCo の中には置きません）。

■ 実行の流れ（各動作）
  1. robotsafety の強制チェック（Backend 共通）
  2. 離散的なモデル（robotenv）で前提条件を確かめる（満たさなければ refused。物理的には動かさない）
  3. 物理シミュレーション：MOVE・HOME は安全な高さで水平に移動、GRASP は下降して指を閉じる、LIFT は上昇、
     PLACE は配置先へ下降、RELEASE は指を開いて上昇
  4. 物理的な確認：LIFT の後にブロックが持ち上がっていなければ failed（把持の失敗）。RELEASE の後のブロックの位置を記録
  physical_success(task) で、ブロックが実際に配置先の範囲の中にあるかを確かめます。
"""

import robotenv
import robotsafety
from robotbackend import FAILED, REFUSED, REJECTED, SUCCESS, UNSUPPORTED, RobotBackend

TRANSIT_Z = 0.25          # 移動するときの高さ [m]
GRASP_Z = 0.105           # 把持するときの台車の高さ（指の下端がテーブルの少し上）
PLACE_Z = 0.11
FINGER_CLOSED = 0.035     # 指の閉じ量（ブロックの幅 4 cm を挟む）
SPEED = 0.25              # 移動の速さ [m/s]（直線補間）
BIN_HALF = 0.075          # 箱の内側の半分の幅
SLOT_HALF = 0.03


def mujoco_available():
    try:
        import mujoco  # noqa: F401
        return True
    except Exception:          # noqa: BLE001  入っていない・読み込めない
        return False


def build_mjcf(world, friction=1.5):
    """World の座標から MJCF（文字列）を作る。friction：接触の摩擦係数（小さいとすべりやすい）"""
    bodies = []
    for loc, info in sorted(world.locations.items()):
        if info["kind"] != "bin" or not world.in_workspace(info["approach"]):
            continue
        x, y = info["x"], info["y"]
        h, t, wh = BIN_HALF + 0.005, 0.005, 0.015
        walls = [(0, h, h, t), (0, -h, h, t), (h, 0, t, h), (-h, 0, t, h)]
        geoms = "".join(f'<geom type="box" pos="{dx} {dy} {wh}" size="{sx} {sy} {wh}" rgba=".6 .5 .3 1"/>' for dx, dy, sx, sy in walls)
        bodies.append(f'<body name="{loc}" pos="{x} {y} 0">{geoms}</body>')
    colors = {"red": "1 0 0 1", "blue": "0 0 1 1", "green": "0 .7 0 1", "yellow": "1 1 0 1"}
    for obj in world.objects:
        loc = world.object_info[obj]["start"]
        x, y = world.locations[loc]["x"], world.locations[loc]["y"]
        rgba = colors.get(world.object_info[obj].get("color"), ".5 .5 .5 1")
        bodies.append(f'<body name="{obj}" pos="{x} {y} 0.021"><freejoint/>'
                      f'<geom type="box" size="0.02 0.02 0.02" mass="0.05" rgba="{rgba}"/></body>')
    hx, hy = world.waypoints[world.home]["x"], world.waypoints[world.home]["y"]
    return f"""
<mujoco model="f5_educational_gantry">
  <option timestep="0.002" gravity="0 0 -9.81"/>
  <default><geom friction="{friction} 0.02 0.001" condim="4"/></default>
  <worldbody>
    <light pos="0 0 2"/>
    <geom name="table" type="plane" size="1 1 0.1" rgba=".85 .85 .85 1"/>
    <body name="carriage" pos="0 0 0.4">
      <joint name="x" type="slide" axis="1 0 0" range="-0.6 0.6"/>
      <joint name="y" type="slide" axis="0 1 0" range="-0.6 0.6"/>
      <joint name="z" type="slide" axis="0 0 1" range="-0.38 0.1"/>
      <geom type="box" size="0.03 0.03 0.02" mass="0.5" rgba=".2 .2 .2 1"/>
      <body name="finger_l" pos="0 0.05 -0.06">
        <joint name="finger_l" type="slide" axis="0 -1 0" range="0 0.04"/>
        <geom type="box" size="0.012 0.006 0.04" mass="0.05" rgba=".3 .3 .9 1"/>
      </body>
      <body name="finger_r" pos="0 -0.05 -0.06">
        <joint name="finger_r" type="slide" axis="0 1 0" range="0 0.04"/>
        <geom type="box" size="0.012 0.006 0.04" mass="0.05" rgba=".3 .3 .9 1"/>
      </body>
    </body>
    {''.join(bodies)}
  </worldbody>
  <actuator>
    <position joint="x" kp="400" kv="60"/><position joint="y" kp="400" kv="60"/><position joint="z" kp="600" kv="80"/>
    <position joint="finger_l" kp="100" kv="5" ctrlrange="0 0.04"/><position joint="finger_r" kp="100" kv="5" ctrlrange="0 0.04"/>
  </actuator>
  <keyframe><key name="home" qpos="{hx} {hy} {TRANSIT_Z - 0.4} 0 0 {' '.join(_free_qpos(world))}" ctrl="{hx} {hy} {TRANSIT_Z - 0.4} 0 0"/></keyframe>
</mujoco>"""


def _free_qpos(world):
    out = []
    for obj in world.objects:
        loc = world.object_info[obj]["start"]
        out += [str(world.locations[loc]["x"]), str(world.locations[loc]["y"]), "0.021", "1", "0", "0", "0"]
    return out


class MuJoCoBackend(RobotBackend):
    """Level 1：MuJoCo の物理シミュレーション（教育用の直交ロボット）。MuJoCo がなければ unsupported"""
    name = "mujoco"

    def __init__(self, world, position_noise=0.0, friction=1.5, seed=0):
        """position_noise：ブロックの初期位置のずれの最大値 [m]（一様乱数、seed で固定）。friction：摩擦係数"""
        self.world = world
        self.position_noise = float(position_noise)
        self.friction = float(friction)
        self.seed = seed
        self.available = mujoco_available() and not world.scene.get("start_holding")
        self.reason = "" if self.available else ("MuJoCo が入っていない" if not mujoco_available()
                                                 else "開始時に物体を持っているシーンには対応していない")
        self.trace = []
        if self.available:
            import mujoco
            self.mj = mujoco
            self.model = mujoco.MjModel.from_xml_string(build_mjcf(world, self.friction))
            self.data = mujoco.MjData(self.model)
        self.reset()

    # ---- 共通インターフェース --------------------------------------------
    def reset(self):
        self.state = self.world.initial_state()
        self.trace = []
        if self.available:
            self.mj.mj_resetDataKeyframe(self.model, self.data, 0)
            if self.position_noise:
                import random
                rng = random.Random(self.seed)
                for obj in self.world.objects:
                    adr = self.model.jnt_qposadr[self.model.body(obj).jntadr[0]]
                    self.data.qpos[adr] += rng.uniform(-self.position_noise, self.position_noise)
                    self.data.qpos[adr + 1] += rng.uniform(-self.position_noise, self.position_noise)
            self.target = list(self.data.ctrl[:])
            self._settle(300)
        return self.state

    def check_capabilities(self):
        return {"backend": self.name, "available": self.available, "actions": list(robotenv.ACTIONS) if self.available else [],
                "physical": True, "note": "教育用の簡易な直交ロボット（アームではない・実機の Digital Twin ではない）"
                + ("" if self.available else f"。使えない：{self.reason}")}

    def observe(self):
        obs = {"robot": self.state.robot, "holding": self.state.holding, "lowered_at": self.state.lowered_at,
               "objects": dict(self.state.objects)}
        if self.available:
            obs["object_xyz"] = {o: [round(float(v), 4) for v in self.data.body(o).xpos] for o in self.world.objects}
            obs["carriage_xyz"] = [round(float(v), 4) for v in self.data.body("carriage").xpos]
        return obs

    def execute_plan(self, plan, max_length=None):
        if not self.available:
            return {"backend": self.name, "status": UNSUPPORTED, "executed": 0, "steps": [], "message": self.reason,
                    "final": self.observe()}
        return super().execute_plan(plan, max_length)

    def execute_action(self, act):
        if not self.available:
            return {"status": UNSUPPORTED, "action": act, "cost": 0.0, "message": self.reason}
        try:
            robotsafety.enforce_action(act, self.world)
        except robotsafety.SafetyViolation as e:
            return {"status": REJECTED, "action": act, "cost": 0.0, "message": str(e)}
        try:
            nxt, cost = self.world._apply(self.state, act)
        except robotenv.ActionRefused as e:
            return {"status": REFUSED, "action": act, "cost": 0.0, "message": str(e)}
        name, target = act["action"], act.get("target")
        if name == "HOME":
            p = self.world.waypoints[self.world.home]
            self._go(z=TRANSIT_Z)
            self._go(x=p["x"], y=p["y"])
        elif name == "MOVE":
            p = self.world.waypoints[target]
            self._go(z=TRANSIT_Z)
            self._go(x=p["x"], y=p["y"])
        elif name == "GRASP":
            loc = self.world.locations[self.world.location_of(self.state, target)]
            self._go(x=loc["x"], y=loc["y"])
            self._go(z=GRASP_Z)
            self._grip(FINGER_CLOSED)
        elif name == "LIFT":
            self._go(z=TRANSIT_Z)
            z = float(self.data.body(target).xpos[2])
            if z < 0.08:          # 記号の状態は変えない（把持したまま下ろしている扱い）。実行はここで止まる
                return {"status": FAILED, "action": act, "cost": cost,
                        "message": f"物理的に持ち上がっていません（ブロックの高さ {z:.3f} m）"}
        elif name == "PLACE":
            loc = self.world.locations[target]
            self._go(x=loc["x"], y=loc["y"])
            self._go(z=PLACE_Z)
        elif name == "RELEASE":
            self._grip(0.0)
            self._go(z=TRANSIT_Z)
        self.state = nxt
        self.trace.append({"action": act, "object_xyz": self.observe().get("object_xyz")})
        return {"status": SUCCESS, "action": act, "cost": cost, "message": ""}

    def physical_success(self, task):
        """物理的な判定：pick_and_place なら、物体が配置先の範囲の中で、テーブルの近くにあるか"""
        if not self.available or task["intent"] != "pick_and_place":
            return None
        loc = self.world.locations[task["destination"]]
        x, y, z = (float(v) for v in self.data.body(task["object"]).xpos)
        half = BIN_HALF if loc["kind"] == "bin" else SLOT_HALF
        return abs(x - loc["x"]) < half and abs(y - loc["y"]) < half and z < 0.05

    # ---- 物理シミュレーションの補助 ----------------------------------------
    def _settle(self, steps):
        for _ in range(steps):
            self.mj.mj_step(self.model, self.data)

    def _go(self, x=None, y=None, z=None):
        """台車の目標を直線補間で動かす（関節の位置制御。速さ SPEED）"""
        start = list(self.target[:3])
        goal = [start[0] if x is None else x, start[1] if y is None else y, start[2] if z is None else z - 0.4]
        dist = max(abs(g - s) for g, s in zip(goal, start))
        n = max(1, int(dist / SPEED / self.model.opt.timestep))
        for i in range(1, n + 1):
            for k in range(3):
                self.target[k] = start[k] + (goal[k] - start[k]) * i / n
            self.data.ctrl[:3] = self.target[:3]
            self.mj.mj_step(self.model, self.data)
        self._settle(250)

    def _grip(self, width):
        self.target[3] = self.target[4] = width
        self.data.ctrl[3:5] = [width, width]
        self._settle(400)


# ----------------------------------------------------------------------
# 制御の Stage 2 の入口：1 自由度の関節を MuJoCo で（数理モデル robotcontrol と同じパラメータ）
# ----------------------------------------------------------------------
def build_joint_mjcf(params, l=0.1, r=0.01):
    """1 自由度の回転関節（重力の向きに垂れた振り子）。J = armature + 質点の慣性、b = 関節の減衰、g_l = m·g·l"""
    g_l, J, b = params["g_l"], params["J"], params["b"]
    m = g_l / (9.81 * l) if g_l > 0 else 0.01
    pos = -l if g_l > 0 else 0.0
    inertia_point = m * pos * pos + 0.4 * m * r * r
    armature = J - inertia_point
    if armature <= 0:
        raise ValueError("J が小さすぎます（質点の慣性より小さい）")
    return f"""
<mujoco model="f5_joint">
  <option timestep="{params['dt_phys']}" gravity="0 0 -9.81" integrator="Euler"/>
  <worldbody>
    <body name="link" pos="0 0 0.5">
      <joint name="q" type="hinge" axis="0 1 0" damping="{b}" armature="{armature}"/>
      <geom type="sphere" size="{r}" pos="0 0 {pos}" mass="{m}"/>
    </body>
  </worldbody>
  <actuator><motor joint="q" gear="1" ctrllimited="true" ctrlrange="{-params['u_max']} {params['u_max']}"/></actuator>
</mujoco>"""


def simulate_joint(controller, scenario="step", period=0.01):
    """robotcontrol.simulate と同じ形の記録を、MuJoCo の物理で作る（plant_step は使わない）。MuJoCo がなければ None"""
    if not mujoco_available():
        return None
    import math
    import mujoco
    import robotcontrol as rc
    sc = rc.SCENARIOS[scenario] if isinstance(scenario, str) else scenario
    params = rc.plant_params(**sc.get("plant", {}))
    model = mujoco.MjModel.from_xml_string(build_joint_mjcf(params))
    data = mujoco.MjData(model)
    controller.period, controller.u_max = period, params["u_max"]
    controller.reset()
    sub = max(1, round(period / params["dt_phys"]))
    ref = rc.make_reference(sc["reference"])
    dist = rc.disturbance_pulse(**sc["disturbance"]) if sc.get("disturbance") else (lambda t: 0.0)
    tr = {k: [] for k in ("t", "theta", "omega", "ref", "u", "saturated", "disturbance", "step_times")}
    tr.update(diverged=False, period=period, scenario=sc, plant=params, physics="mujoco")
    for k in range(int(round(sc["duration"] / period))):
        t = k * period
        r = ref(t)
        x = (float(data.qpos[0]), float(data.qvel[0]))
        u = controller.step(x, r)
        data.ctrl[0] = u
        for s in range(sub):
            data.qfrc_applied[0] = dist(t + s * period / sub)
            mujoco.mj_step(model, data)
        th = float(data.qpos[0])
        for key, val in (("t", t), ("theta", th), ("omega", float(data.qvel[0])), ("ref", r[0]), ("u", u),
                         ("saturated", controller.saturated), ("disturbance", dist(t))):
            tr[key].append(val)
        if not math.isfinite(th) or abs(th) > 100:
            tr["diverged"] = True
            break
    return tr
