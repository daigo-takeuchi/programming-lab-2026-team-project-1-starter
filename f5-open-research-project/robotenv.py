"""F5：卓上 Pick-and-Place の離散的なロボット環境（【教員提供コード】このファイルは編集しなくてよい）

これは **物理シミュレーションではありません**。ロボットの位置・把持の状態・物体の場所を、記号（文字列）で表した
**離散的な状態空間** です（Level 0：Mock Robot Environment）。物理的な動作は robotmujoco（選択）で確かめます。

■ 状態（RobotState、変更できない namedtuple。dict のキー・set の要素にできる）
    robot       : ロボットがいる登録済みの位置（waypoint の名前。例 "home"・"via_high"・"wp_slot1"）
    holding     : 把持している物体の名前。持っていなければ None
    lowered_at  : 把持している物体を「下ろしている」場所（location の名前）。持ち上げているとき・持っていないときは None
    objects     : ((物体名, 場所), ...) を物体名の順に並べたタプル。把持中の物体の場所は "gripper"

■ 動作（dict）  {"action": 動作名, "target": 対象}   ※ HOME・RELEASE は target なし
    HOME            どこからでも基準姿勢 "home" へ戻る（安全な高さを通る固定の動作。コスト 5）。
                    前提：物体を下ろしたまま動かない（把持中なら持ち上げていること）
    MOVE  waypoint  隣の登録済み位置へ 1 区間だけ移動（コスト＝区間のコスト）。
                    前提：区間がある・通れる（障害物がない）・行き先が作業範囲の中・把持中なら持ち上げていて、低い区間（low）は使わない
    GRASP 物体      物体を把持する（コスト 1）。前提：何も持っていない・物体の場所の接近位置（approach）にいる
    LIFT  物体      把持している物体を持ち上げる（コスト 1）。前提：その物体を把持して、下ろしている
    PLACE 場所      持ち上げている物体を、場所に下ろす（コスト 1）。**把持は解除しない**。
                    前提：持ち上げている・その場所の接近位置にいる・場所に空きがある（capacity）
    RELEASE         下ろしている物体を離す（コスト 1）。物体はその場所に置かれる。前提：把持して、下ろしている

    PLACE と RELEASE は別の動作です（PLACE が自動的に把持を解除する仕様にはしない）。
    非常停止はこの動作の一覧に**含めません**。実機の停止は、生成 AI・Notebook に依存しないハードウェアの仕組みで行います。

■ 主なもの
    load_world(name)                  : data/scenes/scenes.json のシーンから World を作る
    World.initial_state()             : 開始状態
    World.successors(state, constraints=None) : [(動作, 次の状態, コスト), ...]（決まった順。探索アルゴリズムが使う）
    World.goal_test(task)             : タスク表現 → 目標の判定関数 is_goal(state)
    World.heuristic(task)             : A*（選択）用の許容的な推定値の関数
    make_scaled_world(...)            : 規模を変えた人工のシーン（実験 5）
    MockRobotEnv                      : 動作を 1 つずつ実行して、ログを取る Mock 環境（失敗の模擬つき）
"""

import json
import random
from collections import namedtuple
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
ACTIONS = ("HOME", "MOVE", "GRASP", "LIFT", "PLACE", "RELEASE")
FIXED_COST = {"HOME": 5.0, "GRASP": 1.0, "LIFT": 1.0, "PLACE": 1.0, "RELEASE": 1.0}
TARGET_KIND = {"HOME": None, "MOVE": "waypoint", "GRASP": "object", "LIFT": "object", "PLACE": "location", "RELEASE": None}
GRIPPER = "gripper"
INTENTS = ("home", "pick", "pick_and_place")

RobotState = namedtuple("RobotState", "robot holding lowered_at objects")


class ActionRefused(Exception):
    """Mock 環境が動作を実行できない（前提条件を満たさない）"""


def action(name, target=None):
    """動作の dict を作る。action("MOVE", "via_high") → {"action": "MOVE", "target": "via_high"}"""
    return {"action": name} if target is None else {"action": name, "target": target}


def make_state(robot, objects, holding=None, lowered_at=None):
    """objects は {物体名: 場所} の dict"""
    return RobotState(robot, holding, lowered_at, tuple(sorted(objects.items())))


def move_object(state, obj, location):
    """物体 obj の場所を location に変えた新しい状態（元の状態は変えない）"""
    return state._replace(objects=tuple(sorted({**dict(state.objects), obj: location}.items())))


def format_action(a):
    if not isinstance(a, dict):
        return repr(a)
    return a.get("action", "?") + (f"({a['target']})" if a.get("target") is not None else "")


def format_plan(plan):
    if plan is None:
        return "（計画なし）"
    return " → ".join(format_action(a) for a in plan) if plan else "（動作なし：すでに目標を満たす）"


class World:
    """シーン（登録済みの位置・区間・場所・物体・障害物）"""

    def __init__(self, scene):
        self.scene = scene
        self.name = scene["name"]
        self.description = scene.get("description", "")
        self.home = scene["home"]
        self.hub = scene["hub"]
        self.waypoints = dict(scene["waypoints"])
        self.locations = dict(scene["locations"])
        self.object_info = dict(scene["objects"])
        self.objects = sorted(self.object_info)
        self.blocked_waypoints = frozenset(scene.get("blocked_waypoints", []))
        self.blocked_edges = frozenset(frozenset(e) for e in scene.get("blocked_edges", []))
        self.max_plan_length = int(scene.get("max_plan_length", 20))
        self.adjacency = {w: {} for w in self.waypoints}
        for a, b, cost, low in scene["edges"]:
            if a not in self.waypoints or b not in self.waypoints or a == b:
                raise ValueError(f"区間の端が不正です: {a}-{b}")
            if cost <= 0:
                raise ValueError(f"区間のコストは正の数です: {a}-{b}")
            info = {"cost": float(cost), "low": bool(low)}
            self.adjacency[a][b] = info
            self.adjacency[b][a] = info
        for loc, info in self.locations.items():
            if info["approach"] not in self.waypoints:
                raise ValueError(f"場所 {loc} の接近位置がありません")
        for obj, info in self.object_info.items():
            if info["start"] not in self.locations:
                raise ValueError(f"物体 {obj} の初期位置が不正です")
        for name in (self.home, self.hub, scene["robot_start"]):
            if name not in self.waypoints:
                raise ValueError(f"登録されていない位置: {name}")

    def _fingerprint(self):
        return (self.scene, self.home, self.hub, self.waypoints, self.locations, self.object_info, self.objects,
                self.blocked_waypoints, self.blocked_edges, self.max_plan_length, self.adjacency)

    def __eq__(self, other):
        """内容で比べる（動作確認で「関数がシーンを書き換えていないか」を確かめるため）"""
        return isinstance(other, World) and self._fingerprint() == other._fingerprint()

    __hash__ = None

    # ---- 参照用 --------------------------------------------------------
    def initial_state(self):
        objects = {o: info["start"] for o, info in self.object_info.items()}
        holding = self.scene.get("start_holding")
        if holding:
            objects[holding] = GRIPPER
        return make_state(self.scene["robot_start"], objects, holding, None)

    def approach(self, location):
        return self.locations[location]["approach"]

    def capacity(self, location):
        return int(self.locations[location]["capacity"])

    def in_workspace(self, waypoint):
        return bool(self.waypoints.get(waypoint, {}).get("workspace", False))

    def edge(self, a, b):
        """区間の情報 {"cost", "low", "blocked"}。区間がなければ None"""
        info = self.adjacency.get(a, {}).get(b)
        if info is None:
            return None
        blocked = frozenset((a, b)) in self.blocked_edges or a in self.blocked_waypoints or b in self.blocked_waypoints
        return {**info, "blocked": blocked}

    def neighbors(self, waypoint):
        return sorted(self.adjacency.get(waypoint, {}))

    @staticmethod
    def location_of(state, obj):
        return dict(state.objects).get(obj)

    @staticmethod
    def occupancy(state, location):
        return sum(1 for _, loc in state.objects if loc == location)

    def destinations(self):
        """配置先として指定できる場所（作業範囲の中の場所）"""
        return sorted(l for l in self.locations if self.in_workspace(self.approach(l)))

    # ---- 状態遷移（Mock 環境・探索の後者関数が使う）---------------------
    def _apply(self, state, act):
        """動作を 1 つ適用して (次の状態, コスト)。できなければ ActionRefused（理由は日本語の説明だけ）"""
        if not isinstance(act, dict) or act.get("action") not in ACTIONS:
            raise ActionRefused("許可されていない動作です")
        name, target = act["action"], act.get("target")
        if name == "HOME":
            if state.holding is not None and state.lowered_at is not None:
                raise ActionRefused("物体を下ろしたまま移動できません")
            return state._replace(robot=self.home), FIXED_COST["HOME"]
        if name == "MOVE":
            if target not in self.waypoints:
                raise ActionRefused("登録されていない位置です")
            if not self.in_workspace(target):
                raise ActionRefused("作業範囲の外です")
            e = self.edge(state.robot, target)
            if e is None or e["blocked"]:
                raise ActionRefused("その位置へ直接は移動できません")
            if state.holding is not None and (state.lowered_at is not None or e["low"]):
                raise ActionRefused("把持中は、持ち上げてから・低い区間を使わずに移動します")
            return state._replace(robot=target), e["cost"]
        if name == "GRASP":
            if target not in self.object_info:
                raise ActionRefused("登録されていない物体です")
            if state.holding is not None:
                raise ActionRefused("すでに物体を把持しています")
            loc = self.location_of(state, target)
            if state.robot != self.approach(loc):
                raise ActionRefused("物体の上にいません")
            nxt = move_object(state, target, GRIPPER)._replace(holding=target, lowered_at=loc)
            return nxt, FIXED_COST["GRASP"]
        if name == "LIFT":
            if target not in self.object_info:
                raise ActionRefused("登録されていない物体です")
            if state.holding != target or state.lowered_at is None:
                raise ActionRefused("その物体を把持して下ろしている状態ではありません")
            return state._replace(lowered_at=None), FIXED_COST["LIFT"]
        if name == "PLACE":
            if target not in self.locations:
                raise ActionRefused("登録されていない場所です")
            if state.holding is None or state.lowered_at is not None:
                raise ActionRefused("物体を持ち上げていません")
            if state.robot != self.approach(target):
                raise ActionRefused("配置先の上にいません")
            if self.occupancy(state, target) >= self.capacity(target):
                raise ActionRefused("配置先に空きがありません")
            return state._replace(lowered_at=target), FIXED_COST["PLACE"]
        # RELEASE
        if target is not None:
            raise ActionRefused("RELEASE は対象を取りません")
        if state.holding is None or state.lowered_at is None:
            raise ActionRefused("下ろしている物体がありません")
        nxt = move_object(state, state.holding, state.lowered_at)._replace(holding=None, lowered_at=None)
        return nxt, FIXED_COST["RELEASE"]

    def _candidate_actions(self, state):
        yield action("HOME")
        for w in self.neighbors(state.robot):
            yield action("MOVE", w)
        for o in self.objects:
            yield action("GRASP", o)
        if state.holding is not None:
            yield action("LIFT", state.holding)
        for loc in sorted(self.locations):
            yield action("PLACE", loc)
        yield action("RELEASE")

    def successors(self, state, constraints=None):
        """実行できる動作と次の状態のリスト [(動作, 次の状態, コスト), ...]（順序は毎回同じ）

        constraints={"avoid": [物体名, ...]} なら、避ける物体がある場所の接近位置へ移動しない・その物体を把持しない。
        自分自身へ戻るだけの動作（home にいるときの HOME）は含めない。
        """
        avoid = set((constraints or {}).get("avoid", []))
        banned = {self.approach(self.location_of(state, o)) for o in avoid
                  if self.location_of(state, o) not in (None, GRIPPER)}
        result = []
        for act in self._candidate_actions(state):
            if act["action"] == "HOME" and state.robot == self.home:
                continue
            if act["action"] == "MOVE" and act["target"] in banned:
                continue
            if act["action"] == "GRASP" and act["target"] in avoid:
                continue
            try:
                nxt, cost = self._apply(state, act)
            except ActionRefused:
                continue
            result.append((act, nxt, cost))
        return result

    # ---- タスクと目標 ----------------------------------------------------
    def goal_test(self, task):
        """構造化タスク → 目標の判定関数。
        home：home にいる / pick：その物体を把持している / pick_and_place：物体が配置先にあり、何も把持していない
        """
        intent = task["intent"]
        if intent == "home":
            return lambda s: s.robot == self.home
        obj = task["object"]
        if intent == "pick":
            return lambda s: s.holding == obj
        if intent == "pick_and_place":
            dest = task["destination"]
            return lambda s: s.holding is None and self.location_of(s, obj) == dest
        raise ValueError(f"未対応の intent: {intent}")

    def heuristic(self, task):
        """A*（選択）用：目標までに少なくとも必要な、移動以外の動作の数（各コスト 1 なので許容的・整合的）"""
        intent = task["intent"]
        if intent == "home":
            return lambda s: 0.0
        obj = task["object"]
        if intent == "pick":
            def h_pick(s):
                if s.holding == obj:
                    return 0.0
                if s.holding is None:
                    return 1.0                                  # GRASP
                return 2.0 if s.lowered_at is not None else 3.0    # (PLACE) RELEASE GRASP
            return h_pick

        dest = task["destination"]

        def h(s):
            loc = self.location_of(s, obj)
            if s.holding == obj:
                if s.lowered_at == dest:
                    return 1.0                      # RELEASE
                return 2.0 if s.lowered_at is None else 3.0     # (LIFT) PLACE RELEASE
            if loc == dest:
                if s.holding is None:
                    return 0.0
                return 1.0 if s.lowered_at is not None else 2.0    # 持っている物を離す（(PLACE) RELEASE）
            base = 4.0                              # GRASP LIFT PLACE RELEASE
            if s.holding is not None:
                base += 1.0 if s.lowered_at is not None else 2.0   # 持っている物を離す（(PLACE) RELEASE）
            return base
        return h

    def describe(self):
        lines = [f"シーン {self.name}：{self.description}",
                 f"  登録済みの位置 {len(self.waypoints)}（作業範囲の外：{sorted(w for w in self.waypoints if not self.in_workspace(w)) or 'なし'}）、"
                 f"区間 {sum(len(v) for v in self.adjacency.values()) // 2}、場所 {len(self.locations)}、物体 {len(self.objects)}",
                 f"  基準姿勢 {self.home}、中継の位置（テンプレートが使う）{self.hub}、動作系列の上限 {self.max_plan_length}"]
        if self.blocked_waypoints or self.blocked_edges:
            lines.append(f"  障害物：通れない位置 {sorted(self.blocked_waypoints)}、通れない区間 {sorted(sorted(e) for e in self.blocked_edges)}")
        return "\n".join(lines)


def render_state(world, state):
    """状態を文字で表示する（matplotlib がなくても確認できる）"""
    lines = [f"ロボット：{state.robot}　把持：{state.holding or 'なし'}"
             + (f"（{state.lowered_at} に下ろしている）" if state.lowered_at else ("（持ち上げている）" if state.holding else ""))]
    for loc in sorted(world.locations):
        items = [o for o, l in state.objects if l == loc]
        lines.append(f"  {loc:<11}（接近位置 {world.approach(loc):<12} 容量 {world.capacity(loc)}）: {', '.join(items) or '-'}")
    return "\n".join(lines)


# ----------------------------------------------------------------------
# シーンの読み込み
# ----------------------------------------------------------------------
def scene_names():
    return sorted(json.loads((DATA_DIR / "scenes" / "scenes.json").read_text(encoding="utf-8"))["scenes"])


def load_scene(name):
    scenes = json.loads((DATA_DIR / "scenes" / "scenes.json").read_text(encoding="utf-8"))["scenes"]
    if name not in scenes:
        raise KeyError(f"シーン {name} はありません（{sorted(scenes)}）")
    return json.loads(json.dumps(scenes[name]))


def load_world(name):
    return World(load_scene(name))


def make_scaled_world(n_side, n_objects=1, n_obstacles=0, seed=0):
    """規模を変えた人工のシーン（実験 5）。n_side × n_side の格子状の中継位置、物体 n_objects 個、障害物 n_obstacles 個。

    中継位置どうしの区間のコストは 1〜3（乱数、seed で固定）。物体の場所（slot）と配置先（3 つの bin）は格子の位置に接続する。
    障害物は、slot・bin・home・hub につながらない中継位置を通れなくする。
    """
    if not (2 <= n_side <= 30) or not (1 <= n_objects <= 6) or n_obstacles < 0:
        raise ValueError("n_side は 2〜30、n_objects は 1〜6")
    rng = random.Random(seed)
    grid = [f"g{r}_{c}" for r in range(n_side) for c in range(n_side)]
    waypoints = {g: {"x": 0.0, "y": 0.0, "workspace": True} for g in grid}
    edges = []
    for r in range(n_side):
        for c in range(n_side):
            if c + 1 < n_side:
                edges.append([f"g{r}_{c}", f"g{r}_{c + 1}", float(rng.randint(1, 3)), False])
            if r + 1 < n_side:
                edges.append([f"g{r}_{c}", f"g{r + 1}_{c}", float(rng.randint(1, 3)), False])
    hub = f"g{n_side // 2}_{n_side // 2}"
    waypoints["home"] = {"x": 0.0, "y": 0.0, "workspace": True}
    edges.append(["home", "g0_0", 1.0, False])
    edges.append(["home", hub, 2.0, False])
    locations, objects, used = {}, {}, {"g0_0", hub}
    free = [g for g in grid if g not in used]
    rng.shuffle(free)
    attach = {}
    colors = ["red", "blue", "green", "yellow", "white", "black"]
    for i in range(n_objects):
        attach[f"slot_{i + 1}"] = free.pop()
    for b in ("left_bin", "center_bin", "right_bin"):
        attach[b] = free.pop()
    for loc, g in attach.items():
        wp = f"wp_{loc}"
        waypoints[wp] = {"x": 0.0, "y": 0.0, "workspace": True}
        edges.append([wp, g, 1.0, False])
        edges.append([wp, hub, float(2 * n_side), False])     # テンプレート用の遠回りの区間（コストが大きい）
        locations[loc] = {"kind": "bin" if loc.endswith("bin") else "slot", "approach": wp,
                          "capacity": 3 if loc.endswith("bin") else 1, "x": 0.0, "y": 0.0}
        used.add(g)
    for i in range(n_objects):
        objects[f"{colors[i]}_block"] = {"color": colors[i], "start": f"slot_{i + 1}"}
    blocked = [g for g in free if g not in used][:n_obstacles]
    return World({"name": f"scaled_{n_side}x{n_side}_o{n_objects}_b{n_obstacles}_s{seed}",
                  "description": "規模を変えた人工のシーン（実験 5）", "home": "home", "hub": hub,
                  "waypoints": waypoints, "edges": edges, "locations": locations, "objects": objects,
                  "robot_start": "home", "blocked_waypoints": blocked, "blocked_edges": [], "max_plan_length": 200})


def estimate_state_count(world):
    """状態の数の上限の見積もり（位置の数 ×（物体の置き方 × 把持の状態））。メモリを使い切らないための目安"""
    n_pos = len(world.waypoints)
    n_loc = len(world.locations)
    m = len(world.objects)
    return n_pos * (n_loc + 2) ** m * (m + 1)


# ----------------------------------------------------------------------
# Mock Robot Environment（Level 0）
# ----------------------------------------------------------------------
class MockRobotEnv:
    """離散的な Mock 環境。step(動作) を 1 つずつ実行して、結果とログを返す（物理シミュレーションではない）

    failure_rate > 0 のとき、GRASP が確率的に失敗する（物体がすべる模擬。状態は変わらず、status は "failed"）。
    乱数は seed で固定する（同じ seed なら同じ結果）。
    """

    def __init__(self, world, failure_rate=0.0, seed=0):
        self.world = world
        self.failure_rate = float(failure_rate)
        self.seed = seed
        self.reset()

    def reset(self, state=None):
        self.state = self.world.initial_state() if state is None else state
        self.rng = random.Random(self.seed)
        self.log = []
        self.total_cost = 0.0
        return self.state

    def observe(self):
        return {"robot": self.state.robot, "holding": self.state.holding, "lowered_at": self.state.lowered_at,
                "objects": dict(self.state.objects), "total_cost": self.total_cost, "steps": len(self.log)}

    def step(self, act):
        before = self.state
        try:
            nxt, cost = self.world._apply(before, act)
        except ActionRefused as e:
            result = {"status": "refused", "action": act, "cost": 0.0, "message": str(e)}
        else:
            if act.get("action") == "GRASP" and self.failure_rate > 0 and self.rng.random() < self.failure_rate:
                result = {"status": "failed", "action": act, "cost": cost, "message": "把持に失敗しました（模擬）"}
                self.total_cost += cost
            else:
                self.state = nxt
                self.total_cost += cost
                result = {"status": "success", "action": act, "cost": cost, "message": ""}
        self.log.append({**result, "before": before, "after": self.state})
        return result

    def render_text(self):
        return render_state(self.world, self.state)
