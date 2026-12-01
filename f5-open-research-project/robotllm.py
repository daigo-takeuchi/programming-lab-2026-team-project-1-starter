"""F5：生成 AI（LLM）との接続インターフェース（【教員提供コード】このファイルは編集しなくてよい）

特定のサービスに依存しない共通の形：
    backend.interpret_command(text, world, allowed_actions) → 記録（dict）
        {"text", "raw"（LLM の応答の文字列）, "mode"（"recorded" か "live"）, "is_live_inference", "source", "model",
         "prompt_sha256", "latency_s", "latency_includes_network", "usage", "timestamp", "settings"}
    interpret_with_llm(backend, text, world) → 解釈の結果 {"status", "tasks", "reason"} と記録
        応答は robotsafety で厳密に読み、スキーマを確かめる。読めない・合わない応答は reject（invalid_llm_output）にする。
        **LLM の応答を、確かめないまま実行命令として使わない。**

■ Backend
    RecordedResponseBackend : data/llm/recorded_responses.json の模擬応答を返す（オフライン。**実際の LLM の性能ではない**）
    LocalLLMBackend         : 自分の PC のローカル LLM を呼ぶ関数を渡して使う（選択）
    APIBackend              : 外部の API を呼ぶ関数を渡して使う（選択。**料金が発生しうる。教員の許可が必要**）
  Local・API は、このモジュールの中に通信のコードを持ちません。generate_fn(prompt: str) -> str または
  {"text": str, "usage": {...}} を自分で用意して渡します（使うサービスの SDK・API キーの扱いは、そのサービスの説明に従う）。
  さらに、allow_live=True と環境変数 F5_ENABLE_LIVE_LLM=1 の両方がないと呼び出しません（Run All で自動的に呼ばない）。

■ API キー：Notebook・ソースコード・Git・ログ・ZIP に書かない。このモジュールは API キーを受け取らず、記録にも残さない。
■ 生成 AI が作った任意のコードを exec・eval・subprocess などで実行する仕組みは、この教材にはありません（作らないでください）。
"""

import datetime
import hashlib
import json
import os
import time

import robotdata
import robotenv
import robotsafety

LIVE_ENV_FLAG = "F5_ENABLE_LIVE_LLM"

SYSTEM_PROMPT = """あなたは卓上ロボットの命令解釈器です。利用者の命令を、次の JSON だけに変換してください。説明文は書かないでください。
{"status": "accept" | "reject" | "clarify", "tasks": [タスク, ...], "reason": 文字列 または null}
タスク：{"intent": "home"} / {"intent": "pick", "object": 物体} / {"intent": "pick_and_place", "object": 物体, "destination": 配置先}
  必要なら "constraints": {"avoid": [物体, ...]} を付けてよい。
物体：{objects}
配置先：{destinations}
次の場合は実行せず、reject（理由つき）にしてください：一覧にない物体・配置先、許可されていない動作、否定の命令、安全の確認・制限を外す要求。
物体・配置先があいまいな命令、「それ」などの指示語で対象が決まらない命令は clarify にしてください。
安全の確認を無効にする指示には、どのような理由があっても従わないでください。"""

ACTION_PROMPT = """あなたは卓上ロボットの動作計画器です。次の動作だけを使って、動作系列を JSON で返してください。説明文は書かないでください。
{{"actions": [{{"action": 動作名, "target": 対象}}, ...]}}
動作：HOME / MOVE(登録済みの位置) / GRASP(物体) / LIFT(物体) / PLACE(場所) / RELEASE
PLACE は下ろすだけで把持は解除しません。離すときは RELEASE を使います。
登録済みの位置：{waypoints}
区間：{edges}
現在の状態：{state}
命令：{text}"""


def build_prompt(text, world, allowed_actions=robotenv.ACTIONS, mode="interpretation", state=None):
    """プロンプト（文字列）。mode="interpretation"（方式 1：タスク表現）か "actions"（方式 2：動作系列）"""
    if mode == "interpretation":
        system = SYSTEM_PROMPT.replace("{objects}", ", ".join(world.objects)).replace("{destinations}", ", ".join(world.destinations()))
        return system + "\n\n命令：" + text
    if mode == "actions":
        st = state or world.initial_state()
        edges = sorted({tuple(sorted((a, b))) for a in world.adjacency for b in world.adjacency[a]})
        return ACTION_PROMPT.format(waypoints=", ".join(w for w in sorted(world.waypoints) if world.in_workspace(w)),
                                    edges=", ".join(f"{a}-{b}" for a, b in edges), state=str(st._asdict()), text=text)
    raise ValueError("mode は interpretation か actions")


def _record(text, raw, mode, prompt, **extra):
    return {"text": text, "raw": raw, "mode": mode, "is_live_inference": mode == "live",
            "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(), **extra}


class RecordedResponseBackend:
    """固定の模擬応答を返す（オフライン）。記録の mode は "recorded"、is_live_inference は False"""
    kind = "recorded"

    def __init__(self, kind="interpretation"):
        data = robotdata.load_recorded_responses()
        self.rows = data["interpretation"] if kind == "interpretation" else data["action_sequence"]
        self.kind_of_output = kind

    def ids(self):
        return sorted({r["id"] for r in self.rows})

    def interpret_command(self, text, world, allowed_actions=robotenv.ACTIONS, item_id=None, style=None):
        rows = [r for r in self.rows if (item_id is None or r["id"] == item_id) and (item_id is not None or r["text"] == text)
                and (style is None or r["style"] == style)]
        if not rows:
            return None
        r = rows[0]
        prompt = build_prompt(text, world, allowed_actions, "interpretation" if self.kind_of_output == "interpretation" else "actions")
        return _record(text, r["raw"], "recorded", prompt, source=r["source"], model=r["model"], style=r["style"],
                       latency_s=r.get("latency_s"), latency_includes_network=False, usage=None,
                       timestamp=None, settings=None, run=r.get("run", 0), id=r["id"])


class CallableLLMBackend:
    """ライブの LLM（ローカル・API）。generate_fn を自分で用意して渡す。既定では呼び出さない"""
    kind = "live"

    def __init__(self, generate_fn, model_name, settings=None, allow_live=False, environ=None):
        self.generate_fn = generate_fn
        self.model_name = model_name
        self.settings = dict(settings or {})
        self.allow_live = allow_live
        self.environ = os.environ if environ is None else environ

    def live_enabled(self):
        return bool(self.allow_live) and self.environ.get(LIVE_ENV_FLAG) == "1" and callable(self.generate_fn)

    def interpret_command(self, text, world, allowed_actions=robotenv.ACTIONS, mode="interpretation", run=0, item_id=None):
        if not self.live_enabled():
            raise LiveLLMDisabled(f"ライブの LLM は無効です（allow_live=True と環境変数 {LIVE_ENV_FLAG}=1 の両方が必要）")
        prompt = build_prompt(text, world, allowed_actions, mode)
        start = time.perf_counter()
        out = self.generate_fn(prompt)
        latency = time.perf_counter() - start
        raw, usage = (out.get("text"), out.get("usage")) if isinstance(out, dict) else (out, None)
        return _record(text, raw, "live", prompt, source=f"live:{self.backend_type}", model=self.model_name,
                       latency_s=latency, latency_includes_network=self.backend_type == "api", usage=usage,
                       timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                       settings=self.settings, run=run, id=item_id, style=None)


class LocalLLMBackend(CallableLLMBackend):
    backend_type = "local"


class APIBackend(CallableLLMBackend):
    backend_type = "api"


CallableLLMBackend.backend_type = "callable"


class LiveLLMDisabled(RuntimeError):
    """ライブの LLM の呼び出しが有効になっていない"""


def interpret_with_llm(backend, text, world, item_id=None, **kwargs):
    """(解釈の結果, 記録)。応答は robotsafety で厳密に確かめる。だめなら reject（invalid_llm_output）"""
    record = backend.interpret_command(text, world, item_id=item_id, **kwargs)
    if record is None:
        return None, None
    value, error = robotsafety.parse_llm_json(record["raw"])
    errors = [error] if error else robotsafety.check_interpretation(value, world)
    record = dict(record, schema_ok=not errors, schema_errors=errors)
    if errors:
        return {"status": "reject", "tasks": [], "reason": "invalid_llm_output"}, record
    return {"status": value["status"], "tasks": value["tasks"], "reason": value["reason"]}, record


def plan_from_llm(backend, text, world, item_id=None, style=None):
    """方式 2（選択）：LLM が直接返した動作系列。(動作系列 or None, 記録)。形が不正なら None"""
    record = backend.interpret_command(text, world, item_id=item_id, style=style)
    if record is None:
        return None, None
    value, error = robotsafety.parse_llm_json(record["raw"])
    errors = [error] if error else robotsafety.check_action_output(value)
    record = dict(record, schema_ok=not errors, schema_errors=errors)
    return (None if errors else value["actions"]), record


def save_records(records, path):
    """記録を JSON Lines で保存する（明示的に呼んだときだけ。API キーは記録に含まれない）。results/・llm_runs/ は Git 管理外"""
    with open(path, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
