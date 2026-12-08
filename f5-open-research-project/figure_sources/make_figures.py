"""【教員用】F5 の図表（v1.2 Visual Learning Edition 候補、Phase 2.2）を作り、figure_manifest.json を更新する

C1・D3・F1 の正式版と A1 パイロット（教員検証済み）と同じ体裁にする：
- 共通スタイル tools/visual_learning/vlstyle.py（幅 1000 px、DPI 100、文字の階層 FS、IPAex ゴシック、256 色に減色）
- 図の中に題を書かない（題・長い説明は Markdown のキャプション）。縦の構成にして横に広げない。
- 学生の関数・solutions/・data/ のデータセットは使わない。命令文・地点・コストは**架空の例**。正規化は本文の 4 段階を**手で**当てはめた値、
  解釈の出力は 3 つの形（accept・reject・clarify）だけを示し、語彙辞書の対応は描かない。ステップ応答は**模式の曲線**（実測ではない）。
- 表 F5-Tab01 は制御器の作り方・必要な情報・実行時の計算だけ（第2E・2N・3E 章の本文のまとめ）。第3E 章の考察課題の答え（重力の条件での
  定常偏差の違いなど）と、どの制御器が優れるかの結論は書かない。

設計の出典：teacher_audit/visual_learning_edition/02_visual_content_design.md の F5（7 件）。

実行（starter リポジトリの直下で）:
    PYTHONDONTWRITEBYTECODE=1 <python> f5-open-research-project/figure_sources/make_figures.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
REPO = TOPIC.parent
sys.path.insert(0, str(REPO / "tools" / "visual_learning"))
sys.dont_write_bytecode = True

import vlmanifest  # noqa: E402
import vlstyle as S  # noqa: E402

FIG = TOPIC / "figures"
TAB = TOPIC / "figure_sources" / "tables"
EDITION = "v1.2 Visual Learning Edition（Phase 2.2 候補。教員の確認待ち・未リリース）"
GRAY = "#6B7280"
STUDENT = "#B78B42"


def fig01():
    """自然言語の指示からロボットまでの 7 つの層と、担当（学生・教員提供）"""
    fig = S.figure(1000, 1030)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 10.3))
    layers = [("1 自然言語の解釈", "命令文 → 構造化タスク（JSON）", "学生（コア・Route A）", True),
              ("2 動作系列の生成", "タスク → HOME・MOVE・GRASP・LIFT・PLACE・RELEASE", "学生（コア・Route B）", True),
              ("3 安全性・実行可能性の検証", "第 1 層：学生の検証 ＋ 第 2 層：教員提供の強制チェック", "学生＋教員提供", True),
              ("4 目標状態の生成", "動作 → 関節の目標角度", "教員提供", False),
              ("5 運動制御", "状態と目標 → トルク（PID・LQR・ANN・SNN）", "学生（Route E・F）", True),
              ("6 制御対象の物理", "1 自由度の関節の数理モデル・MuJoCo（選択）", "教員提供", False),
              ("7 観測とフィードバック", "センサー（ノイズ）→ 制御器", "教員提供", False)]
    for k, (name, sub, who, stu) in enumerate(layers):
        y = 8.75 - k * 1.2
        S.box(ax, 0.3, y, 6.4, 0.95, f"{name}\n{sub}", color=STUDENT if stu else S.MUTED, fontsize=S.FS["small"], ls="--" if stu else "-")
        ax.text(6.95, y + 0.47, who, fontsize=S.FS["small"], va="center", color=STUDENT if stu else GRAY)
        if k < 6:
            S.arrow(ax, 3.5, y - 0.02, 3.5, y - 0.23, color=GRAY, lw=1.4)
    S.box(ax, 0.3, 0.2, 3.0, 0.75, "Mock Robot（必須）", color=S.GOOD, fontsize=S.FS["small"])
    S.box(ax, 3.7, 0.2, 3.0, 0.75, "実機（既定で無効）", color=S.BAD, fontsize=S.FS["small"], ls=":")
    ax.text(6.95, 0.57, "今回は実機を動かさない", fontsize=S.FS["small"], va="center", color=S.BAD)
    ax.text(0.3, 10.05, "生成 AI の出力は信頼済みの制御命令として扱わない（作るのは高レベルの目標だけ）", fontsize=S.FS["small"], weight="bold", va="center")
    ax.text(9.8, 1.25, "破線の枠：学生が実装する層", ha="right", fontsize=S.FS["small"], color=STUDENT)
    return S.save_png(fig, FIG / "F5-Fig01.png")


def fig02():
    """命令文 → 正規化（4 段階、手で当てはめた例）→ 構造化コマンドの 3 つの形"""
    fig = S.figure(1000, 940)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 9.4))
    ax.text(0.2, 9.1, "(a) 正規化（normalize_command）：架空の命令文に、第1.2 章の 4 段階を順に当てはめる", fontsize=S.FS["note"], weight="bold", va="center")
    rows = [("入力", "「Ｍｏｖｅ　the 緑の箱、上の棚へ！」"), ("① NFKC", "「Move the 緑の箱、上の棚へ!」（全角の英字・空白・！を半角に）"),
            ("② 小文字", "「move the 緑の箱、上の棚へ!」"), ("③ 記号 → 空白", "「move the 緑の箱 上の棚へ 」（、と ! は句読点 P）"),
            ("④ 空白をそろえる", "「move the 緑の箱 上の棚へ」")]
    for k, (a, b) in enumerate(rows):
        y = 8.3 - k * 0.72
        S.box(ax, 0.3, y - 0.28, 2.2, 0.56, a, color=S.INPUT if k == 0 else S.PROCESS, fontsize=S.FS["small"])
        ax.text(2.75, y, b, fontsize=S.FS["small"], va="center")
    ax.text(0.2, 4.2, "(b) 解釈（rule_based_interpret）の結果は 3 つの形のどれか（構造化コマンド）", fontsize=S.FS["note"], weight="bold", va="center")
    outs = [("accept", S.GOOD, '{"status": "accept",\n "tasks": [{\n   "intent": "pick_and_place",\n   "object": 物体 ID,\n   "destination": 配置先 ID}],\n "reason": None}'),
            ("reject", S.BAD, '{"status": "reject",\n "tasks": [],\n "reason": "unsafe_request" など}'),
            ("clarify", S.PROCESS, '{"status": "clarify",\n "tasks": [],\n "reason": "missing_object" など}')]
    for k, (name, col, txt) in enumerate(outs):
        x = 0.3 + k * 3.25
        S.box(ax, x, 1.15, 3.05, 2.55, "", color=col, fill_alpha=0.08)
        ax.text(x + 0.15, 3.45, name, fontsize=S.FS["note"], weight="bold", color=col, va="center")
        ax.text(x + 0.15, 2.25, txt, fontsize=11, va="center")
    ax.text(0.3, 0.55, "どの形になるかは、語彙辞書 LEX と第1.2 章の表の順（上から最初に当てはまったもの）で決まる。\n命令文は図のための架空の例（データセット・【動作確認】の文ではない）",
            fontsize=S.FS["small"], va="center", color=GRAY)
    return S.save_png(fig, FIG / "F5-Fig02.png")


def fig03():
    """状態を頂点・動作を辺とするグラフ。BFS（動作の数が最小）と Dijkstra（コストの合計が最小）の違い（架空の地点とコスト）"""
    fig = S.figure(1000, 800)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 8))
    pos = {"HOME": (1.2, 4.6), "P1": (4.6, 6.9), "P2": (4.6, 2.3), "BOX": (8.4, 4.6)}
    edges = [("HOME", "BOX", 9.0), ("HOME", "P1", 2.0), ("P1", "BOX", 2.5), ("HOME", "P2", 3.0), ("P2", "BOX", 3.0)]
    for a, b, c in edges:
        (x1, y1), (x2, y2) = pos[a], pos[b]
        ax.plot([x1, x2], [y1, y2], color="#C0C4CC", lw=2.2, zorder=1)
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.22, f"{c:g}", ha="center", fontsize=S.FS["small"], color=GRAY,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"))
    ax.plot([pos["HOME"][0], pos["BOX"][0]], [pos["HOME"][1] - 0.06, pos["BOX"][1] - 0.06], color=S.INPUT, lw=4, alpha=0.7, zorder=2)
    ax.plot([pos["HOME"][0], pos["P1"][0], pos["BOX"][0]], [pos["HOME"][1] + 0.06, pos["P1"][1], pos["BOX"][1] + 0.06], color=S.GOOD, lw=4, alpha=0.7, zorder=2)
    for n, (x, y) in pos.items():
        ax.scatter([x], [y], s=2600, color="white", edgecolor=S.INK, lw=2, zorder=3)
        ax.text(x, y, n, ha="center", va="center", fontsize=S.FS["small"], weight="bold", zorder=4)
    ax.text(0.3, 7.6, "頂点：ロボットの状態（位置・物体の場所・把持）　辺：動作（ここでは MOVE だけを描き、数字は区間のコスト）",
            fontsize=S.FS["small"], va="center")
    ax.text(0.3, 1.0, "青：BFS → 動作の数が最小（MOVE 1 回、コスト 9）", fontsize=S.FS["note"], color=S.INPUT, va="center", weight="bold")
    ax.text(0.3, 0.4, "緑：Dijkstra 法 → コストの合計が最小（MOVE 2 回、コスト 2 ＋ 2.5 ＝ 4.5）", fontsize=S.FS["note"], color=S.GOOD, va="center", weight="bold")
    ax.text(9.8, 1.55, "地点とコストは図のための架空の例", ha="right", fontsize=S.FS["small"], color=GRAY)
    return S.save_png(fig, FIG / "F5-Fig03.png")


def fig04():
    """二層の安全構造：学生の検証（第 1 層）→ 教員提供の強制チェック（第 2 層）→ Mock Robot"""
    fig = S.figure(1000, 860)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 8.6))
    S.box(ax, 3.0, 7.4, 4.0, 0.85, "動作系列（計画）", color=S.INPUT, fontsize=S.FS["note"])
    S.arrow(ax, 5.0, 7.38, 5.0, 6.95, color=GRAY, lw=1.6)
    S.box(ax, 2.2, 5.6, 5.6, 1.3, "第 1 層（学生）：validate_action_sequence\n実行の前に全体を模擬し、最初の誤りの位置と理由を返す",
          color=STUDENT, fontsize=S.FS["small"], ls="--")
    S.arrow(ax, 7.85, 6.25, 8.45, 6.25, color=S.BAD, lw=1.6)
    S.box(ax, 8.5, 5.75, 1.4, 1.0, "拒否\n（理由）", color=S.BAD, fontsize=S.FS["small"])
    S.arrow(ax, 5.0, 5.58, 5.0, 5.15, color=GRAY, lw=1.6)
    ax.text(5.15, 5.36, "valid", fontsize=S.FS["small"], color=S.GOOD, va="center")
    S.box(ax, 2.2, 3.75, 5.6, 1.35, "第 2 層（教員提供）：robotsafety と各 Backend\n許可された動作・対象・作業範囲・長さを必ず確かめ、\n実行の直前に前提条件を確かめる",
          color=S.MUTED, fontsize=S.FS["small"], fill_alpha=0.3)
    S.arrow(ax, 7.85, 4.42, 8.45, 4.42, color=S.BAD, lw=1.6)
    S.box(ax, 8.5, 3.92, 1.4, 1.0, "拒否", color=S.BAD, fontsize=S.FS["small"])
    S.arrow(ax, 5.0, 3.73, 5.0, 3.3, color=GRAY, lw=1.6)
    S.box(ax, 3.0, 2.4, 4.0, 0.85, "Mock Robot で実行", color=S.GOOD, fontsize=S.FS["note"])
    ax.text(0.3, 1.55, "学生の検証に誤りがあっても、第 2 層を通らない命令は実行されない。", fontsize=S.FS["small"], va="center")
    ax.text(0.3, 1.0, "validate_action_sequence の中で robotsafety・Mock 環境（world._apply）を使わない（第1.7 章）。", fontsize=S.FS["small"], va="center")
    ax.text(0.3, 0.45, "ソフトウェアの検証だけでは実機の安全は保証できない。", fontsize=S.FS["small"], va="center", color=S.BAD, weight="bold")
    return S.save_png(fig, FIG / "F5-Fig04.png")


def fig05():
    """フィードバック制御のループ（1 自由度の関節）"""
    fig = S.figure(1000, 620)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 6.2))
    ax.text(0.05, 4.6, "目標\nθ_ref", fontsize=S.FS["small"], ha="left", va="center")
    S.arrow(ax, 0.75, 4.6, 1.55, 4.6, color=S.INK, lw=1.8)
    ax.scatter([1.85], [4.6], s=700, color="white", edgecolor=S.INK, lw=2, zorder=3)
    ax.text(1.85, 4.6, "Σ", ha="center", va="center", fontsize=S.FS["note"], zorder=4)
    ax.text(1.55, 4.95, "＋", fontsize=S.FS["small"])
    ax.text(1.95, 4.05, "−", fontsize=S.FS["label"])
    S.arrow(ax, 2.15, 4.6, 2.95, 4.6, color=S.INK, lw=1.8)
    ax.text(2.55, 4.85, "誤差 e", fontsize=S.FS["small"], ha="center")
    S.box(ax, 3.0, 3.95, 2.4, 1.3, "制御器\nPID・LQR・ANN・SNN", color=STUDENT, fontsize=S.FS["small"], ls="--")
    S.arrow(ax, 5.45, 4.6, 6.25, 4.6, color=S.INK, lw=1.8)
    ax.text(5.85, 4.85, "トルク u", fontsize=S.FS["small"], ha="center")
    ax.text(5.85, 3.65, "飽和 ±1 N·m", fontsize=11, ha="center", color=GRAY)
    S.box(ax, 6.3, 3.95, 2.3, 1.3, "制御対象\n1 自由度の関節", color=S.MUTED, fontsize=S.FS["small"], fill_alpha=0.3)
    S.arrow(ax, 8.65, 4.6, 9.6, 4.6, color=S.INK, lw=1.8)
    ax.text(9.65, 4.6, "θ", fontsize=S.FS["note"], va="center")
    ax.plot([9.3, 9.3, 7.45], [4.6, 2.2, 2.2], color=S.INK, lw=1.8)
    S.box(ax, 5.1, 1.7, 2.3, 1.0, "センサー（ノイズ）", color=S.MUTED, fontsize=S.FS["small"], fill_alpha=0.3)
    ax.plot([5.05, 1.85], [2.2, 2.2], color=S.INK, lw=1.8)
    S.arrow(ax, 1.85, 2.2, 1.85, 4.3, color=S.INK, lw=1.8)
    ax.text(2.0, 3.1, "測定値 θ", fontsize=S.FS["small"])
    ax.text(0.3, 0.8, "制御周期ごとに 1 回まわる。PID は e から、LQR は状態 (θ, ω) と目標の差から u を求める（第2E.2 章）。", fontsize=S.FS["small"], va="center")
    ax.text(0.3, 0.3, "破線の枠：学生が実装する制御の計算（飽和は共通の Controller が行う）", fontsize=S.FS["small"], va="center", color=STUDENT)
    return S.save_png(fig, FIG / "F5-Fig05.png")


def fig06():
    """ステップ応答と評価指標の定義（模式の曲線。実測ではない）"""
    import numpy as np
    fig = S.figure(1000, 720)
    ax = fig.add_axes((0.1, 0.3, 0.86, 0.64))
    t = np.linspace(0, 3.0, 600)
    zeta, wn = 0.35, 5.0
    wd = wn * math.sqrt(1 - zeta ** 2)
    ref = 0.5
    th = ref * (1 - np.exp(-zeta * wn * t) * (np.cos(wd * t) + zeta / math.sqrt(1 - zeta ** 2) * np.sin(wd * t)))
    band = 0.05
    ax.axhspan(ref - band * ref, ref + band * ref, color=S._alpha(S.GOOD, 0.18))
    ax.axhline(ref, color=S.INK, ls="--", lw=1.6)
    ax.plot(t, th, color=S.INPUT, lw=2.8)
    k = int(np.argmax(th))
    ax.annotate("", xy=(t[k], th[k]), xytext=(t[k], ref), arrowprops=dict(arrowstyle="<->", color=S.BAD, lw=1.6))
    ax.text(t[k] + 0.25, th[k] + 0.01, "オーバーシュート\n（step の大きさに対する %）", fontsize=S.FS["small"], color=S.BAD, va="center")
    out = np.where(np.abs(th - ref) > band * ref)[0]
    ts = t[out[-1] + 1]
    ax.axvline(ts, color=S.PROCESS, ls=":", lw=1.8)
    ax.text(ts + 0.04, 0.12, "整定時間：許容幅を\n最後に超えたサンプルの\n次の時刻", fontsize=S.FS["small"], color=S.PROCESS)
    ax.text(2.95, ref + band * ref + 0.012, "許容幅 band × |step|", fontsize=S.FS["small"], color=S.GOOD, ha="right")
    ax.axvspan(2.4, 3.0, color=S._alpha(S.MUTED, 0.35))
    ax.text(2.7, 0.22, "定常偏差：\n最後の区間の\n|e| の平均", fontsize=S.FS["small"], ha="center")
    ax.set_xlim(0, 3.0)
    ax.set_ylim(0, 0.75)
    ax.set_xticks([])
    ax.set_yticks([0, ref])
    ax.set_yticklabels(["初期値", "目標"])
    ax.set_xlabel("時間 →", fontsize=S.FS["label"])
    ax.set_ylabel("関節の角度 θ", fontsize=S.FS["label"])
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    note = S.blank_axes(fig, rect=(0, 0, 1, 0.18), xlim=(0, 10), ylim=(0, 1.8))
    note.text(0.3, 1.2, "RMSE は全区間の誤差の大きさ。指標の正確な定義（区間・単位・目標が一定でないとき）は上の表のとおり", fontsize=S.FS["small"], va="center")
    note.text(0.3, 0.55, "形を示す模式図（実測ではない）。値は evaluate_controller と第3E 章の実験で求める", fontsize=S.FS["small"], va="center", color=GRAY)
    return S.save_png(fig, FIG / "F5-Fig06.png")


TAB01 = """| 制御器 | 設計・調整に必要なもの | この教材での作り方 | 1 回の計算（制御の実行時） |
| --- | --- | --- | --- |
| PID | 誤差 e（モデルは不要） | ゲイン kp・ki・kd を**手で調整**（第2E.2 章） | 誤差・積分・微分から u（決まった少ない回数の計算） |
| LQR | 制御対象の線形モデル（A_d・B_d）と重み Q・R | ゲイン K を教員提供の `robotcontrol.dlqr` で**事前に計算**（線形モデル・重力なし） | 行列ベクトル積 u ＝ −K (x − x_ref) |
| ANN | 学習データ（第2N 章） | 出力層だけを**リッジ回帰**で学習 | ニューロンの数 N に応じた積和 |
| SNN | 学習データ（第2N 章）と、内部ステップの数 K など | 出力層だけを**リッジ回帰**で学習（ANN と同じニューロンの数・同じデータ） | N と K に応じた更新・発火の処理 |

**調整の手間と条件が制御器ごとに違います**（PID は手の調整、LQR は Q・R からの計算、ANN・SNN は学習）。性能・頑健性・計算の時間の比較は、
実験 E1〜E7 で**同じ条件**をそろえて測ります。どれが優れているかを前提にしません。
"""


def main():
    font = S.setup()
    fs = [fig01(), fig02(), fig03(), fig04(), fig05(), fig06()]
    TAB.mkdir(parents=True, exist_ok=True)
    (TAB / "F5-Tab01.md").write_text(TAB01, encoding="utf-8")
    nbs = {"main": {"source": "F5_generative_ai_robotics_starter.ipynb", "prototype": "F5_generative_ai_robotics_starter.ipynb",
                    "build": {"command": ["scripts/build_notebook.py", "--output", "{out}"],
                              "generator_key": None,   # F5 の指紋は文字列（metadata.f5_generator）で、vlbuild の形式と違う。上書きの防止は F5 の build_notebook.py が行う
                              "cell_edition": "1.2-visual-learning-phase2-2"}}}
    gen = "figure_sources/make_figures.py"
    fig = lambda i, info, **kw: dict({"id": i, "notebook": "main", "type": "figure", "file": f"figures/{info['file']}", "sha256": info["sha256"],  # noqa: E731
                                      "bytes": info["bytes"], "width": info["width"], "height": info["height"], "generator": gen,
                                      "data_files": [], "source_license": ""}, **kw)
    spec = [
        ("F5-Fig01", "f5-002", "自然言語の指示からロボットまでの 7 つの層", "概念図・模式図",
         "自然言語の解釈、動作系列の生成、安全性の検証、目標状態の生成、運動制御、制御対象の物理、観測とフィードバックの 7 層と、学生の実装と教員提供の区別、Mock Robot と既定で無効の実機",
         "この教材の**層**と担当です（くわしくは下の表）。破線の枠が学生の実装です。\n\n"
         "- 生成 AI の出力は信頼済みの制御命令として扱いません。実機は既定で無効で、今回は動かしません。",
         "課題の全体像と層の分離を最初に図でつかむ", ["下の表と一致しているか", "実機を動かすと誤解させないか"]),
        ("F5-Fig02", "f5-016", "命令文 → 正規化 → 構造化コマンド", "架空データを用いた説明図",
         "全角の英字や句読点を含む架空の命令文に、NFKC、小文字、記号を空白に、空白をそろえる、の 4 段階を当てはめた結果と、解釈の結果の accept、reject、clarify の 3 つの形",
         "正規化の 4 段階を、**架空の命令文**に手で当てはめたものと、解釈の結果の 3 つの形です（語彙辞書の対応は描いていません）。\n\n"
         "- どの形になるかは、下の表の順（上から最初に当てはまったもの）で決まります。データセットの命令文は使っていません。",
         "normalize_command・rule_based_interpret の入出力を図でつかむ", ["第1.2 章の仕様と一致しているか", "【動作確認】・データセットの例を使っていないか"]),
        ("F5-Fig03", "f5-042", "状態のグラフと、BFS・Dijkstra 法の違い", "概念図・模式図",
         "HOME、P1、P2、BOX の 4 地点の架空のグラフで、BFS は動作の数が最小の直接の移動でコスト 9、Dijkstra 法は P1 を通るコスト 4.5 の経路を選ぶ様子",
         "状態を頂点、動作を辺とするグラフの探索です（ここでは MOVE の辺だけを描いた架空の例）。\n\n"
         "- **BFS は動作の数**、**Dijkstra 法はコストの合計**を最小にします（上の表）。目的が違うので、選ぶ計画が違うことがあります。",
         "2 つの探索の目的の違いを図でつかむ", ["第1.5 章の表と一致しているか", "実験 C2 の結果の答えになっていないか"]),
        ("F5-Fig04", "f5-063", "二層の安全構造と Mock Robot", "概念図・模式図",
         "動作系列を学生の検証が先に調べて誤りなら拒否し、通ったものを教員提供の強制チェックがもう一度調べてから Mock Robot で実行する二層の流れ",
         "第1.7 章の**二層の安全構造**です（上の表）。学生の検証に誤りがあっても、第 2 層を通らない命令は実行されません。\n\n"
         "- ソフトウェアの検証だけでは実機の安全は保証できません。",
         "安全性の層の役割を図でつかむ", ["第1.7 章の表と一致しているか", "validate_action_sequence の仕様の答えになっていないか"]),
        ("F5-Fig05", "f5-131", "フィードバック制御のループ", "概念図・模式図",
         "目標角度と測定値の差の誤差から制御器がトルクを求め、関節を動かし、センサーで測った角度を戻すフィードバックのループ",
         "Route E の制御のループです。制御周期ごとに 1 回まわります。破線の枠が学生の実装（`pid_step`・`lqr_step` など）です。\n\n"
         "- 飽和（±1 N·m）は共通の Controller が行います（下の仕様）。",
         "制御の構造と、どこを実装するかを図でつかむ", ["第2E.2 章の仕様と一致しているか"]),
        ("F5-Fig06", "f5-141", "ステップ応答と評価指標の定義（模式図）", "概念図・模式図",
         "一定の目標への応答の模式の曲線で、オーバーシュート、許容幅、整定時間、定常偏差を求める区間を示した図",
         "`evaluate_controller` の指標の意味を示す**模式図**です（実測ではありません。正確な定義は下の表）。\n\n"
         "- 整定時間は、許容幅を**最後に超えた**サンプルの次の時刻です。定常偏差は最後の区間の |e| の平均です。",
         "指標の定義を図でつかむ", ["第2E.3 章の表の定義と一致しているか", "evaluate_controller の完成コードになっていないか"]),
    ]
    items = [fig(i, info, anchor_cell_id=a, design_id=i, title=t, kind=k, alt=al, caption=c, purpose=pu, review_points=rp)
             for info, (i, a, t, k, al, c, pu, rp) in zip(fs, spec)]
    items.append({"id": "F5-Tab01", "notebook": "main", "type": "table", "markdown_file": "figure_sources/tables/F5-Tab01.md", "generator": gen,
                  "anchor_cell_id": "f5-188", "design_id": "F5-Tab01", "title": "制御器の作り方と、1 回の計算", "kind": "表",
                  "alt": "PID、LQR、ANN、SNN の設計に必要なもの、この教材での作り方、制御の実行時の 1 回の計算をまとめた表",
                  "caption": "実験の前に、4 つの制御器の**作り方と条件の違い**を整理した表です（第2E・2N 章の本文のまとめ）。\n\n"
                             "- どれが優れているかは書いていません。実験 E1〜E7 で同じ条件をそろえて測ります。",
                  "purpose": "比較の前提（調整の手間・条件の違い）を整理する", "review_points": ["第3E 章の考察課題の答えになっていないか", "SNN が優れると誤解させないか"],
                  "data_files": [], "source_license": ""})
    p = vlmanifest.write_manifest(TOPIC, "F5", nbs, items)
    m = json.loads(p.read_text(encoding="utf-8"))
    m["edition"] = EDITION
    vlmanifest.save_manifest(TOPIC, m)
    print(f"フォント {font}：図表 {len(items)} 件 → {p.relative_to(REPO)}")
    for it in items:
        print(f"  {it['id']}  {it.get('width', '-')}×{it.get('height', '-')}  {it.get('bytes', 0):,} B  → {it['anchor_cell_id']}")


if __name__ == "__main__":
    main()
