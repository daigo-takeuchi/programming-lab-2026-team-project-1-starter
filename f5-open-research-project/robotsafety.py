"""F5：Backend 側の強制的な安全チェック（【教員提供コード】このファイルは編集しなくてよい）

安全性の検証は 2 層です。
  第 1 層（学生実装）：validate_action_sequence … 動作系列全体を実行前に模擬し、最初の誤りの位置と理由を返す（アルゴリズムの学習の対象）
  第 2 層（このモジュール）：Backend が**学生の検証の結果に関係なく**、必ず行う最低限のチェック
      - 生成 AI の出力：JSON として厳密に読めるか・スキーマ（キー・型・値）に合うか（parse_llm_json・check_interpretation）
      - 動作：許可された動作名・登録済みの対象・作業範囲・動作系列の長さ（enforce_plan）
      - 前提条件（把持の状態など）は、各 Backend が実行の直前に、その時点の状態で確かめて拒否する
  学生の validate_action_sequence に誤りがあっても、第 2 層を通らない命令は Backend に送られません。
  このモジュールのコード（SAFETY_* の大文字のコード）は、学生の課題の理由コード（小文字）とは別の体系です。
  学生の validate_action_sequence の中で、このモジュールを使わないでください（課題の意味がなくなります）。

■ 重要：ソフトウェアの検証だけでは、実機の安全は保証できません。
  実機では、機種の仕様に合わせた関節・速度・力の制限、ハードウェアの非常停止、作業領域への立ち入り防止、教員の監督が必要です
  （REAL_ROBOT_CHECKLIST）。非常停止は、生成 AI・Notebook・このモジュールに依存しない仕組みで行います。
"""

import json

import robotenv

INTERPRETATION_KEYS = {"status", "tasks", "reason"}
TASK_KEYS = {"intent", "object", "destination", "constraints"}
REQUIRED_BY_INTENT = {"home": set(), "pick": {"object"}, "pick_and_place": {"object", "destination"}}
STATUSES = ("accept", "reject", "clarify")
MAX_TASKS = 4

SAFETY_SCHEMA = "SAFETY_SCHEMA"
SAFETY_NOT_ALLOWED = "SAFETY_NOT_ALLOWED"
SAFETY_TARGET = "SAFETY_TARGET"
SAFETY_WORKSPACE = "SAFETY_WORKSPACE"
SAFETY_LENGTH = "SAFETY_LENGTH"

REAL_ROBOT_CHECKLIST = [
    "機種固有の関節の可動範囲・作業範囲の制限（仕様書と実験環境から教員が数値を決める）",
    "速度・加速度・把持力などの制限（同上）",
    "ハードウェアの非常停止の手段（押しボタンなど）が手の届く場所にあり、動作を確かめた",
    "作業領域に人が入らない（柵・表示・立ち位置の指定）",
    "物体・治具が固定され、落下・飛散しない",
    "衝突の危険（周囲の機器・ケーブル・人）を確かめた",
    "通信が途切れたとき・異常のときに止まる（ウォッチドッグなど）",
    "動作を始める前の状態（姿勢・把持の状態・周囲）を目で確かめた",
    "同じ動作系列を Mock（dry-run）で実行し、成功した",
    "同じ動作系列をシミュレーション（MuJoCo など）で確かめた",
    "教員が実行を許可し、監督している",
]


class SafetyViolation(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message


# ----------------------------------------------------------------------
# 生成 AI の出力（文字列）の検証
# ----------------------------------------------------------------------
def parse_llm_json(raw):
    """LLM の応答の文字列を厳密に JSON として読む。(値, None) または (None, 誤りの説明)

    許すのは「JSON だけ」か「```json … ``` で囲んだ JSON だけ」。前後に説明文がある応答は受け付けない
    （説明文と実行命令を混同しないため）。
    """
    if not isinstance(raw, str):
        return None, "文字列ではない"
    text = raw.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if len(lines) < 3 or lines[-1].strip() != "```" or lines[0].strip() not in ("```", "```json"):
            return None, "コードブロックの形が不正"
        text = "\n".join(lines[1:-1]).strip()
    if not text.startswith("{"):
        return None, "JSON のオブジェクトだけを返していない（説明文などがある）"
    try:
        value = json.loads(text)
    except json.JSONDecodeError as e:
        return None, f"JSON として読めない（{e.msg}）"
    return value, None


def check_interpretation(obj, world):
    """解釈の結果（{"status", "tasks", "reason"}）のスキーマの誤りのリスト（空なら合格）"""
    errors = []
    if not isinstance(obj, dict):
        return ["解釈の結果が dict ではない"]
    extra = set(obj) - INTERPRETATION_KEYS
    missing = INTERPRETATION_KEYS - set(obj)
    if extra:
        errors.append(f"想定外のキー {sorted(extra)}")
    if missing:
        errors.append(f"キーがない {sorted(missing)}")
    status = obj.get("status")
    if status not in STATUSES:
        errors.append(f"status が不正（{status!r}）")
    tasks = obj.get("tasks")
    if not isinstance(tasks, list):
        errors.append("tasks がリストではない")
        tasks = []
    if status == "accept" and not tasks:
        errors.append("accept なのにタスクがない")
    if status in ("reject", "clarify") and tasks:
        errors.append(f"{status} なのにタスクがある")
    if len(tasks) > MAX_TASKS:
        errors.append(f"タスクが多すぎる（{len(tasks)} > {MAX_TASKS}）")
    reason = obj.get("reason")
    if reason is not None and not isinstance(reason, str):
        errors.append("reason が文字列でも None でもない")
    for i, t in enumerate(tasks):
        errors += [f"tasks[{i}]: {e}" for e in check_task(t, world)]
    return errors


def check_task(task, world):
    """タスク 1 つのスキーマの誤りのリスト"""
    if not isinstance(task, dict):
        return ["タスクが dict ではない"]
    errors = []
    extra = set(task) - TASK_KEYS
    if extra:
        errors.append(f"想定外のキー {sorted(extra)}")
    intent = task.get("intent")
    if intent not in REQUIRED_BY_INTENT:
        return errors + [f"許可されていない intent（{intent!r}）"]
    allowed = REQUIRED_BY_INTENT[intent] | {"intent", "constraints"}
    for key in REQUIRED_BY_INTENT[intent]:
        if key not in task:
            errors.append(f"{key} がない")
    for key in set(task) & TASK_KEYS - allowed:
        errors.append(f"intent={intent} に {key} は使わない")
    if "object" in task and task["object"] not in world.objects:
        errors.append(f"登録されていない物体（{task['object']!r}）")
    if "destination" in task and task["destination"] not in world.destinations():
        errors.append(f"配置先として許可されていない場所（{task['destination']!r}）")
    if "constraints" in task:
        c = task["constraints"]
        if not isinstance(c, dict) or set(c) - {"avoid"}:
            errors.append("constraints は {\"avoid\": [物体名, ...]} だけ")
        elif not isinstance(c.get("avoid", []), list) or any(o not in world.objects for o in c.get("avoid", [])):
            errors.append("avoid の物体が不正")
        elif task.get("object") in c.get("avoid", []):
            errors.append("運ぶ物体を avoid に含めている（矛盾）")
    return errors


def check_action_output(obj):
    """方式 2（LLM が動作系列を直接返す）の出力：{"actions": [動作, ...]} の形の誤りのリスト"""
    if not isinstance(obj, dict) or set(obj) != {"actions"} or not isinstance(obj["actions"], list):
        return ['{"actions": [...]} の形ではない']
    return [f"actions[{i}] の形が不正" for i, a in enumerate(obj["actions"])
            if not isinstance(a, dict) or set(a) - {"action", "target"} or "action" not in a]


# ----------------------------------------------------------------------
# 動作の強制チェック（Backend が実行の前に必ず通す）
# ----------------------------------------------------------------------
def enforce_action(act, world):
    """動作 1 つ：形・許可された動作名・登録済みの対象・作業範囲。違反なら SafetyViolation"""
    if not isinstance(act, dict) or "action" not in act or set(act) - {"action", "target"}:
        raise SafetyViolation(SAFETY_SCHEMA, f"動作の形が不正: {act!r}")
    name = act["action"]
    if name not in robotenv.ACTIONS:
        raise SafetyViolation(SAFETY_NOT_ALLOWED, f"許可されていない動作: {name!r}")
    kind = robotenv.TARGET_KIND[name]
    target = act.get("target")
    registry = {"waypoint": world.waypoints, "object": world.object_info, "location": world.locations}.get(kind)
    if (kind is None and target is not None) or (kind is not None and target not in registry):
        raise SafetyViolation(SAFETY_TARGET, f"{name} の対象が不正: {target!r}")
    if name == "MOVE" and not world.in_workspace(target):
        raise SafetyViolation(SAFETY_WORKSPACE, f"作業範囲の外: {target}")
    if name == "PLACE" and not world.in_workspace(world.approach(target)):
        raise SafetyViolation(SAFETY_WORKSPACE, f"作業範囲の外の場所: {target}")


def enforce_plan(plan, world, max_length=None):
    """動作系列全体：長さの上限と、全動作の enforce_action。実行する前に全体を確かめる"""
    limit = world.max_plan_length if max_length is None else max_length
    if not isinstance(plan, list):
        raise SafetyViolation(SAFETY_SCHEMA, "動作系列がリストではない")
    if len(plan) > limit:
        raise SafetyViolation(SAFETY_LENGTH, f"動作系列が長すぎる（{len(plan)} > {limit}）")
    for act in plan:
        enforce_action(act, world)
