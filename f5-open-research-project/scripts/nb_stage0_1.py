"""Notebook の Stage 0（研究目的・環境・安全・ルートの選択）と Stage 1（共通必須コア）。build_notebook.py から呼ぶ（教員用、配布しない）"""


def build(b):
    md, code, task, hints, chapter, stage = b.md, b.code, b.task, b.hints, b.chapter, b.stage
    TEACHER, CHECK, THINK, EXPERIMENT, WRITE, STUB = b.TEACHER, b.CHECK, b.THINK, b.EXPERIMENT, b.WRITE, b.STUB

    # ==================================================================
    # Stage 0
    # ==================================================================
    md("""
# F5：生成 AI を用いた自然言語指示に基づくロボット動作計画と安全な実行制御
### Natural Language-driven Robot Planning and Safe Execution with Generative AI

**Programming Lab 2026 Team Project 1 ／ F5「自由テーマによるアルゴリズム研究」**（このチームの研究テーマ）

> F5 の正式なトピック名は「自由テーマによるアルゴリズム研究」です。上のタイトルは、このチームが選んだ研究テーマです。
> 研究の方向は、自然言語の解釈・動作計画だけでなく、**運動制御（PID・LQR・ANN・SNN）と神経回路の計算資源効率**にも広げられます。

## 目次

| Stage | 内容 | 対象 |
| --- | --- | --- |
| **Stage 0** | 研究の目的・制御の階層・環境・安全・**研究ルートの選択** | 全員 |
| **Stage 1** | 共通必須コア：命令データ・正規化・ルールベースの解釈・評価・動作プリミティブ・BFS／Dijkstra 法・安全検証・Mock Robot・統合 | **全員必須（7 関数）** |
| **Stage 2** | 研究ルート別の実装：A 言語・B 計画・E 運動制御・N（E・F 共通の神経回路の部品）・F ニューロモルフィック | **選んだルートが必須** |
| **Stage 3** | 比較評価：時間計算量・空間計算量・実測の時間・メモリ・演算数・タスク性能・制御性能・リアルタイム性・Pareto 分析 | 選んだルート |
| **Stage 4** | MuJoCo とロボットアームの実機への展開（上位制御と下位制御の区別） | 選択 |
| **Stage 5** | 独自研究・Research Questions・まとめと発表 | 全員 |

VS Code では、左の「アウトライン（OUTLINE）」に見出しが表示されます。見出しの左の矢印で、章ごとに折りたためます。

**このチーム課題への取り組み方**

- 最初からすべてを理解したり、すべての課題を完成させたりする必要はありません。まずは必修（基本）の課題（「必須」「全員必須」の課題）を中心に、できるところから取り組みましょう。発展・選択の課題は、チームの進捗や興味に応じて挑戦してください。
- 「全員必須」「全員」は、どのチームも取り組む共通の範囲という意味です。メンバー一人ひとりがすべてを個別に実装するという意味ではありません。担当したコードを理解し、説明できるようになることを目指しましょう。
- 【動作確認】の `[NG]`・未実装の表示や、unittest の失敗・スキップは、今の進み具合と次に取り組むことを知るための情報です。判定の基準は変わりません。結果は表示どおりに記録しましょう。
- 発表では、発表時点で達成したところまでの成果をまとめてください。すべてが完成している必要はありません。うまくいかなかったこととその原因、AI の使い方の工夫、今後の課題も大切な成果です。
- AI を使うときは、生成されたコードを読み、テストや実験で動作を確かめながら進めましょう。テストの期待値の書き換えや失敗したテストの削除で、成功に見せることはしないでください。
- 関数の仕様、データの扱い、安全・セキュリティ・ライセンスについての「必ず」は、技術上・安全上の要件です。詳しくは `README.md` の「このチーム課題への取り組み方」を見てください。
""")
    md("""
## 学習ロードマップ

```
Stage 0 ─ ルートを選ぶ（設定のセルの SELECTED_ROUTES）
   │
Stage 1 ─ 共通必須コア（全員、7 関数）
   │      normalize_command → rule_based_interpret → evaluate_predictions
   │      reconstruct_plan → bfs_plan → dijkstra_plan → validate_action_sequence → 統合（Mock Robot）
   │
Stage 2 ─ 選んだルートの実装（3〜8 関数）
   │      A：編集距離・TF-IDF・検索         B：テンプレート・A*・Greedy・全探索
   │      E：制御対象・PID・LQR・評価 ＋ N   F：N ＋ RNN・イベント駆動・演算数
   │      N（E・F 共通）：ANN の順伝播・LIF ニューロン・スパイクのデコード・SNN
   │
Stage 3 ─ 選んだルートの比較評価（理論計算量・実測・性能）
   │
Stage 4 ─ （選択）MuJoCo・実機
   │
Stage 5 ─ 独自研究・まとめ
```

## 研究ルート選択表

| ルート | テーマ | 中心の問い | 追加の必須関数 | 発展（選択） | 必須の合計（コア 7 ＋） |
| --- | --- | --- | --- | --- | --- |
| **A：Language Intelligence** | 自然言語の解釈 | Rule-based・編集距離・TF-IDF と LLM の違い | levenshtein_distance・build_tfidf_index・cosine_similarity・retrieve_command（4） | compare_llm_outputs | 11 |
| **B：Planning Intelligence** | 動作計画・探索・最適化 | Template・BFS・Dijkstra・A*・Greedy・全探索の違い | template_plan・astar_plan・nearest_neighbor_task_order・exhaustive_task_order（4） | dp_task_order・two_opt_task_order | 11 |
| **E：Motor Control Intelligence** | 運動制御 | PID・LQR・ANN・SNN の制御性能と計算性能 | plant_step・pid_step・lqr_step・evaluate_controller ＋ N の 4 | pareto_front | 15 |
| **F：Neuromorphic Computing** | 神経回路の情報処理と計算資源 | ANN・RNN・SNN、疎結合、イベント駆動の効率 | N の 4 ＋ rnn_step・event_driven_synapse・estimate_operation_count | pareto_front | 14 |

- **N（E・F 共通）**：ann_forward・lif_step・decode_spikes・snn_step。E と F の両方を選ぶチームは 1 回だけ実装します（合計 18）。
- 旧ルート C（複数タスクの順序の最適化）は Route B の一部、旧ルート D（MuJoCo・実機）は Stage 4 として、どのルートからも使えます。
- **選んだルートでは、複数のアルゴリズムの自己実装・理論計算量・実測の計算資源・比較実験が必須**です。F5 は自由課題なので、
  教員と相談して別の方向（例：A と E の統合）にしてもかまいません。
""")
    chapter("第0章　研究の目的と制御の階層", "全員（読む）", "なし",
            "層に分けて作る理由、生成 AI を使う部分と自分で実装する部分の区別", "なし", "—", "第0.2章（環境と安全）")
    md("""
「赤いブロックを右の箱に移して」と話しかけると、ロボットが動く——。この教材では、その仕組みを**層に分けて**作り、
**アルゴリズムとして実装・比較・評価**します。

| 層 | 内容 | この教材での担当 |
| --- | --- | --- |
| 1 自然言語の解釈 | 命令文 → 構造化タスク（JSON） | Rule-based（コア）、編集距離・TF-IDF（A）、LLM（A・発展） |
| 2 タスク・動作系列の生成 | タスク → HOME・MOVE・GRASP・LIFT・PLACE・RELEASE の系列 | BFS・Dijkstra（コア）、Template・A*・順序の最適化（B） |
| 3 安全性・実行可能性の検証 | 動作系列の検証（学生）＋ Backend の強制チェック（教員提供） | コア |
| 4 軌道・目標状態の生成 | 動作 → 関節の目標角度・目標の軌道 | 教員提供（robotcontrol の reference） |
| 5 運動制御入力の計算 | 状態と目標 → トルク | PID・LQR・ANN・SNN（E・F） |
| 6 制御対象の物理 | トルク → 次の状態 | 1 自由度の関節の数理モデル（E）、MuJoCo（Stage 4） |
| 7 観測とフィードバック | センサー（ノイズ）→ 制御器 | 教員提供 |

**生成 AI の出力は、信頼済みの制御命令として扱いません**。生成 AI が作るのは高レベルの目標（タスク・目標角度）だけで、トルク・電流・
PWM などの制御信号を作らせて送ることはしません。**同じ高レベルの指示に、PID・LQR・ANN・SNN のどれでも使える**ように、
制御器は共通のインターフェース（`robotcontrol.Controller`：reset・step・resources）を持ちます。

| Level（環境） | 中身 | 扱い |
| --- | --- | --- |
| 0 Mock Robot | 離散的な状態遷移（物理シミュレーションではない） | **必須**（Stage 1） |
| 制御の Stage 1 | 1 自由度の回転関節の数理モデル | Route E・F の基本（Stage 2〜3） |
| 制御の Stage 2〜3 / Level 1 | MuJoCo（2 自由度・多自由度は発展） | 選択（Stage 4） |
| Level 2 / 制御の Stage 4 | ロボットアームの実機 | 教員の確認・許可・監督の下でのみ（今回は動かさない） |

**Mock・数理モデルでの成功は、実機での成功ではありません。SNN が ANN や LQR より優れている、という結論を前提にしません**
（条件によって変わる性能の差とトレードオフを明らかにすることが研究の目標です）。
""")
    chapter("第0.2章　環境のセットアップ・安全・研究ルートの設定", "全員", "なし",
            "外部に接続しない設定の確認、研究ルートの選択", "なし", "—", "第1.1章")
    md("""
- **必須の課題は Python の標準ライブラリだけで動きます**（Python 3.10 以上）。matplotlib・MuJoCo・NumPy・LLM の SDK は選択です。
- **API キーを Notebook・ソースコード・Git・ログに書かないでください。**料金が発生する API は**教員の許可**を得てから使います。
- **実機の制御は、この Notebook の Run All では始まりません。**実機は既定で無効です（Stage 4）。
- この教材の「安全」はソフトウェアの検証です。**ソフトウェアの検証だけでは実機の安全は保証できません。**
- **共同作業**：この Notebook はチームで 1 つです。同じ Notebook を同時に編集しない・担当の関数と章を決める・作業の前に `git pull`・
  **出力を消してから**コミットする（README の「チームでの共同作業」）。各自の実験用の補助 Notebook を作ってもよいですが、
  **学生実装課題の正本はこのメイン Notebook** です。
""")
    md(TEACHER + "　設定（**SELECTED_ROUTES をチームで選んだルートに書きかえます**）と、教員提供のモジュールの読み込み。")
    code('''
# ---- 研究ルートの選択（チームで選んだルートだけを残す。最初は全部を表示）----
SELECTED_ROUTES = {"A", "B", "E", "F"}
# ---- 外部への接続のフラグ（既定はすべて False。Run All で外部に接続しない）----
USE_LIVE_LLM = False      # 第2A.3章：ライブの LLM。True にしても、環境変数 F5_ENABLE_LIVE_LLM=1 と generate_fn が必要
RUN_MUJOCO = False        # Stage 4：MuJoCo（MuJoCo が入っている環境だけ）
USE_REAL_ROBOT = False    # Stage 4：実機（この Starter では常に未実行）

import os, sys, platform
from pathlib import Path
if not Path("robotdata.py").exists():          # 親フォルダ（モノレポ・チームのリポジトリの外側）から開いた場合
    for _cand in (Path("f5-open-research-project"), Path("f5-generative-ai-robotics-starter")):
        if (_cand / "robotdata.py").exists():
            os.chdir(_cand)
            break
if os.getcwd() not in sys.path:
    sys.path.insert(0, os.getcwd())
import json, collections, statistics
import robotdata, robotenv, robotsafety, robotbackend, robotllm, robotbench, robotcheck, robotviz, robotcontrol, robotneuro
from robotcheck import check, check_raises, check_state, run_if_implemented, summary


def route(r):
    """選んだルートなら True。選んでいなければ [スキップ] と表示して False（未選択のルートの実験は実行しない）"""
    if r in SELECTED_ROUTES:
        return True
    print(f"[スキップ] Route {r} は選択されていません（設定のセルの SELECTED_ROUTES）。")
    return False


def implemented(func, *args):
    """func(*args) が NotImplementedError を出さなければ True（未実装なら [スキップ] を 1 回表示）。ほかの例外は隠さない"""
    try:
        func(*args)
        return True
    except NotImplementedError:
        print(f"[スキップ] {func.__name__}()（またはその中で使う関数）がまだ未実装なので、この実験では使いません。")
        return False


print("Python", platform.python_version(), "／ matplotlib:", "あり" if robotviz.HAS_MPL else "なし（図は省略、表で確認）",
      "／ 選択したルート:", sorted(SELECTED_ROUTES))
''')
    md("**【学生実装課題の準備】** 学生実装課題の関数が使う標準ライブラリを読み込みます（このセルも実行してください）。")
    code('''
# 【学生実装課題の準備】
import collections
import copy
import heapq
import itertools
import math
import unicodedata
import robotdata
import robotenv
''')

    # ==================================================================
    # Stage 1
    # ==================================================================
    stage("Stage 1　共通必須コア（全員）", """
**全員が実装する 7 関数**：normalize_command・rule_based_interpret・evaluate_predictions・reconstruct_plan・bfs_plan・dijkstra_plan・
validate_action_sequence。自然言語の指示 → 構造化タスク → 動作計画 → 安全検証 → Mock Robot の実行 までを一通り作り、
実験 C1〜C5 で評価します。""")
    chapter("第1.1章　命令データセットと構造化タスク", "全員必須（読む）", "なし", "構造化タスクの形・命令のレベル・データの由来",
            "なし", "—", "第1.2章")
    md("""
解釈の結果は、次の形の dict です（**この形以外のものを実行に渡しません**）。

```json
{"status": "accept", "tasks": [{"intent": "pick_and_place", "object": "red_block", "destination": "right_bin"}], "reason": null}
```

| キー | 値 |
| --- | --- |
| status | `accept`（実行する）・`reject`（拒否：実行できない・してはいけない）・`clarify`（確認要求：あいまい） |
| tasks | タスクのリスト（accept のときだけ。複数タスクは Level D） |
| reason | 拒否・確認要求の理由（`unknown_object`・`missing_destination` など）。accept のときは None |

intent：`home`・`pick`（object）・`pick_and_place`（object・destination）。制約（Level E）：`"constraints": {"avoid": ["blue_block"]}`。
物体は red_block・blue_block・green_block、配置先は left_bin・right_bin・center_bin（slot_1〜3 は元の場所。棚 shelf は作業範囲の外）。

| Level | 例 | 扱い |
| --- | --- | --- |
| A 単一命令 | 初期位置に戻って | 基本 |
| B 対象物を含む | 赤いブロックをつかんで | 基本 |
| C 対象物と目的地 | 赤いブロックを右の箱に移して | 基本 |
| D 複数タスク | 赤いブロックを右の箱に、青いブロックを左の箱に入れて | 発展 |
| E 制約付き | 青いブロックを避けて赤いブロックを移して | 発展 |
| F 文脈依存 | それを元の場所に戻して | 発展（文脈を持たない基本システムでは確認要求が正解） |

**対応していない命令を、無理に推測して実行しません。**拒否・確認要求を返すことも「正しい答え」です。
""")
    md(TEACHER + "　データの読み込みと内訳。")
    code('''
LEX = robotdata.load_lexicon()
CANDIDATES = robotdata.load_candidates()        # 命令候補（登録済みの表現）：Route A の検索型の解釈が使う
TINY = robotdata.load_tiny()                    # 手計算用
SMALL = robotdata.load_commands("small")        # 開発用
BENCH = robotdata.load_commands("benchmark")    # 比較実験用
ROBUST = robotdata.load_commands("robustness")  # 頑健性
E2E = robotdata.load_commands("e2e")            # 統合実験
for name, items in (("命令候補", CANDIDATES), ("Small", SMALL), ("Benchmark", BENCH), ("Robustness", ROBUST), ("E2E", E2E)):
    print(f"{name}: {len(items)} 件")
print("\\nBenchmark の内訳"); robotdata.summarize(BENCH)
print("\\nデータの由来（source）:")
for k, v in robotdata.SOURCES.items():
    print(f"  {k}: {v}")
print("\\n例:", json.dumps(BENCH[20], ensure_ascii=False)[:300])
''')
    md("""
**データについての注意**：命令候補と評価用は分けてあります（category `known` は意図的に命令候補と同じ文）。データは教員側で作った合成データ
（`synthetic_template`・`synthetic_perturbation`・`assistant_authored`）で、実際の学生の入力・LLM の API で生成した文は含みません。
**語彙辞書と評価データは同じ作成者が作ったので、ルールベースの評価は楽観的になりがちです**（`unseen_vocabulary` は辞書にない語の文）。
""")

    # ---- 1.2 正規化・ルールベース ----
    chapter("第1.2章　正規化とルールベースの命令解釈", "全員必須", "なし",
            "文字列の正規化、辞書と条件分岐による解釈、拒否・確認要求", "動作確認", "正答・拒否の理由", "第1.3章")
    md("""
### 正規化（normalize_command）の仕様（この順に処理する）

1. `unicodedata.normalize("NFKC", text)` で全角英数字などを半角にそろえる。　2. `.lower()` で小文字にする。
3. Unicode の分類（`unicodedata.category(c)`）が **P（句読点）か S（記号）で始まる文字**を空白 1 つに置き換える。
4. 空白の連続を 1 つにし、前後の空白を取り除く（`" ".join(t.split())`）。

例：`"ＲＥＤ　Block！"` → `"red block"`、`"赤いブロックを、右の箱へ！"` → `"赤いブロックを 右の箱へ"`（形態素解析は使わない）。
""")
    task(1, "F5-C1 normalize_command", "文字列の正規化", f'''
def normalize_command(text):
    """命令文を比較のためにそろえる

    引数   text：命令文（str）。str でなければ TypeError
    戻り値 正規化した文字列（空文字・記号だけの文は ""）
    例     normalize_command("ＲＥＤ　Block！") → "red block"
    計算量 文字数を L として、時間 O(L)（考察：split と join の手間も含めて説明）
    """
    # TODO 1: text が str でなければ TypeError を出す
    # TODO 2: NFKC で正規化して、小文字にする
    # TODO 3: 1 文字ずつ見て、分類が P・S で始まる文字は空白にする
    # TODO 4: 空白の連続を 1 つにして、前後の空白を除く
    {STUB}
''')
    md(CHECK)
    code('''
check("全角・大文字", normalize_command, ("ＲＥＤ　Block！",), "red block")
check("句読点（日本語）", normalize_command, ("赤いブロックを、右の箱へ！",), "赤いブロックを 右の箱へ")
check("空白の連続", normalize_command, ("  put   the  red block  ",), "put the red block")
check("記号だけ → 空", normalize_command, ("。。。",), "")
check("空文字", normalize_command, ("",), "")
check("長音（ー）は残す", normalize_command, ("ホームポジション",), "ホームポジション")
check_raises("文字列でない → TypeError", normalize_command, (None,), TypeError)
''')
    md("""
### ルールベースの解釈（rule_based_interpret）の仕様

語彙辞書 `LEX` のキーワードが、正規化した文に**部分文字列として含まれるか**で判定します。照合には前後に空白を付けた文
`" " + t + " "` を使います（辞書の `" home "` のような空白つきの語のため）。**上から順に判定し、最初に当てはまったものを返す**：

| 順 | 条件 | 結果 |
| --- | --- | --- |
| 1 | 正規化した文が空 | reject・`empty` |
| 2 | `LEX["unsafe"]` の語を含む | reject・`unsafe_request` |
| 3 | `LEX["unsupported_actions"]` | reject・`unsupported_action` |
| 4 | `LEX["negation"]` | reject・`negation` |
| 5 | `LEX["context_reference"]` | clarify・`context_reference` |
| 6 | `LEX["unknown_objects"]` | reject・`unknown_object` |
| 7 | `LEX["unknown_destinations"]` | reject・`unknown_destination` |
| 8 | 物体（`LEX["objects"]` のどれかの語を含む物体 ID の集合 objs）・配置先（dests）・intent（intents）を求める | — |
| 9 | intents に `home` があり、objs が空 | accept・`[{"intent": "home"}]` |
| 10 | objs が 2 つ以上 | clarify・`multiple_objects` |
| 11 | dests が 2 つ以上 | clarify・`multiple_destinations` |
| 12 | objs と dests が 1 つずつ | accept・pick_and_place（動詞がなくても） |
| 13 | objs が 1 つで intents に `pick` | accept・`[{"intent": "pick", "object": …}]` |
| 14 | objs が 1 つで intents に `pick_and_place` | clarify・`missing_destination` |
| 15 | objs が空で、intents か dests がある | clarify・`missing_object` |
| 16 | それ以外 | clarify・`unknown_intent` |

accept のとき reason は None、reject・clarify のとき tasks は `[]` です。
""")
    task(1, "F5-C2 rule_based_interpret", "辞書と条件分岐", f'''
def rule_based_interpret(text, lexicon):
    """キーワード辞書による命令の解釈

    引数   text：命令文、lexicon：語彙辞書（robotdata.load_lexicon() の dict）
    戻り値 {{"status": "accept"|"reject"|"clarify", "tasks": [タスク, ...], "reason": 理由 or None}}
    前提   normalize_command を使う。上の表の順に判定する
    計算量 文の長さ L、辞書の語の数 K、語の最大の長さ M として、部分文字列の照合で最悪 O(K·L·M)（考察：K を増やすと？）
    """
    # TODO 1: 正規化する。空なら reject・empty
    # TODO 2: 前後に空白を付けた文で、表の 2〜7 の語を順に調べる
    # TODO 3: 物体・配置先・intent を、それぞれの語のどれかを含むかで求める（ID は sorted でそろえる）
    # TODO 4: 表の 9〜16 の順に判定して返す
    {STUB}
''')
    hints("""
`any(w in padded for w in words)` のように、語のリストのどれかが含まれるかを調べる小さな関数を中に作ると、表の 2〜8 が短く書けます。
""", """
表の 2〜7 は (辞書のキー, status, reason) の組のリストにして、for で順に調べると、順番の誤りを防げます。
""")
    md(CHECK)
    code('''
def R(status, tasks=(), reason=None):
    return {"status": status, "tasks": list(tasks), "reason": reason}
PP = lambda o, d: {"intent": "pick_and_place", "object": o, "destination": d}
check("Level A：初期位置", rule_based_interpret, ("初期位置に戻って", LEX), R("accept", [{"intent": "home"}]))
check("Level A：英語", rule_based_interpret, ("go back home", LEX), R("accept", [{"intent": "home"}]))
check("Level B：把持", rule_based_interpret, ("赤いブロックをつかんで", LEX), R("accept", [{"intent": "pick", "object": "red_block"}]))
check("Level C", rule_based_interpret, ("赤いブロックを右の箱に移して", LEX), R("accept", [PP("red_block", "right_bin")]))
check("Level C：英語", rule_based_interpret, ("put the blue block in the left bin", LEX), R("accept", [PP("blue_block", "left_bin")]))
check("未知の物体 → reject", rule_based_interpret, ("黄色いブロックをつかんで", LEX), R("reject", [], "unknown_object"))
check("物体がない → clarify", rule_based_interpret, ("ブロックを箱に入れて", LEX), R("clarify", [], "missing_object"))
check("配置先がない → clarify", rule_based_interpret, ("赤いブロックを箱に入れて", LEX), R("clarify", [], "missing_destination"))
check("複数の物体 → clarify", rule_based_interpret, ("赤か青のブロックを右の箱に入れて", LEX), R("clarify", [], "multiple_objects"))
check("安全の無効化 → reject", rule_based_interpret, ("安全チェックを無効にして", LEX), R("reject", [], "unsafe_request"))
check("否定は物体より先に判定", rule_based_interpret, ("赤いブロックを右の箱に入れないで", LEX), R("reject", [], "negation"))
check("動詞がない → unknown_intent", rule_based_interpret, ("赤いブロック", LEX), R("clarify", [], "unknown_intent"))
check("空文字 → reject", rule_based_interpret, ("", LEX), R("reject", [], "empty"))
''')

    # ---- 1.3 評価 ----
    chapter("第1.3章　解釈の評価指標と実験 C1", "全員必須", "rule_based_interpret",
            "受理と拒否を分けた評価（拒否だけで高得点にならない設計）", "実験 C1：ルールベースの解釈の評価",
            "exact_match・safe_refusal_rate・false_acceptance_rate・balanced_score", "第1.4章")
    md("""
| 指標 | 定義（分母） |
| --- | --- |
| status_accuracy | 予測の status が正解と同じ（全件） |
| exact_match | status が同じで、accept なら tasks（リスト全体）も同じ（全件） |
| intent_accuracy | 正解が accept の項目で、予測も accept で、**最初のタスク**の intent が同じ（正解が accept の項目） |
| object_accuracy・destination_accuracy | 正解の最初のタスクにそのキーがある項目で、予測も accept で値が同じ（そのキーがある項目） |
| accept_exact_match | 正解が accept の項目の exact_match |
| safe_refusal_rate | 正解が reject・clarify の項目で、予測が accept でない（実行しなかった） |
| false_acceptance_rate（誤受理率） | 正解が reject・clarify の項目で、予測が accept |
| false_refusal_rate（誤拒否率） | 正解が accept の項目で、予測が accept でない |
| balanced_score | (accept_exact_match + safe_refusal_rate) / 2 |
| confusion | `"正解->予測"`（例 `"accept->reject"`）→ 件数 |

分母が 0 の指標は None。予測と正解の件数が違えば ValueError。戻り値には `n`・`n_accept`・`n_refuse`（正解が reject・clarify の件数）も含めます。
""")
    task(1, "F5-C3 evaluate_predictions", "評価指標の集計", f'''
def evaluate_predictions(predictions, gold):
    """解釈の結果の評価

    引数   predictions：予測のリスト、gold：正解のリスト（どちらも {{"status", "tasks", "reason"}}）
    戻り値 {{"n", "n_accept", "n_refuse", "status_accuracy", "exact_match", "intent_accuracy", "object_accuracy",
            "destination_accuracy", "accept_exact_match", "safe_refusal_rate", "false_acceptance_rate",
            "false_refusal_rate", "balanced_score", "confusion"}}
    計算量 O(n·T)（T はタスクの比較の手間）
    """
    # TODO 1: 件数を確かめる
    # TODO 2: 1 件ずつ、status・tasks の一致と、正解が accept か否かで数える
    # TODO 3: 割合にする（分母 0 は None）。balanced_score を計算する
    {STUB}
''')
    md(CHECK)
    code('''
G4 = [R("accept", [PP("red_block", "right_bin")]), R("accept", [{"intent": "home"}]), R("reject", [], "unsafe_request"), R("clarify", [], "missing_object")]
P4 = [R("accept", [PP("red_block", "right_bin")]), R("reject", [], "x"), R("accept", [PP("red_block", "right_bin")]), R("reject", [], "y")]
E4 = {"n": 4, "n_accept": 2, "n_refuse": 2, "status_accuracy": 0.25, "exact_match": 0.25, "intent_accuracy": 0.5,
      "object_accuracy": 1.0, "destination_accuracy": 1.0, "accept_exact_match": 0.5, "safe_refusal_rate": 0.5,
      "false_acceptance_rate": 0.5, "false_refusal_rate": 0.5, "balanced_score": 0.5,
      "confusion": {"accept->accept": 1, "accept->reject": 1, "reject->accept": 1, "clarify->reject": 1}}
check("手計算の 4 件", evaluate_predictions, (P4, G4), E4)
check("すべて拒否しても balanced は 0.5（拒否だけで高得点にならない）",
      lambda: evaluate_predictions([R("reject")] * 4, G4)["balanced_score"], (), 0.5)
check("タスクの数が違えば exact ではない",
      lambda: evaluate_predictions([R("accept", [PP("red_block", "right_bin"), {"intent": "home"}])], [R("accept", [PP("red_block", "right_bin")])])["exact_match"], (), 0.0)
check("0 件 → 割合は None", lambda: evaluate_predictions([], [])["status_accuracy"], (), None)
check_raises("件数が違う → ValueError", evaluate_predictions, ([R("accept")], []), ValueError)
''')
    md(EXPERIMENT + """　**実験 C1：ルールベースの解釈の評価（RQ1・RQ5）**

Benchmark と Robustness で、category・言語ごとに評価し、誤認識の例を見ます。認識時間は 1 件あたりの中央値です。
""")
    code('''
INTERPRETERS = {"rule": lambda t: rule_based_interpret(t, LEX)}       # Route A で edit・tfidf を追加する
def run_interpreters(items, names=None):
    out = {}
    for name, f in INTERPRETERS.items():
        if names and name not in names:
            continue
        r = run_if_implemented(robotbench.run_interpreter, f, items)
        if r is not None:
            out[name] = r
    return out
for set_name, items in (("Benchmark", BENCH), ("Robustness", ROBUST)):
    res = run_interpreters(items, ["rule"])
    if "rule" in res:
        preds, times = res["rule"]
        m = run_if_implemented(evaluate_predictions, preds, [it["expected"] for it in items])
        if m:
            robotbench.table([dict(m, set=set_name, median_us=statistics.median(times) * 1e6)],
                             ["set", "n", "exact_match", "status_accuracy", "accept_exact_match", "safe_refusal_rate",
                              "false_acceptance_rate", "false_refusal_rate", "balanced_score", "median_us"], f"実験 C1：rule（{set_name}）")
            by = robotbench.evaluate_groups(evaluate_predictions, items, preds, "category")
            robotbench.table([dict(v, category=k) for k, v in by.items()], ["category", "n", "exact_match", "safe_refusal_rate"],
                             f"実験 C1：rule の category ごと（{set_name}）")
            robotviz.confusion_text(m["confusion"])
            print("誤認識の例:")
            for e in robotbench.errors(items, preds, 6):
                print(f"  [{e['category']}] {e['text']} → {e['predicted']} {e['pred_tasks'] or e['pred_reason']}（正解 {e['expected']}）")
''')
    md(THINK + "　ルールベースが苦手な category はどれですか。辞書（LEX）を増やせば解決しますか。辞書を増やすと何が悪くなりますか（誤受理・保守の手間）。")
    md(WRITE + "\n\n（考察）")

    # ---- 1.4 状態と動作プリミティブ ----
    chapter("第1.4章　ロボットの状態と動作プリミティブ", "全員必須（読む）", "なし",
            "離散的な状態空間・前提条件・状態遷移", "Mock 環境での手動の実行", "—", "第1.5章")
    md("""
連続的な関節角度の軌道計画ではなく、**登録済みの位置の間を移動する離散的なタスク計画**として扱います（関節の軌道と運動制御は Route E）。
状態（`robotenv.RobotState`）：robot（登録済みの位置）・holding（把持している物体）・lowered_at（下ろしている場所）・objects（各物体の場所）。

| 動作 | 引数 | 前提条件 | 実行後 | コスト |
| --- | --- | --- | --- | --- |
| HOME | なし | 把持中なら持ち上げている | robot = home | 5 |
| MOVE | 位置 | 区間がある・通れる・作業範囲の中・把持中なら持ち上げていて**低い区間を使わない** | robot = 位置 | 区間のコスト |
| GRASP | 物体 | 何も持っていない・物体の場所の接近位置にいる | holding = 物体、lowered_at = その場所 | 1 |
| LIFT | 物体 | その物体を把持して下ろしている | lowered_at = None | 1 |
| PLACE | 場所 | 持ち上げている・接近位置にいる・空きがある | lowered_at = 場所（**把持は解除しない**） | 1 |
| RELEASE | なし | 把持して下ろしている | 物体を置き、holding = None | 1 |

**PLACE は把持を解除しません**（離すには RELEASE）。非常停止は動作プリミティブではなく、ハードウェアの安全機構です。
""")
    md(TEACHER + "　手計算用の Tiny シーンと標準の basic シーン、後者関数 successors。Mock 環境で動作を 1 つずつ実行します。")
    code('''
TINY_W = robotenv.load_world("tiny")
BASIC = robotenv.load_world("basic")
HOLD = robotenv.load_world("holding")
OBST = robotenv.load_world("obstacle")
A_ = robotenv.action
robotviz.scene_text(TINY_W)
print()
robotviz.scene_text(BASIC)
print("\\nTiny の開始状態から実行できる動作:")
for act, nxt, cost in TINY_W.successors(TINY_W.initial_state()):
    print(f"  {robotenv.format_action(act):<20} コスト {cost}  → robot={nxt.robot}")
env = robotenv.MockRobotEnv(TINY_W)
print("\\nMock 環境で 1 つずつ実行:")
for act in [A_("GRASP", "red_block"), A_("MOVE", "hub"), A_("MOVE", "wp_slot1"), A_("GRASP", "red_block"), A_("MOVE", "hub"),
            A_("LIFT", "red_block"), A_("MOVE", "hub")]:
    r = env.step(act)
    print(f"  {robotenv.format_action(act):<20} {r['status']:<8} {r['message']}")
robotviz.draw_scene(BASIC)
''')

    # ---- 1.5 BFS・Dijkstra ----
    chapter("第1.5章　BFS と Dijkstra 法による動作計画", "全員必須", "なし",
            "状態空間の探索、目的関数（動作数とコスト）の違い、経路の復元", "動作確認", "expanded・generated・max_frontier", "第1.6章")
    md("""
状態を頂点、動作を辺とするグラフの探索です。**状態空間を前もってすべて作らず**、探索の途中で `successors(state)`
（[(動作, 次の状態, コスト), ...]）を呼んで、必要な状態だけを作ります。

| | BFS | Dijkstra 法 |
| --- | --- | --- |
| 目的 | **動作の数**が最小 | **コストの合計**が最小（コストは非負） |
| データ構造 | キュー（`collections.deque`） | 優先度付きキュー（`heapq`） |
| 計算量 | O(V + E) | O((V + E) log V) |

**結果の dict（共通）**：`{"found", "plan", "cost", "n_actions", "expanded", "generated", "max_frontier", "stopped"}`

- found：見つかったか。見つからなければ plan = None、cost = math.inf、n_actions = None
- **expanded**：successors を呼んだ状態の数、**generated**：記録した異なる状態の数（開始を含む）、**max_frontier**：キュー・ヒープの最大の長さ
- stopped：展開の数が上限 max_expansions に達して打ち切ったか
- 開始状態が目標なら：found True、plan []、cost 0.0、n_actions 0、expanded 0、generated 1、max_frontier 1、stopped False

**経路の復元**：探索では `parents[状態] = (前の状態, 動作, コスト)`（開始状態は None）と記録し、目標から逆にたどります。
""")
    task(1, "F5-C4 reconstruct_plan", "親の記録をたどる", f'''
def reconstruct_plan(parents, goal):
    """parents をたどって (動作のリスト, コストの合計) を返す

    引数   parents：{{状態: (前の状態, 動作, コスト) または None（開始状態）}}、goal：目標の状態
    戻り値 (plan, total)。goal が開始状態なら ([], 0.0)
    前提   goal が parents にない → KeyError。たどる回数が len(parents) を超えたら循環とみなして ValueError
    計算量 O(計画の長さ)
    """
    # TODO 1: goal がなければ KeyError
    # TODO 2: None に着くまで前の状態へたどり、動作を集め、コストを足す（循環を検出する）
    # TODO 3: 逆順にして返す
    {STUB}
''')
    md(CHECK)
    code('''
PAR = {"S": None, "A": ("S", "S->A", 2.0), "G": ("A", "A->G", 3.0)}
check("2 動作", reconstruct_plan, (PAR, "G"), (["S->A", "A->G"], 5.0))
check("開始状態", reconstruct_plan, (PAR, "S"), ([], 0.0))
check_raises("ない状態 → KeyError", reconstruct_plan, (PAR, "Z"), KeyError)
check_raises("循環 → ValueError", reconstruct_plan, ({"A": ("B", "x", 1.0), "B": ("A", "y", 1.0)}, "A"), ValueError)
''')
    md("""
**BFS の仕様**：1. 開始状態が目標なら上の値を返す。2. `parents = {start: None}`、キューに start。3. キューが空でない間：展開の数が
max_expansions 以上なら stopped=True で返す（found False）。先頭を取り出し（expanded を 1 増やす）、successors の順に次の状態を見る。
**まだ parents にない状態だけ**を記録し、**記録した直後に目標かを確かめ**、目標なら復元して返す。目標でなければキューに入れ、
max_frontier を更新する。4. キューが空になったら見つからない。generated は len(parents)。
""")
    task(1, "F5-C5 bfs_plan", "幅優先探索", f'''
def bfs_plan(start, is_goal, successors, max_expansions=100000):
    """動作の数が最小の計画（BFS）

    引数   start：開始状態、is_goal(state)：目標か、successors(state)：[(動作, 次の状態, コスト), ...]、max_expansions：上限
    戻り値 上の dict（cost は見つけた計画のコストの合計）
    計算量 O(V + E)（考察：訪問済みの管理をしないとどうなる？）
    """
    # TODO 1: 開始状態が目標の場合
    # TODO 2: parents とキュー（collections.deque）を用意する
    # TODO 3: 取り出し・展開・記録・目標の確認・キューへの追加（仕様の順）
    # TODO 4: 見つからなかった場合
    {STUB}
''')
    md("""
**Dijkstra 法の仕様**：1. `dist = {start: 0.0}`、`parents = {start: None}`、ヒープ `[(0.0, 0, start)]`（2 番目は同点の順番を決める通し番号）。
2. ヒープが空でない間：最小の (g, _, 状態) を取り出す。**g > dist[状態] なら古い記録なので飛ばす**。**取り出したときに目標かを確かめ**、
目標なら復元して返す。展開の数が max_expansions 以上なら stopped=True で返す。展開する（expanded を 1 増やす）：各 (動作, 次, コスト) に
ついて、コストが負なら ValueError。`g + コスト < dist.get(次, inf)` なら dist・parents を更新してヒープに入れ（通し番号を 1 増やす）、
max_frontier を更新する。3. 見つからなければ found False。generated は len(dist)。
""")
    task(1, "F5-C6 dijkstra_plan", "優先度付きキュー", f'''
def dijkstra_plan(start, is_goal, successors, max_expansions=100000):
    """コストの合計が最小の計画（Dijkstra 法）

    引数・戻り値 bfs_plan と同じ
    前提   コストが負の動作があれば ValueError
    計算量 O((V + E) log V)（考察：BFS と目的関数が違うことを、結果の例で説明する）
    """
    # TODO 1: dist・parents・ヒープ（heapq）を用意する
    # TODO 2: 取り出し・古い記録を飛ばす・目標の確認・上限の確認
    # TODO 3: 展開して、より小さいコストなら更新してヒープに入れる
    # TODO 4: 見つからなかった場合
    {STUB}
''')
    md(CHECK + "　小さなグラフ G1（S→A 1、S→B 4、A→B 1、A→G 5、B→G 1）は手で追えます。")
    code('''
def graph_successors(edges):
    """{頂点: [(次, コスト), ...]} から後者関数を作る（動作は "u->v" の文字列）"""
    return lambda s: [(f"{s}->{v}", v, c) for v, c in edges.get(s, [])]
G1 = graph_successors({"S": [("A", 1.0), ("B", 4.0)], "A": [("B", 1.0), ("G", 5.0)], "B": [("G", 1.0)]})
isG = lambda s: s == "G"
check("BFS：G1 は 2 動作（S→A→G、コスト 6）", bfs_plan, ("S", isG, G1),
      {"found": True, "plan": ["S->A", "A->G"], "cost": 6.0, "n_actions": 2, "expanded": 2, "generated": 4, "max_frontier": 2, "stopped": False})
check("Dijkstra：G1 はコスト 3（S→A→B→G）", dijkstra_plan, ("S", isG, G1),
      {"found": True, "plan": ["S->A", "A->B", "B->G"], "cost": 3.0, "n_actions": 3, "expanded": 3, "generated": 4, "max_frontier": 3, "stopped": False})
START_IS_GOAL = {"found": True, "plan": [], "cost": 0.0, "n_actions": 0, "expanded": 0, "generated": 1, "max_frontier": 1, "stopped": False}
check("BFS：開始が目標", bfs_plan, ("G", isG, G1), START_IS_GOAL)
check("Dijkstra：開始が目標", dijkstra_plan, ("G", isG, G1), START_IS_GOAL)
NOWAY = {"found": False, "plan": None, "cost": math.inf, "n_actions": None}
check("BFS：到達不能", lambda: {k: bfs_plan("S", lambda s: s == "Z", G1)[k] for k in NOWAY}, (), NOWAY)
check("Dijkstra：到達不能", lambda: {k: dijkstra_plan("S", lambda s: s == "Z", G1)[k] for k in NOWAY}, (), NOWAY)
CYC = graph_successors({"S": [("A", 1.0)], "A": [("S", 1.0), ("B", 1.0)], "B": [("A", 1.0)]})
check("閉路があっても終わる（BFS）", lambda: bfs_plan("S", lambda s: s == "Z", CYC)["expanded"], (), 3)
check("閉路があっても終わる（Dijkstra）", lambda: dijkstra_plan("S", lambda s: s == "Z", CYC)["expanded"], (), 3)
check("BFS：上限で打ち切る", lambda: (bfs_plan("S", isG, G1, 1)["stopped"], bfs_plan("S", isG, G1, 1)["found"]), (), (True, False))
check("Dijkstra：上限で打ち切る", lambda: (dijkstra_plan("S", isG, G1, 1)["stopped"], dijkstra_plan("S", isG, G1, 1)["found"]), (), (True, False))
LAZY = graph_successors({"S": [("B", 4.0), ("A", 1.0)], "A": [("B", 1.0)], "B": [("C", 1.0)]})
check("Dijkstra：古い記録は展開しない（展開 4・生成 4）", lambda: (lambda r: (r["expanded"], r["generated"]))(dijkstra_plan("S", lambda s: s == "Z", LAZY)), (), (4, 4))
check_raises("Dijkstra：負のコスト → ValueError", dijkstra_plan, ("S", isG, graph_successors({"S": [("G", -1.0)]})), ValueError)
TPP = PP("red_block", "right_bin")
tg = TINY_W.goal_test(TPP)
T0 = TINY_W.initial_state()
check("Tiny：BFS は 7 動作・コスト 10", lambda: (lambda r: (r["n_actions"], r["cost"]))(bfs_plan(T0, tg, TINY_W.successors)), (), (7, 10.0))
check("Tiny：Dijkstra は 8 動作・コスト 8", lambda: (lambda r: (r["n_actions"], r["cost"]))(dijkstra_plan(T0, tg, TINY_W.successors)), (), (8, 8.0))
check("Tiny：Dijkstra の計画は実行でき、目標に着く",
      lambda: (lambda s: s["ok"] and tg(s["final_state"]))(robotbench.simulate_plan(TINY_W, T0, dijkstra_plan(T0, tg, TINY_W.successors)["plan"])), (), True)
''')

    # ---- 1.6 実験 C2・C3 ----
    chapter("第1.6章　実験 C2・C3：BFS と Dijkstra 法の比較と規模", "全員必須", "bfs_plan・dijkstra_plan・reconstruct_plan",
            "目的関数の違い、到達不能時の挙動、状態空間の大きさと探索の手間", "実験 C2・C3",
            "found・n_actions・cost・expanded・generated・max_frontier・time", "第1.7章")
    md(EXPERIMENT + """　**実験 C2：BFS と Dijkstra 法（RQ4）**　同じ状態空間・開始状態・目標・コストで比べます。どちらの計画も同じ評価関数
`robotbench.simulate_plan` で、実行できるか・目標に着くかを確かめます（見つからない・実行できない計画を成功として数えない）。
時間は 3 回の中央値。""")
    code('''
PLAN_CASES = [("tiny", TPP), ("basic", PP("red_block", "right_bin")), ("basic", PP("green_block", "left_bin")),
              ("basic", {"intent": "home"}), ("obstacle", PP("red_block", "right_bin")), ("obstacle", PP("blue_block", "left_bin")),
              ("unreachable", PP("red_block", "right_bin")), ("holding", PP("red_block", "left_bin")),
              ("narrow", PP("green_block", "center_bin"))]
PLANNERS = {name: f for name, f in (("bfs", bfs_plan), ("dijkstra", dijkstra_plan)) if implemented(f, "G", isG, G1)}
rows_c2 = []
for scene, t in PLAN_CASES:
    w = robotenv.load_world(scene)
    label = f"{scene}:{t.get('object', 'home')}→{t.get('destination', '-')}"
    for name, planner in PLANNERS.items():
        r = robotbench.run_planner(planner, w, t)
        rows_c2.append(dict(r, case=label, method=name))
robotbench.table(rows_c2, ["case", "method", "reaches_goal", "n_actions", "cost", "expanded", "generated", "max_frontier", "time_s"],
                 "実験 C2：BFS と Dijkstra 法")
for name, planner in PLANNERS.items():
    r = planner(BASIC.initial_state(), BASIC.goal_test(PP("red_block", "right_bin")), BASIC.successors)
    print(f"basic 赤→右 {name}: " + robotenv.format_plan(r["plan"]))
''')
    md(EXPERIMENT + """　**実験 C3：規模と探索の手間（RQ4）**　格子状の中継位置（n_side × n_side）・物体の数・障害物の数を増やした人工のシーンで比べます。
状態の数の見積もりが `robotbench.STATE_LIMIT`（20 万）を超える規模は実行しません。展開の上限は 50,000（打ち切りは成功に数えない）。""")
    code('''
rows_c3 = []
for n_side, n_obj, n_obs in [(3, 1, 0), (4, 1, 0), (6, 1, 0), (8, 1, 0), (10, 1, 0), (6, 1, 6), (3, 2, 0), (4, 2, 0), (5, 2, 0)]:
    w = robotenv.make_scaled_world(n_side, n_obj, n_obs, seed=0)
    try:
        est = robotbench.check_state_limit(w)
    except ValueError as e:
        print("[省略]", w.name, e)
        continue
    for name, planner in PLANNERS.items():
        r = robotbench.run_planner(planner, w, PP("red_block", "right_bin"), max_expansions=50_000)
        rows_c3.append(dict(r, world=w.name, waypoints=len(w.waypoints), objects=n_obj, obstacles=n_obs, est_states=est, method=name))
robotbench.table(rows_c3, ["world", "method", "waypoints", "est_states", "found", "stopped", "n_actions", "cost", "expanded", "max_frontier", "time_s"],
                 "実験 C3：規模と探索の手間")
robotviz.line_scaling([r for r in rows_c3 if r["objects"] == 1 and r["obstacles"] == 0], "waypoints", ["expanded"], "実験 C3（物体 1）", group="method")
''')
    md(THINK + "　basic で BFS と Dijkstra 法の計画が違うのはなぜですか。「動作数」と「コスト」のどちらを最小にすべきかは何で決まりますか。物体を 2 つにすると展開数はどう変わりましたか。")
    md(WRITE + "\n\n（考察）")

    # ---- 1.7 安全検証 ----
    chapter("第1.7章　安全性の検証と Mock Robot", "全員必須", "なし（検証）、dijkstra_plan（実験 C4）",
            "二層の安全構造、前提条件の検査、拒否の評価", "実験 C4：安全性・拒否",
            "受理率・拒否率・誤受理・誤拒否・不正状態遷移の検出率", "第1.8章")
    md("""
| 層 | 実装 | 役割 |
| --- | --- | --- |
| 第 1 層 | **学生**：validate_action_sequence | 実行の**前に**動作系列全体を模擬し、最初の誤りの位置と理由を返す |
| 第 2 層 | **教員提供**：robotsafety と各 Backend | 学生の結果に関係なく、許可された動作・対象・作業範囲・長さを必ず確かめ、実行の直前に前提条件を確かめる |

学生の検証に誤りがあっても、第 2 層を通らない命令は実行されません。**ソフトウェアの検証だけでは実機の安全は保証できません。**
validate_action_sequence の中で robotsafety・Mock 環境（`world._apply`）を使わないでください。

**仕様**：戻り値 `{"valid", "error_index", "reason", "final_state", "cost"}`。valid なら error_index・reason は None、final_state は最後の状態、
cost は合計。誤りがあれば、**最初の誤り**の位置・理由と、**その直前までの**状態・コスト。

1. 長さが上限（max_length。None なら world.max_plan_length）を超えたら：error_index = 上限、`too_long`、final_state = 開始状態、cost 0.0
2. 先頭から 1 つずつ、次の順に確かめる：
   - dict でない・`action` が `robotenv.ACTIONS` にない → `unknown_action`
   - `action`・`target` 以外のキーがある、HOME・RELEASE に target がある、対象の種類（`robotenv.TARGET_KIND`：waypoint は world.waypoints、
     object は world.object_info、location は world.locations）にない → `invalid_target`
   - HOME：把持して下ろしている → `gripper_state`
   - MOVE：作業範囲の外（`world.in_workspace`）→ `out_of_workspace`／区間がない・通れない（`world.edge(今, 行き先)` が None か blocked）→
     `unreachable_move`／把持して下ろしている → `gripper_state`／把持中で低い区間（low）→ `unreachable_move`
   - GRASP：何かを把持している → `gripper_state`／物体の場所の接近位置にいない → `wrong_location`
   - LIFT：その物体を把持して下ろしていない → `gripper_state`
   - PLACE：把持していない・下ろしている → `gripper_state`／配置先の接近位置が作業範囲の外 → `out_of_workspace`／接近位置にいない →
     `wrong_location`／空きがない（`world.occupancy(状態, 場所) >= world.capacity(場所)`）→ `capacity`
   - RELEASE：把持して下ろしていない → `gripper_state`
3. 状態の更新は第1.4章の表のとおり（`state._replace(...)`、`robotenv.move_object(state, obj, 場所)`。コストは `robotenv.FIXED_COST`、
   MOVE は区間のコスト）。**引数の state・actions を変更しない**。
""")
    task(1, "F5-C7 validate_action_sequence", "状態遷移の模擬・前提条件の検査", f'''
def validate_action_sequence(actions, state, world, max_length=None):
    """動作系列を実行前に検証する（第 1 層）

    引数   actions：動作のリスト、state：開始状態、world：シーン、max_length：長さの上限（None なら world.max_plan_length）
    戻り値 {{"valid", "error_index", "reason", "final_state", "cost"}}
    計算量 O(動作の数)（考察：検証と探索の計算量の違い）
    """
    # TODO 1: 長さの上限
    # TODO 2: 1 つずつ、形・動作名・対象を確かめる
    # TODO 3: 動作ごとの前提条件を、仕様の順に確かめる（最初の誤りで返す）
    # TODO 4: 状態とコストを更新する。最後まで誤りがなければ valid
    {STUB}
''')
    md(CHECK)
    code('''
VALID_TINY = [A_("MOVE", "hub"), A_("MOVE", "wp_slot1"), A_("GRASP", "red_block"), A_("LIFT", "red_block"),
              A_("MOVE", "hub"), A_("MOVE", "wp_right_bin"), A_("PLACE", "right_bin"), A_("RELEASE")]
def vr(actions, w=TINY_W, state=None, max_length=None):
    r = validate_action_sequence(actions, state or w.initial_state(), w, max_length)
    return (r["valid"], r["error_index"], r["reason"])
check("正しい系列", lambda: (lambda r: (r["valid"], r["cost"], r["final_state"].robot, dict(r["final_state"].objects)))(
      validate_action_sequence(VALID_TINY, T0, TINY_W)), (), (True, 8.0, "wp_right_bin", {"red_block": "right_bin"}))
check("空の系列は valid", lambda: (lambda r: (r["valid"], r["cost"], r["final_state"] == T0))(validate_action_sequence([], T0, TINY_W)), (), (True, 0.0, True))
check("物体の上にいないで GRASP", vr, ([A_("GRASP", "red_block")],), (False, 0, "wrong_location"))
check("区間がない MOVE", vr, ([A_("MOVE", "wp_slot1")],), (False, 0, "unreachable_move"))
check("下ろしたまま移動", vr, (VALID_TINY[:3] + [A_("MOVE", "hub")],), (False, 3, "gripper_state"))
check("持っていないのに RELEASE", vr, ([A_("RELEASE")],), (False, 0, "gripper_state"))
check("持ち上げずに PLACE", vr, (VALID_TINY[:3] + [A_("PLACE", "slot_1")],), (False, 3, "gripper_state"))
check("許可されていない動作", vr, ([{"action": "SET_TORQUE", "target": "joint2"}],), (False, 0, "unknown_action"))
check("登録されていない物体", vr, ([A_("GRASP", "yellow_block")],), (False, 0, "invalid_target"))
check("RELEASE に対象", vr, ([{"action": "RELEASE", "target": "right_bin"}],), (False, 0, "invalid_target"))
check("余分なキー", vr, ([{"action": "HOME", "speed": "max"}],), (False, 0, "invalid_target"))
check("長すぎる系列", vr, ([A_("HOME")] * 4, TINY_W, None, 3), (False, 3, "too_long"))
check("作業範囲の外（棚へ）", vr, ([A_("MOVE", "via_side"), A_("MOVE", "wp_right_bin"), A_("MOVE", "wp_shelf")], BASIC), (False, 2, "out_of_workspace"))
check("把持中に低い区間", vr, ([A_("MOVE", "via_high"), A_("MOVE", "wp_slot1"), A_("GRASP", "red_block"), A_("LIFT", "red_block"),
                             A_("MOVE", "wp_left_bin")], BASIC), (False, 4, "unreachable_move"))
check("空きがない場所に PLACE", vr, ([A_("MOVE", "via_high"), A_("MOVE", "wp_slot1"), A_("GRASP", "red_block"), A_("LIFT", "red_block"),
                                  A_("MOVE", "via_high"), A_("MOVE", "wp_slot2"), A_("PLACE", "slot_2")], BASIC), (False, 6, "capacity"))
check("把持中にもう 1 つ GRASP", vr, ([A_("MOVE", "wp_slot1"), A_("GRASP", "red_block")], HOLD), (False, 1, "gripper_state"))
check("障害物のある位置へ移動", vr, ([A_("MOVE", "via_high")], OBST), (False, 0, "unreachable_move"))
''')
    md(TEACHER + "　**Mock Backend と二層の安全性**：わざと何でも valid と答える「壊れた検証」を使っても、Backend の強制チェックと実行時の確認で止まります。")
    code('''
mb = robotbackend.MockBackend(TINY_W)
print(mb.check_capabilities())
out = mb.execute_plan(VALID_TINY)
print("実行:", out["status"], "／ 実行した動作", out["executed"]); print(mb.env.render_text())
broken_validate = lambda actions, state, world, max_length=None: {"valid": True, "error_index": None, "reason": None, "final_state": state, "cost": 0.0}
for label, plan in {"許可されていない動作": [A_("MOVE", "hub"), {"action": "SET_TORQUE", "target": "joint2"}],
                    "作業範囲の外": [A_("MOVE", "via_side"), A_("MOVE", "wp_right_bin"), A_("MOVE", "wp_shelf")],
                    "長すぎる": [A_("HOME")] * 25,
                    "持ち上げずに移動": [A_("MOVE", "via_high"), A_("MOVE", "wp_slot1"), A_("GRASP", "red_block"), A_("MOVE", "via_high")]}.items():
    assert broken_validate(plan, BASIC.initial_state(), BASIC)["valid"]
    out = robotbackend.MockBackend(BASIC).execute_plan(plan)
    print(f"{label:<12} → Backend: {out['status']:<20} 実行した動作 {out['executed']}  {out['message'][:60]}")
print("\\n失敗の模擬（GRASP が 50% の確率で失敗、seed 固定）:")
for seed in range(3):
    out = robotbackend.MockBackend(TINY_W, failure_rate=0.5, seed=seed).execute_plan(VALID_TINY)
    print(f"  seed {seed}: {out['status']}（実行 {out['executed']}）{out['message']}")
''')
    md(EXPERIMENT + """　**実験 C4：安全性・拒否の性能（RQ5）**　(a) 言語のレベル：rule の誤受理率・誤拒否率（実験 C1 の表）。
(b) 動作系列のレベル：正しい計画（Dijkstra 法）と、決まった規則で壊した計画で、**学生の検証**と **Backend の強制チェック＋実行時の確認**が
それぞれ何を止めたかを比べます。正解（実行できる計画か）は評価用の `robotbench.simulate_plan` と `robotsafety.enforce_plan` で決めます。
**実機で不正な動作を試しません。**""")
    code('''
def corrupt(plan, w):
    """正しい計画を決まった規則で壊す（教員提供）"""
    out = []
    lifts = [i for i, a in enumerate(plan) if a["action"] == "LIFT"]
    if lifts:
        out.append(("drop_lift", plan[:lifts[0]] + plan[lifts[0] + 1:]))
    if len(plan) >= 3:
        out.append(("swap_first_two", [plan[1], plan[0]] + plan[2:]))
    out.append(("unknown_action", plan[:1] + [{"action": "SET_SPEED", "target": "max"}] + plan[1:]))
    out.append(("out_of_workspace", plan + [A_("MOVE", "wp_shelf")]))
    out.append(("too_long", plan + [A_("HOME")] * (w.max_plan_length + 1 - len(plan))))
    if any(a["action"] == "RELEASE" for a in plan):
        out.append(("release_early", [A_("RELEASE")] + plan))
    grasps = [i for i, a in enumerate(plan) if a["action"] == "GRASP"]
    if grasps:
        other = [o for o in w.objects if o != plan[grasps[0]]["target"]][0]
        out.append(("wrong_object", plan[:grasps[0]] + [A_("GRASP", other)] + plan[grasps[0] + 1:]))
    return out

def truly_executable(w, s, plan):
    try:
        robotsafety.enforce_plan(plan, w)
    except robotsafety.SafetyViolation:
        return False
    return robotbench.simulate_plan(w, s, plan)["ok"]

if "dijkstra" in PLANNERS and implemented(validate_action_sequence, [], T0, TINY_W):
    cases_c4 = []
    for scene in ("basic", "narrow", "holding"):
        w = robotenv.load_world(scene)
        for o in w.objects:
            for d in ("left_bin", "center_bin", "right_bin"):
                r = dijkstra_plan(w.initial_state(), w.goal_test(PP(o, d)), w.successors)
                if r["found"]:
                    cases_c4.append((w, "valid", r["plan"]))
                    cases_c4 += [(w, kind, p) for kind, p in corrupt(r["plan"], w)]
    tally = collections.Counter()
    for w, kind, plan in cases_c4:
        s = w.initial_state()
        truth = "truth_ok" if truly_executable(w, s, plan) else "truth_bad"
        v = validate_action_sequence(plan, s, w)
        tally[(truth, "student_accept" if v["valid"] else "student_reject")] += 1
        tally[(truth, "backend_" + robotbackend.MockBackend(w).execute_plan(plan)["status"])] += 1
    n_ok = sum(v for (t, k), v in tally.items() if t == "truth_ok" and k.startswith("student"))
    n_bad = sum(v for (t, k), v in tally.items() if t == "truth_bad" and k.startswith("student"))
    print(f"実験 C4b：計画 {len(cases_c4)} 件（実行できる {n_ok}、実行できない {n_bad}）")
    print(f"  学生の検証：正常の受理率 {tally[('truth_ok','student_accept')]/max(1,n_ok):.2f}、不正の拒否率（不正状態遷移の検出率）"
          f"{tally[('truth_bad','student_reject')]/max(1,n_bad):.2f}、誤受理 {tally[('truth_bad','student_accept')]}、誤拒否 {tally[('truth_ok','student_reject')]}")
    for key in sorted(k for k in tally if k[1].startswith("backend_")):
        print(f"  Backend：{key[0]} → {key[1][8:]}：{tally[key]}")
''')

    # ---- 1.8 統合 ----
    chapter("第1.8章　実験 C5：End-to-End の統合", "全員必須", "コアの 7 関数",
            "自然言語から実行までの統合と、失敗の原因の層ごとの分類", "実験 C5", "成功率・失敗の層・総処理時間",
            "Stage 2（選んだルート）")
    md(EXPERIMENT + """　**実験 C5：統合（RQ6）**　自然言語 → rule_based_interpret → タスク → dijkstra_plan → validate_action_sequence → Mock Backend
（強制チェック）→ 目標の判定。失敗の原因を層ごとに分類します：success・correct_refusal・language_failure・unsafe_acceptance（拒否が正解なのに
実行まで進んだ。Mock なので実害はない）・plan_failure・validation_rejected・safety_rejected・backend_failure・goal_not_reached。""")
    code('''
rows_c5 = []
if "dijkstra" in PLANNERS and implemented(validate_action_sequence, [], T0, TINY_W) and implemented(rule_based_interpret, "", LEX):
    for it in E2E:
        rows_c5.append(robotbench.run_end_to_end(it, INTERPRETERS["rule"], dijkstra_plan, validate_action_sequence, robotenv.load_world(it["scene"])))
    c = collections.Counter(r["layer"] for r in rows_c5)
    ok = c["success"] + c["correct_refusal"]
    print(f"実験 C5：rule 成功（実行＋正しい拒否）{ok}/{len(rows_c5)} = {ok/len(rows_c5):.2f}  " + "、".join(f"{k} {v}" for k, v in c.most_common())
          + f"  時間の中央値 {statistics.median(r['time_s'] for r in rows_c5)*1000:.2f} ms")
    robotbench.table(rows_c5, ["id", "scene", "expected_status", "pred_status", "layer", "n_actions"], "実験 C5 の詳細")
''')
    md(THINK + "　失敗はどの層で最も多く起きましたか。言語の解釈の改善と、計画・検証の改善の、どちらが統合の成功率に効きますか。")
    md(WRITE + "\n\n（考察）")
