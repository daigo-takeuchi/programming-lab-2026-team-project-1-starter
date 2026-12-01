"""F5：データの読み込み（【教員提供コード】このファイルは編集しなくてよい）

data/ の JSON を読み込む。外部のサービス・ダウンロードは使わない。

    load_lexicon()            : ルールベースの解釈の語彙辞書（data/lexicon.json）
    load_candidates()         : 命令候補（登録済みの表現。検索型の解釈が使う）
    load_commands(name)       : 評価用の命令（"small"・"benchmark"・"robustness"・"e2e"）
    load_tiny()               : 手計算用（{"candidates": [...], "commands": [...]}）
    load_recorded_responses() : RecordedResponseBackend 用の模擬応答（実際の LLM の出力ではない）
    char_ngrams(text, n)      : 文字 n-gram のリスト（TF-IDF で使う）
    split_by(items, key)      : 項目を category・lang などで分ける
    summarize(items)          : 件数の内訳を表示する

命令の項目の形：
    {"id", "text", "lang"（ja・en・mixed）, "level"（A〜F、R は拒否・確認要求が正解）, "category", "source", "template_id",
     "expected": {"status": "accept"|"reject"|"clarify", "tasks": [タスク, ...], "reason": 理由 or None}}
命令候補の形：{"id", "text", "lang", "template_id", "source", "status", "tasks", "reason"}
"""

import json
from collections import Counter, defaultdict
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
COMMAND_SETS = ("small", "benchmark", "robustness", "e2e")
STATUSES = ("accept", "reject", "clarify")
SOURCES = {
    "synthetic_template": "テンプレートに名前を入れて作った文（スクリプトで生成）",
    "synthetic_perturbation": "別の文に、決まった規則で誤字を入れた文（スクリプトで生成）",
    "assistant_authored": "開発時に AI コーディング支援が教員の指示で書いた文（LLM の API での自動生成・実際の学生の入力ではない）",
    "fixture_simulated": "LLM の応答の形を模擬した固定の文字列（実際の LLM の出力ではない）",
}


def _read(rel):
    return json.loads((DATA_DIR / rel).read_text(encoding="utf-8"))


def load_lexicon():
    lex = _read("lexicon.json")
    lex.pop("note", None)
    return lex


def load_candidates():
    return _read("commands/candidates.json")["items"]


def load_commands(name):
    if name not in COMMAND_SETS:
        raise ValueError(f"データセットは {COMMAND_SETS} のどれかです")
    return _read(f"commands/{name}.json")["items"]


def load_tiny():
    return _read("commands/tiny.json")


def load_recorded_responses():
    return _read("llm/recorded_responses.json")


def load_manifest():
    return _read("dataset_manifest.json")


def char_ngrams(text, n):
    """文字 n-gram のリスト。長さが n 未満で空でない文は、文全体を 1 つの n-gram にする。空文字は []

    例：char_ngrams("赤を右", 2) → ["赤を", "を右"]、char_ngrams("赤", 2) → ["赤"]
    """
    if n < 1:
        raise ValueError("n は 1 以上")
    if not text:
        return []
    if len(text) < n:
        return [text]
    return [text[i:i + n] for i in range(len(text) - n + 1)]


def expected_of(item):
    """項目の正解（命令候補・評価用のどちらの形でも {"status", "tasks", "reason"} を返す）"""
    src = item.get("expected", item)
    return {"status": src["status"], "tasks": src["tasks"], "reason": src.get("reason")}


def split_by(items, key):
    groups = defaultdict(list)
    for it in items:
        groups[it.get(key)].append(it)
    return dict(sorted(groups.items(), key=lambda kv: str(kv[0])))


def summarize(items, keys=("category", "lang", "source")):
    for key in keys:
        counts = Counter(it.get(key) for it in items)
        print(f"  {key}: " + "、".join(f"{k} {v}" for k, v in sorted(counts.items(), key=lambda kv: str(kv[0]))))
