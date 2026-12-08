"""統合 Notebook（F3_matching_recommender_starter.ipynb）を生成するスクリプト（教員用マスター）

- **教材の正本はこのスクリプト**。Notebook を直すときは、このスクリプトを直してから再生成する（ipynb を直接編集しない）。
- 学生が編集した Notebook に上書きしないよう、実行結果が残っている場合・生成時の指紋（metadata.f3_generator）と内容が違う場合は上書きを拒否する（--force で強制）。
- A-1 の build_notebook.py の仕組み（md/code/task/hints、セル ID の連番固定、指紋による上書き防止）を F-3 向けに書き直したもの。
- 学生実装課題のセルは「# 【学生実装課題：Level N】F3-…」で始め、関数の定義だけを書く（tests/notebook_tasks.py がこのセルを読み込んでテストする）。
- **このスクリプトに完成解答を書かない**（ヒントは日本語の手順だけ）。学生に配布しない。

使い方（f3-matching-algorithms ディレクトリで）:
    <python> scripts/build_notebook.py [--output x.ipynb] [--force]
必要なライブラリ: nbformat（教員の開発環境のみ）
"""

import argparse
import hashlib
import json
import textwrap
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT = PROJECT_DIR / "F3_matching_recommender_starter.ipynb"
GENERATOR_KEY = "f3_generator"

TEACHER = "**【教員提供コード】** そのまま実行してください。"
CHECK = "**【動作確認】** 上の課題のセルを実行してから、このセルを実行します。未実装のときは「[未実装]」と表示されます。"
PREDICT = "**【予測してから実行】**"
HINT = "**【ヒント】**"
THINK = "**【考察課題】**"
EXPERIMENT = "**【実験】**"
WRITE = "**【記入欄】** このセルをダブルクリックして書きかえます。"
STUB = 'raise NotImplementedError("学生実装課題")'

cells = []


def md(text):
    cells.append(new_markdown_cell(textwrap.dedent(text).strip()))


def code(text):
    cells.append(new_code_cell(textwrap.dedent(text).strip()))


def task(level, task_id, lesson, body):
    """学生実装課題のセル。task_id に「（選択）」が付いていなければ必須"""
    kind = "選択" if "（選択）" in task_id else "必須"
    md(f"**【学生実装課題：Level {level}・{kind}】{task_id}** このセルの TODO を実装して、実行してください。（使う考え方：{lesson}）")
    code(f"# 【学生実装課題：Level {level}】{task_id}\n" + textwrap.dedent(body).strip())


def hints(h1, h2, h3):
    """3 段階のヒント（折りたたみ）。ヒント 3 は日本語の手順で、そのまま Python にはならない書き方にする"""
    md(f"""
    {HINT}（分からないときだけ、順番に開いてください）

    <details><summary>ヒント1：考え方</summary>

    {h1}

    </details>
    <details><summary>ヒント2：使う Python の機能</summary>

    {h2}

    </details>
    <details><summary>ヒント3：処理の手順</summary>

    ```text
    {textwrap.indent(textwrap.dedent(h3).strip(), "    ").lstrip()}
    ```

    </details>
    """)


# ======================================================================
# 表紙・第0章
# ======================================================================
md("""
# F-3：出会いとマッチングのアルゴリズム ― AI・推薦システム・ソーシャルネットワーク
## Matching Algorithms: AI, Recommender Systems and Social Networks

プログラミング演習　チーム開発課題　統合 Starter Notebook

> **最初に読んでください**
> - この Notebook と同じフォルダのファイルだけで課題を進められます。**教科書のサンプルコードは不要です。** インターネット接続・API キー・アカウント登録もいりません。
> - **学生が実装する関数は、すべてこの Notebook の中**（「【学生実装課題】」のセル）にあります。`.py` ファイル（データ・評価・シミュレーション環境）は教員提供で、編集しません。
> - 登場する人物・求人・ネットワークは、公開統計で一部を校正した**架空のデータ（Synthetic data）**です。実在の人物を評価・診断するものではありません。

**このチーム課題への取り組み方**

- 最初からすべてを理解したり、すべての課題を完成させたりする必要はありません。まずは必修（基本）の課題（「必須」「全員必須」の課題）を中心に、できるところから取り組みましょう。発展・選択の課題は、チームの進捗や興味に応じて挑戦してください。
- 「全員必須」「全員」は、どのチームも取り組む共通の範囲という意味です。メンバー一人ひとりがすべてを個別に実装するという意味ではありません。担当したコードを理解し、説明できるようになることを目指しましょう。
- 【動作確認】の `[NG]`・未実装の表示や、unittest の失敗・スキップは、今の進み具合と次に取り組むことを知るための情報です。判定の基準は変わりません。結果は表示どおりに記録しましょう。
- 発表では、発表時点で達成したところまでの成果をまとめてください。すべてが完成している必要はありません。うまくいかなかったこととその原因、AI の使い方の工夫、今後の課題も大切な成果です。
- AI を使うときは、生成されたコードを読み、テストや実験で動作を確かめながら進めましょう。テストの期待値の書き換えや失敗したテストの削除で、成功に見せることはしないでください。
- 関数の仕様、データの扱い、安全・セキュリティ・ライセンスについての「必ず」は、技術上・安全上の要件です。詳しくは `README.md` の「このチーム課題への取り組み方」を見てください。
""")
md("""
# 第0章　マッチングサービスを作ろう

## 0.1 入口の問い

- マッチングアプリは、どのようなアルゴリズムで相手を推薦するのか？ 自分が希望する相手と、実際にマッチングする相手はなぜ違うのか？
- 就職・転職サービスは、求職者の技能と求人の条件をどう対応づけるのか？ 技能を 1 つ身につけると、推薦される求人はどう変わるのか？
- SNS は「知り合いかも？」をどう選ぶのか？ 似た人ばかりを推薦すると、ネットワークはどうなるのか？
- マッチングの**成立数が多い**アルゴリズムは、本当に良いアルゴリズムなのか？ 成立した**後の生活**までシミュレーションすると、評価はどう変わるのか？

## 0.2 この課題で作るもの：Match Engine と 3 つのサービス

```text
Match Engine（共通：特徴量・類似度・Top-K 推薦・希望順位・Greedy・Gale–Shapley・評価）
  ├── Life Match（恋愛・パートナーの一対一マッチング） ── Life Quest（成立後の生活：キャリア・家計・時間・危機への対応）
  ├── Career Match（求職者と求人の多対一マッチング）   ── Career Quest（技能の形成とキャリア）
  └── Social Connect（SNS の多対多のつながり）         ── Network Quest（推薦によるネットワークの成長）
```

推薦（候補を選ぶ）、マッチングの成立（相互の合意）、関係の形成、長期的な結果は**別の段階**です。マッチングの成立数だけをサービスの成功の指標にしません。

## 0.3 Research Questions

| RQ | 問い | 章 |
| --- | --- | --- |
| RQ1 推薦 | 特徴量・類似度・重み・推薦方式で、推薦の順位はどう変わるか | 第2章 |
| RQ2 マッチング | Random・Greedy・Stable matching は、成立率・希望順位・安定性・計算量にどんな違いを生むか | 第3章 |
| RQ3 推薦と相互選択 | 一方的に高く評価されることと、双方が希望することは、どう違うか | 第2・3章 |
| RQ4 応用領域 | 恋愛・人材採用・SNS では、どんな制約・アルゴリズム・評価指標が必要か | 第4章 |
| RQ5 キャリア | 技能形成・所得・雇用の安定・時間の柔軟性は、将来の選択肢にどう影響するか | 第5・8章 |
| RQ6 協力と共同生活 | 仕事・家事・休息などの配分の戦略は、2 人の生活条件にどう影響するか | 第5・7章 |
| RQ7 レジリエンス | 貯蓄・技能・協力・社会的支援は、ストレスイベントの損失と回復にどう影響するか | 第6・7章 |
| RQ8 ネットワーク | 推薦の方式で、ネットワークの密度・多様性・孤立・コミュニティ間の接続はどう変わるか | 第9章 |
| RQ9 長期的な価値 | 成立数を最大にする方式と、長期的な条件を重視する方式では、何が違うか | 第6章（実験 2b） |
| RQ10 多目的 | 利用者・企業・運営者の目的が一致しないとき、どんなトレードオフが生じるか | 第7・10章 |

**特定のアルゴリズムや人生の戦略が「必ず優れている」という結論は、教材では決めていません。** 結論はあなたの実験と考察から導きます。

## 0.4 必須と選択

| 区分 | 内容 | 扱い |
| --- | --- | --- |
| Level 1 共通の推薦・マッチング（第2・3章） | `similarity_score`・`compatibility_score`・`recommend_top_k`・`build_preference_lists`・`greedy_matching`・`stable_matching` | **必須 6** |
| Level 2 Life Quest の基本（第5・6章） | `update_household_budget`・`allocate_household_tasks`・`apply_life_event`・`calculate_resilience` | **必須 4** |
| Level 3 統合（第6・7章） | `simulate_household`・`compare_strategies` | **必須 2** |
| 実験 1〜6（第2〜7章） | 推薦・マッチング・3 つの応用・キャリア・協力・レジリエンス（教員提供のコードが、あなたの関数を使って実行する） | **必須** |
| ルート A：Life（第10章） | `predict_mutual_choice`・`adaptive_cooperation` | 選択 |
| ルート B：Career（第8章） | `calculate_skill_gap`・`recommend_jobs`・`capacity_stable_matching` | 選択 |
| ルート C：Social（第9章） | `common_neighbor_score`・`recommend_connections`・`evaluate_network` | 選択 |
| 共通（第10章） | `pareto_front` | 選択 |
| 独自研究（第11章） | 少なくとも 1 つの発展ルートを選び、仮説・実装・実験・考察 | **必須** |

**必須の関数は 12 個**です。必須の関数だけで実験 1〜6 がすべて実行できます。選択のルートはそれぞれ独立しているので、1 つのルートが未実装でも、ほかのルートの実験は実行できます。

## 0.5 データと倫理

- 適合性のスコアは、**設定された希望条件との適合度**であり、人の価値や能力の評価ではありません。所得・外見・学歴などで人をランキングしません。
- 相互の自由な意思を尊重し、**マッチングしない**という選択を認めます。結婚・同居・子育てを、全員に共通する成功の条件にしません。
- 性別によって職業・家事・育児の役割を固定しません。Group A・B はアルゴリズム上の区分で、性別や性的指向を意味しません。
- 採用では職務と関係のない属性を使いません。SNS の非公開の情報や、学生本人・同級生の個人情報を集めません。
- シミュレーションの結果は、**モデルの仮定**から出たものです。実在の人物の診断や将来の予測には使いません。
- 推薦の偏り・人気の集中・フィルターバブルも研究の対象です。利用者の過度な利用をサービスの成功の指標にしません。

## 0.6 作業の進め方とチーム開発

説明を読む → **予測**する → TODO を実装する → そのセルを実行する → すぐ下の【動作確認】セルを実行する → 実験する → 考察する。
Kernel を再起動したら「すべて実行」。テストは Notebook を保存（Ctrl+S）してから `python -m unittest discover -s tests -v`。

**全員が何らかの形で実装・実験に関わるようにしましょう。** 同じ Notebook を複数人で同時に編集すると Git で衝突しやすいので、担当セルと統合担当者を決め、
小さな変更は main に直接 push してもかまいません。並行して作業するときは、branch を分け、Pull Request で確認してから統合する方法がおすすめです。独自研究の段階では、機能ごとに別の `.py` ファイルや Notebook に分けてかまいません。

| 担当の例（3〜4 人） | 内容 |
| --- | --- |
| A | Match Engine（第2・3章）と実験 1・2 |
| B | Life Quest（第5・6章）と実験 4 |
| C | 戦略の比較（第7章）と実験 5・6 |
| D（4 人の場合） | 選択ルート（第8〜10章）と独自研究の実装 |
""")
md("""
## 0.7 実行環境の確認

| 表示 | 意味 |
| --- | --- |
| `[OK]` | 期待どおり |
| `[NG]` | 結果が仕様と違う、または変えてはいけないデータが変わった |
| `[未実装]` | `NotImplementedError`（まだ TODO のまま） |
| `[スキップ]` | 実験に必要な関数がまだ未実装なので、実験を実行しなかった |
| `[エラー]` | 予期しない例外（実装の誤り）。種類・メッセージ・場所を表示する |
""")
md(TEACHER)
code("""
import importlib.util
import os
import sys
from pathlib import Path

print("Python version:", sys.version)
print("Python executable:", sys.executable)
print("Working directory:", Path.cwd())

# モノレポの親フォルダから開いた場合でも動くように、教材のフォルダに移動する
if not Path("matchdata.py").exists() and Path("f3-matching-algorithms", "matchdata.py").exists():
    os.chdir("f3-matching-algorithms")
    print("→ 教材のフォルダに移動しました:", Path.cwd())
if str(Path.cwd()) not in sys.path:
    sys.path.insert(0, str(Path.cwd()))

if sys.version_info < (3, 10):
    print("[注意] Python 3.10 以上を使ってください（授業の標準は 3.13）。")
missing = [f for f in ["matchdata.py", "matchcheck.py", "matchbench.py", "matchviz.py", "visual_style.py", "lifeenv.py", "careerenv.py",
                       "socialenv.py", "data/tiny/participants_tiny.json"] if not Path(f).exists()]
print("[確認] 教材のファイル:", "そろっています" if not missing else f"見つかりません {missing}")
found = importlib.util.find_spec("matplotlib") is not None
print(f"[確認] matplotlib: {'あり' if found else 'なし（図の代わりに文字で表示します）'}")
""")
md("**【教員提供コード】準備のセル** 教材のモジュールを読み込み、図の日本語フォントを準備します。Kernel を再起動したら、まずこのセルと上のセルを実行します。"
   "Google Colab で日本語フォントがないときだけ、OS のパッケージ（IPAex ゴシック、IPA フォントライセンス v1.0）をインストールします（インターネット接続を使い、数十秒かかることがあります。入れたくない場合は `install=False` にします）。インストールできなくても課題はそのまま進められます（図の文字が英語になります）。")
code("""
import careerenv
import lifeenv
import matchbench
import matchcheck
import matchdata
import matchviz
import socialenv
from matchcheck import check, check_raises, check_state, run_if_implemented

FONT = matchviz.setup_japanese_font(install="colab")   # 図の日本語フォント（Colab の外ではインストールしない）
print("準備ができました。図の日本語表示:", "あり" if matchviz.label("あ", "") else "なし（英語で表示します）")
""")
md("**【学生実装課題の準備】** 学生実装課題で使ってよいモジュールを読み込みます（このセルは編集しません）。")
code("""
# 【学生実装課題の準備】
import collections
import copy
import math
import statistics

import lifeenv
import matchbench
""")

# ======================================================================
# 第1章
# ======================================================================
md("""
# 第1章　実社会データを読み解く

この教材のデータは 4 種類です。**どの数値が実測で、どの数値が仮定かを区別する**ことが、この課題の大事な練習です。

| 種類 | 内容 | この教材での例 |
| --- | --- | --- |
| Type A 公開統計 | 政府・研究機関の集計統計（加工して同梱） | 賃金構造基本統計調査（令和7年）、家計調査（2025年）、社会生活基本調査（令和3年）、O*NET 31.0 の技能プロフィール |
| Type B 研究データ | 実際の相互選択・ネットワークの研究データ | **同梱していません**（Speed Dating・SNAP などは利用条件・再配布条件を確認できなかったため。`data/dataset_sources.md`） |
| Type C 校正した Synthetic data | 公開統計の一部の分布を反映した架空のデータ | `matchdata.generate_population`（月収の水準）、`lifeenv`（生活時間・支出） |
| Type D 教育用 Synthetic data | 動作確認・境界条件・比較実験のための架空のデータ | Tiny の 10 人、架空の求人・求職者・SNS のグラフ |

集計統計から分からない**変数どうしの相関や因果関係**（例：技能を学ぶと何円上がるか、価値観と労働時間の関係）は、すべて**教育用の仮定**です（`docs` ではなく `data/README.md` の一覧を見る）。
""")
md(TEACHER)
code("""
print("■ 賃金構造基本統計調査（令和7年、男女計・学歴計、所定内給与額 万円/月、額面）")
matchbench.print_table([{"年齢階級": r["age_group"], "所定内給与額": r["monthly_scheduled_earnings_man_yen"]}
                        for r in matchdata.load_public_table("wage_by_age_2025")][1:9])
print()
print("■ 社会生活基本調査（令和3年、10 歳以上の総数、週全体の 1 日あたり、分）")
tu = {r["activity"]: r["minutes_per_day"] for r in matchdata.load_public_table("time_use_2021")}
matchbench.print_table([{"行動": k, "分/日": tu[k]} for k in ["睡眠", "仕事", "通勤・通学", "家事", "育児", "介護・看護", "休養・くつろぎ", "趣味・娯楽"]])
print()
print("■ Life Quest で使う値（公開統計から計算した値と、教育用の仮定）")
for name in ["SLEEP_H", "CARE_H", "TASK_H_PER_PERSON", "REST_TARGET_H", "LEISURE_TARGET_H", "ESSENTIAL", "DISCRETIONARY", "NET_RATIO"]:
    print(f"  {name:>18} = {getattr(lifeenv, name)}")
""")
md(f"""
{THINK}
- 社会生活基本調査の「仕事 3 時間 28 分」は、働いていない人も含めた 10 歳以上の全員の平均です。働いている人の仕事の時間として使うと、何が問題になるか。
- 賃金の統計は額面の平均です。手取りの割合（NET_RATIO）や、個人による差は、なぜ仮定にするしかないのか。
""")
md(TEACHER + "　Tiny の 10 人（手で確かめられる架空の参加者）と、O*NET の技能プロフィールを見てみます。")
code("""
GROUP_A, GROUP_B = matchdata.load_participants()
for p in GROUP_A + GROUP_B:
    print(p["id"], p["age"], "興味:", p["interests"], "重み:", p["preferences"]["weights"], "min_score:", p["preferences"]["min_score"])
profiles = careerenv.load_onet_profiles()
print("\\nO*NET 31.0 の職業（12）:", ", ".join(v["occupation"] for v in profiles.values()))
sd = profiles["15-1252.00"]
print("Software Developers の技能の水準（重要度 3 以上、上位 5）:",
      sorted(((s, sd["level"][s]) for s in sd["level"] if sd["importance"][s] >= 3), key=lambda x: -x[1])[:5])
""")

# ======================================================================
# 第2章
# ======================================================================
md("""
# 第2章　推薦アルゴリズム（Level 1：必須）

**学修目標**：類似度を定義どおりに計算し、重み付きの適合性と Top-K 推薦を実装して、推薦の順位が何によって変わるかを説明できる。

## 2.1 F3-L1-1　`similarity_score(x, y, method="jaccard")`

| method | 入力 | 定義 | 0 になる場合 |
| --- | --- | --- | --- |
| `"jaccard"` | 集合（リスト可） | 共通の要素数 ÷ どちらかにある要素数 | 両方とも空 |
| `"cosine"` | `{名前: 数}` の辞書（ベクトル） | 内積 ÷（長さ × 長さ）。片方にない名前は 0 とみなす | どちらかがゼロベクトル |
| `"profile"` | `{名前: 0〜1 の数}` | 共通の名前について 1 − \\|差\\| の平均 | 共通の名前がない |

- それ以外の method は `ValueError`。引数を変更しない。値は 0〜1
- 例：`similarity_score({"a", "b"}, {"b", "c"})` → 1/3、`similarity_score({"x": 1, "y": 0}, {"x": 1, "y": 1}, "cosine")` → 0.7071…
""")
task(1, "F3-L1-1", "集合・ベクトル・場合分け", '''
def similarity_score(x, y, method="jaccard"):
    """2 つの特徴量の類似度（0〜1）。method は "jaccard"・"cosine"・"profile" """
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md("""
## 2.2 F3-L1-2　`compatibility_score(p, q, weights=None)`：**p から見た** q の適合性

```text
compatibility(p → q) = w_interest × Jaccard(興味) + w_lifestyle × profile(生活スタイル) + w_values × profile(価値観) + w_age × 年齢の適合
年齢の適合 = q の年齢が p の希望範囲 age_range 内なら 1、範囲から d 歳離れていれば max(0, 1 − d/10)
```

- 重みは p 自身の希望（`p["preferences"]["weights"]`）。`weights` を渡したときは、それを全員に使う（実験用）
- **p → q と q → p は一般に違う値**（評価は対称ではない）。similarity_score を使う
""")
task(1, "F3-L1-2", "重み付きの和・非対称な評価", '''
def compatibility_score(p, q, weights=None):
    """p から見た q の適合性（0〜1）。weights が None なら p 自身の重みを使う"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md("""
## 2.3 F3-L1-3　`recommend_top_k(scores, k, exclude=())`

- 入力：`{候補: スコア}`、件数 k、推薦しない候補（自分・既存の友人・拒否された相手など）
- 出力：`[(候補, スコア), ...]` をスコアの**高い順**に最大 k 件。**同じスコアは候補の ID の昇順**（再現できる tie-breaking）
- k ≤ 0 なら `[]`、k が候補数より大きければ全件。k が整数でなければ `ValueError`。`scores` を変更しない
- 全件をソートする方法（O(N log N)）と、上位 k 件だけを選ぶ方法（`heapq` など）の違いは考察で扱う
""")
task(1, "F3-L1-3", "ソートのキー・除外", '''
def recommend_top_k(scores, k, exclude=()):
    """スコアの高い順（同点は ID の昇順）に、exclude 以外の上位 k 件を [(候補, スコア)] で返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "類似度は「何を 1 とし、何で割るか」を決めることです。割る数が 0 になる場合を先に処理します。適合性は 4 つの類似度に重みをかけて足します。推薦はスコアの高い順に並べて、先頭から k 件を取ります。",
    "`set(x) & set(y)`、`set(x) | set(y)`、`math.sqrt`、`sorted(items, key=lambda cs: (-cs[1], cs[0]))`、スライス `[:k]`。",
    """
    similarity_score：method で場合を分ける。jaccard は共通 ÷ 和集合（和集合が空なら 0）。cosine は内積 ÷ 長さの積（長さが 0 なら 0）。
                      profile は共通の名前ごとの (1 − 差の絶対値) の平均（共通がなければ 0）。それ以外は ValueError
    compatibility_score：重みを決める → 年齢の適合を計算する → 4 つの類似度 × 重み の和を返す
    recommend_top_k：k を確かめる → 除外する候補を除いた (候補, スコア) を作る → スコアの高い順・ID の昇順に並べる → 先頭 k 件
    """)
md(CHECK)
code("""
A1, B1, B5 = GROUP_A[0], GROUP_B[0], GROUP_B[4]
check("Jaccard：{a,b} と {b,c}", similarity_score, ({"a", "b"}, {"b", "c"}), 1 / 3)
check("Jaccard：両方とも空 → 0", similarity_score, (set(), set()), 0.0)
check("cosine：(1,0) と (1,1)", similarity_score, ({"x": 1, "y": 0}, {"x": 1, "y": 1}, "cosine"), 1 / math.sqrt(2))
check("cosine：ゼロベクトル → 0", similarity_score, ({"x": 0}, {"x": 1}, "cosine"), 0.0)
check("cosine：片方にない名前は 0", similarity_score, ({"x": 1}, {"y": 1}, "cosine"), 0.0)
check("profile：共通の項目の 1 − |差| の平均", similarity_score, ({"m": 0.8, "s": 0.5}, {"m": 0.6, "s": 0.5, "t": 1.0}, "profile"), 0.9)
check("profile：共通の項目なし → 0", similarity_score, ({"m": 1.0}, {"s": 1.0}, "profile"), 0.0)
check_raises("知らない method → ValueError", similarity_score, ({"a"}, {"a"}, "euclid"), ValueError)
check("適合性：A1 → B1 は 0.905", compatibility_score, (A1, B1), predicate=lambda v: abs(v - 0.905) < 1e-9)
check("適合性：非対称（A1 → B5 は A1 の重み、B5 → A1 は B5 の重みで評価）", lambda: (round(compatibility_score(A1, B5), 4), round(compatibility_score(B5, A1), 4)), (), (0.4533, 0.5867))
check("適合性：年齢の範囲から 6 歳離れると 0.4（年齢だけの重み）", compatibility_score, (A1, B5, {"interest": 0.0, "lifestyle": 0.0, "values": 0.0, "age": 1.0}), 0.4)
check("適合性：重みを渡すと、その重みを使う（興味だけ）", compatibility_score,
      (A1, B1, {"interest": 1.0, "lifestyle": 0.0, "values": 0.0, "age": 0.0}), 0.75)
check("Top-K：同点は ID 順・除外", recommend_top_k, ({"B1": 0.9, "B2": 0.9, "B3": 0.5, "B4": 0.95}, 2, {"B4"}), [("B1", 0.9), ("B2", 0.9)])
check("Top-K：k が候補数より大きい・k = 0", lambda: (recommend_top_k({"x": 1.0}, 5), recommend_top_k({"x": 1.0}, 0)), (), ([("x", 1.0)], []))
check_raises("Top-K：k が整数でない → ValueError", recommend_top_k, ({"x": 1.0}, 1.5), ValueError)
""")
md(f"""
## 実験 1：推薦のベンチマーク（RQ1・RQ3）

{EXPERIMENT} Tiny の A1 に対する推薦の順位を、**重み**を変えて比べます。さらに Synthetic な 200 人で、重みによって上位 10 件の推薦がどれだけ入れかわるか（上位 10 件の集合の Jaccard 係数）と、全ペアのスコア計算の時間を測ります。
""")
code("""
WEIGHT_SETS = {"本人の重み": None,
               "興味だけ": {"interest": 1.0, "lifestyle": 0.0, "values": 0.0, "age": 0.0},
               "価値観・生活": {"interest": 0.1, "lifestyle": 0.4, "values": 0.5, "age": 0.0}}


def experiment1():
    for name, w in WEIGHT_SETS.items():
        scores = {q["id"]: compatibility_score(GROUP_A[0], q, w) for q in GROUP_B}
        print(f"A1 への推薦（{name}）:", [(c, round(s, 3)) for c, s in recommend_top_k(scores, 3)])
    print("\\n片側だけの評価と相互の評価：A1 → B5 =", round(compatibility_score(GROUP_A[0], GROUP_B[4]), 3),
          "、B5 → A1 =", round(compatibility_score(GROUP_B[4], GROUP_A[0]), 3))
    ga, gb = matchdata.generate_population(200, 200, seed=11)
    rows = []
    for name, w in WEIGHT_SETS.items():
        (tops, seconds) = matchbench.timed(lambda: [frozenset(c for c, _ in recommend_top_k({q["id"]: compatibility_score(p, q, w) for q in gb}, 10))
                                                    for p in ga[:50]], repeat=1)
        rows.append((name, tops, seconds))
    base = rows[0][1]
    table = [{"重み": name, "本人の重みとの重なり（平均 Jaccard）": statistics.mean(similarity_score(a, b) for a, b in zip(base, tops)),
              "50 人 × 200 候補の計算 [秒]": sec} for name, tops, sec in rows]
    matchbench.print_table(table)


run_if_implemented(experiment1)
""")
md(f"""
{THINK}（必須）
- 重みを変えると、推薦の上位はどれくらい入れかわったか。「興味だけ」で推薦すると、どんな相手が上位に来やすいか。
- A1 → B5 と B5 → A1 の評価の差から、「一方的に高く評価されること」と「双方が希望すること」の違いを説明する（RQ3）。
- 全員 × 全候補のスコア計算は、人数 N に対してどう増えるか。上位 k 件だけが必要なとき、全件をソートする必要はあるか。
""")

# ======================================================================
# 第3章
# ======================================================================
md("""
# 第3章　相互選択と安定マッチング（Level 1：必須）

**学修目標**：希望順位のリストを作り、Greedy と Gale–Shapley（受け入れ保留方式）を実装して、成立率・希望順位・Blocking pair・計算量を比べられる。

**用語**（`matchbench` の説明と同じ）：`prefs_a = {a: [受け入れ可能な b を好きな順に]}`。リストにない相手は**受け入れない**（Hard constraint）。
`matching = {a: b}`（成立した組だけ）。**相互に受け入れ可能** = b が a のリストにあり、a も b のリストにある。

## 3.1 F3-L1-4　`build_preference_lists(group_a, group_b, weights=None)`

- 各人について、**受け入れ可能な候補**だけを `compatibility_score` の高い順に並べる（同点は ID の昇順 → `recommend_top_k` を使える）
- 受け入れ可能 = `acceptable_candidates` に含まれる（このキーがなければ相手のグループ全員）**かつ** スコア ≥ 本人の `min_score`
- 出力：`(prefs_a, prefs_b)`。全員がキーとして含まれる（受け入れ可能な相手がいなければ空のリスト）。ID の重複は `ValueError`
- Hard constraint（受け入れない相手）は、**どれだけスコアが高くても**リストに入れない

## 3.2 F3-L1-5　`greedy_matching(prefs_a, prefs_b, order=None)`

- a を順番に（`order`、省略時は ID の昇順）処理し、自分のリストの上から、**まだ相手がいない**かつ**相互に受け入れ可能**な最初の b と成立させる。一度成立した組は変えない
- 出力：`{a: b}`（未成立の人は含めない）

## 3.3 F3-L1-6　`stable_matching(prefs_a, prefs_b)`：Gale–Shapley（a が提案する受け入れ保留方式）

1. 相手のいない a を**キュー**（`collections.deque`）に入れる（ID の昇順）
2. キューから a を取り出し、まだ提案していない相手のうち最も好む b に**提案**する（同じ相手には高々 1 回。提案のたびに回数を 1 増やす）
3. b が a を受け入れない（b のリストに a がない）なら拒否。b が仮の相手を持たなければ**仮に受け入れる**。持っていれば、b が好む方を残し、もう一方を**拒否**する
4. 拒否された a は、まだ提案できる相手がいれば続けて提案する（キューに戻す）
5. キューが空になったら終わり。出力：`(matching, 提案の回数)`

- 停止する理由：各 a は各 b に高々 1 回しか提案しないので、提案は最大 |A| × |B| 回
- 結果は**安定**（Blocking pair が 0）で、提案する側にとって最も良い安定マッチングになる（Gale & Shapley, 1962）
- **数学的な「安定」は、作った時点の希望順位についての性質**です。現実の関係が長続きすることとは別の概念です
""")
task(1, "F3-L1-4", "Hard constraint・並べ替え", '''
def build_preference_lists(group_a, group_b, weights=None):
    """(prefs_a, prefs_b) を返す。各人の受け入れ可能な候補を、適合性の高い順（同点は ID 順）に並べる"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(1, "F3-L1-5", "順番に処理する・相互の確認", '''
def greedy_matching(prefs_a, prefs_b, order=None):
    """a を順番に処理し、空いていて相互に受け入れ可能な最も好む b と成立させる。{a: b} を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(1, "F3-L1-6", "キュー・辞書による順位の比較", '''
def stable_matching(prefs_a, prefs_b):
    """Gale–Shapley（a が提案）。(matching {a: b}, 提案の回数) を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "希望順位は「受け入れ可能な相手だけ」を「スコアの順」に並べたものです。Greedy は先に処理された人から順に決めて二度と変えません。Gale–Shapley は「仮に受け入れる」ので、後からもっと好む提案が来たら入れかえます。",
    "`collections.deque`、`popleft()`、`append()`、受け手の順位の辞書 `{b: {a: 順位}}`、次に提案する位置 `next_index[a]`。",
    """
    build_preference_lists：ID の重複を確かめる → 各人について、受け入れ可能な候補のスコアを辞書にする（min_score 未満は入れない）
                            → 高い順に並べた候補の ID のリストにする（両方のグループについて）
    greedy_matching：使われた b の集合を用意 → 順番に a を見て、リストの上から「未使用で、b のリストにも a がある」最初の b と組にする
    stable_matching：受け手の順位の辞書を作る → 相手のいない a をキューに入れる → キューが空になるまで：
                     a を取り出し、次の候補に提案（回数 +1）→ 受け入れられたら終わり、拒否されたら次の候補へ
                     受け手が今の相手を捨てたら、捨てられた人をキューに戻す
    """)
md(CHECK)
code("""


def tiny_prefs():
    return build_preference_lists(GROUP_A, GROUP_B)


check("希望順位：A1 は B1 が第 1 希望", lambda: tiny_prefs()[0]["A1"][:2], (), ["B1", "B4"])
check("希望順位：A5 は min_score が高く、受け入れ可能な相手がいない", lambda: tiny_prefs()[0]["A5"], (), [])
check("希望順位：全員がキーにある（両側）", lambda: (sorted(tiny_prefs()[0]), sorted(tiny_prefs()[1])), (),
      (["A1", "A2", "A3", "A4", "A5"], ["B1", "B2", "B3", "B4", "B5"]))
check("希望順位：acceptable_candidates にいない相手は入れない（Hard constraint）",
      lambda: build_preference_lists([dict(GROUP_A[0], acceptable_candidates=["B2"])], GROUP_B)[0]["A1"], (), ["B2"])
check_raises("希望順位：ID の重複 → ValueError", build_preference_lists, ([GROUP_A[0], GROUP_A[0]], GROUP_B), ValueError)
check("Greedy：A の ID 順", lambda: greedy_matching(*tiny_prefs()), (), {"A1": "B1", "A2": "B2", "A3": "B3", "A4": "B4"})
check("Greedy：順番を変えると結果が変わる", lambda: greedy_matching(*tiny_prefs(), order=["A3", "A2", "A1", "A4", "A5"])["A3"], (), "B2")
check("Gale–Shapley：Tiny の結果", lambda: stable_matching(*tiny_prefs())[0], (), {"A1": "B1", "A2": "B3", "A3": "B2", "A4": "B4"})
check("Gale–Shapley：Blocking pair が 0", lambda: matchbench.blocking_pairs(stable_matching(*tiny_prefs())[0], *tiny_prefs()), (), [])
check("Gale–Shapley：提案の回数", lambda: stable_matching(*tiny_prefs())[1], (), 5)
check("Gale–Shapley：B が提案すると 9 回", lambda: stable_matching(*reversed(tiny_prefs()))[1], (), 9)
check("Greedy には Blocking pair がある", lambda: matchbench.blocking_pairs(greedy_matching(*tiny_prefs()), *tiny_prefs()), (), [("A3", "B2")])
check("空の入力", lambda: (greedy_matching({}, {}), stable_matching({}, {})), (), ({}, ({}, 0)))
""")
md(f"""
## 実験 2：マッチングのベンチマーク（RQ2・RQ9）

{EXPERIMENT} Synthetic な参加者（片側 N 人）で、Random（教員提供のベースライン）・Greedy・Gale–Shapley を比べます。
**希望順位の作成（全ペアのスコア計算とソート）**と**マッチング本体**の時間を分けて測ります。成立率の分母は「全参加者」と「片側」を区別します。
""")
code("""
EXP2_SIZES = [10, 30, 100, 300]          # 【実験条件】片側の人数（matchbench.check_size の上限 300）


def experiment2():
    rows = []
    for n in EXP2_SIZES:
        matchbench.check_size(n)
        ga, gb = matchdata.generate_population(n, n, seed=2026)
        (pa, pb), t_prefs = matchbench.timed(build_preference_lists, ga, gb, repeat=1)
        scores = {}
        for p in ga:
            for q in gb:
                scores[(p["id"], q["id"])] = compatibility_score(p, q)
                scores[(q["id"], p["id"])] = compatibility_score(q, p)
        results = {"random": (matchbench.random_matching(pa, pb, seed=1), None),
                   "greedy": (greedy_matching(pa, pb), None)}
        (gs, proposals), t_gs = matchbench.timed(stable_matching, pa, pb, repeat=3)
        results["gale_shapley"] = (gs, proposals)
        for name, (m, props) in results.items():
            problems = matchbench.check_one_to_one(m, pa, pb)
            if problems:
                raise ValueError(f"{name}：{problems[:3]}（時間を比べる前に直してください）")
            mm = matchbench.matching_metrics(m, pa, pb, scores)
            rows.append({"N": n, "method": name, "rate_all": mm["match_rate_all"], "rank_a": mm["mean_rank_a"], "rank_b": mm["mean_rank_b"],
                         "score_a": mm["mean_score_a"], "blocking": mm["blocking_pairs"], "proposals": props,
                         "prefs_ms": t_prefs * 1e3, "algo_ms": t_gs * 1e3 if name == "gale_shapley" else None})
    matchbench.print_table(rows)
    ns = EXP2_SIZES
    matchviz.plot_curves({"build_preference_lists": (ns, [r["prefs_ms"] for r in rows if r["method"] == "gale_shapley"]),
                          "stable_matching": (ns, [r["algo_ms"] for r in rows if r["method"] == "gale_shapley"])},
                         xlabel=matchviz.label("片側の人数 N", "N per side"), ylabel=matchviz.label("時間 [ms]", "time [ms]"),
                         title=matchviz.label("実験2：希望順位の作成とマッチング本体", "Exp.2 preference building vs matching"), logx=True, logy=True)
    matchviz.plot_bars([str(n) for n in ns], {m: [r["blocking"] for r in rows if r["method"] == m] for m in ["random", "greedy", "gale_shapley"]},
                       xlabel="N", ylabel="Blocking pairs", title=matchviz.label("実験2：Blocking pair の数", "Exp.2 blocking pairs"))


run_if_implemented(experiment2)
""")
md(f"""
{THINK}（必須）
- 成立率が最も高い方式は、Blocking pair も少ないか。成立率・希望順位・安定性のどれを重視するかで、評価はどう変わるか。
- 提案の回数は N とともにどう増えたか（理論上の最大は N²）。希望順位の作成とマッチング本体では、どちらが時間の大部分を占めたか。それはなぜか。
- 提案する側（A）と受ける側（B）で、希望順位の平均はどう違ったか。B が提案する場合と比べて、公平性について考える。
""")

# ======================================================================
# 第4章
# ======================================================================
md("""
# 第4章　3 種類のマッチングサービス（実験 3：必須）

同じ Match Engine（類似度・Top-K 推薦）を、恋愛・求人・SNS に使うと、**必要な制約と評価指標**が違ってきます。

| | Life Match | Career Match | Social Connect |
| --- | --- | --- | --- |
| 形 | 一対一（二部グラフ） | **多対一**（求人に採用枠） | **多対多**（ネットワーク） |
| Hard constraint の例 | 本人が受け入れない相手 | 必須技能・労働時間・採用枠 | 本人・既存の友人・拒否された相手 |
| Soft preference の例 | 興味・価値観・生活 | 技能の適合・働き方の希望 | 興味・技能の補完・共通の知人 |
| 評価の例 | 成立率・希望順位・安定性 | 技能の適合・採用枠の充足・未採用者 | 多様性・孤立の減少・コミュニティ間の接続 |
| 主な関数 | stable_matching | （選択）capacity_stable_matching | （選択）recommend_connections |

一対一のアルゴリズムを、そのまま多対多のネットワークに使うことはできません。必須の実験 3 では、Career と Social の**小さな導入例**を、必須の関数（similarity_score・recommend_top_k）と教員提供のコードで実行します。
""")
code("""
def experiment3():
    m, _ = stable_matching(*build_preference_lists(GROUP_A, GROUP_B))
    print("■ Life Match（一対一）：", m, "／ 未成立:", sorted(set(p["id"] for p in GROUP_A) - set(m)))
    jobs, seekers = careerenv.make_jobs(12, seed=3), careerenv.make_seekers(8, seed=3)
    print("\\n■ Career Match（多対一の入口）：求職者ごとに、Hard constraint を満たす求人を技能の cosine 類似度で推薦")
    first_choice = collections.Counter()
    for s in seekers[:5]:
        scores = {j["job_id"]: similarity_score(s["skills"], j["skills"], "cosine") for j in jobs if careerenv.is_eligible(s, j)}
        top = recommend_top_k(scores, 3)
        if top:
            first_choice[top[0][0]] += 1
        print(f"  {s['seeker_id']}：条件を満たす求人 {len(scores)} 件 → 上位 {[(c, round(v, 3)) for c, v in top]}")
    cap = {j["job_id"]: j["capacity"] for j in jobs}
    print("  第 1 候補が同じ求人に集中した数:", dict(first_choice), "／ 採用枠:", {k: cap[k] for k in first_choice})
    print("\\n■ Social Connect（多対多の入口）：u1 への興味の推薦（本人と既存の友人を除く）")
    g, f = socialenv.TINY_GRAPH, socialenv.TINY_FEATURES
    scores = {v: similarity_score(f["u1"], f[v]) for v in g}
    print("  ", recommend_top_k(scores, 3, exclude={"u1"} | g["u1"]))
    print("  推薦されたことと、接続が成立したこと（相手の受諾）は別です。")


run_if_implemented(experiment3)
""")
md(f"""
{THINK}（必須、RQ4）
- Career Match で、第 1 候補が同じ求人に集中したとき、採用枠のある求人ではどんな問題が起こるか。一対一の Gale–Shapley をそのまま使えないのはなぜか（第8章）。
- Social Connect で、興味が似た人だけを推薦し続けると、ネットワークはどうなりそうか（第9章）。
- 3 つのサービスで、「成功」の評価指標はどう違うべきか。
""")

# ======================================================================
# 第5章
# ======================================================================
md("""
# 第5章　Life Quest：マッチングの後の生活（Level 2：必須）

**マッチングの成立と、共同生活を始めることは別の出来事**です。Life Quest は、2 人が合意して共同生活を選んだ場合の**シナリオ**を調べるシミュレーションです。

**単位**：お金は**円（整数）・1 か月**、時間は**時間・1 週間**、1 期 = 1 か月（`lifeenv` の説明）。手取りの月収を使う簡略なモデルで、税・社会保険の細かい計算はしません。

## 5.1 F3-L2-1　`update_household_budget(budget, income, essential, discretionary, extra=0)`

```text
month_balance = income − essential − discretionary − extra
```
- `budget = {"savings", "shortfall_total", ...}`。**新しい辞書**を返す（引数を変えない）：`{"savings", "shortfall_total", "month_balance", "month_shortfall"}`
- 赤字は貯蓄で埋める。**貯蓄で埋められない分は消さずに** `month_shortfall`（その月の不足額）に記録し、`shortfall_total` に足す。貯蓄は負にしない
- 金額（と budget の savings・shortfall_total）は 0 以上の整数（円）。そうでなければ `ValueError`

## 5.2 F3-L2-2　`allocate_household_tasks(task_hours, free_a, free_b, policy)`

- 作業の時間（h/週）を、2 人の使える時間（`lifeenv.free_hours`：睡眠・身の回り・仕事・**最低限の休息を先に確保した残り**）に配分する。出力：`{"a", "b", "unmet"}`
- **使える時間を超えて配分しない**。処理できない分は消さずに `unmet` に記録する（a + b + unmet = task_hours）
| policy | 配分 |
| --- | --- |
| `"equal"` | それぞれ task/2。ただし自分の使える時間まで（足りない分は相手に回さず unmet） |
| `"time_aware"` | 使える時間に**比例**して配分（合計が足りなければ全部使い、残りは unmet） |
| `"fairness"` | 配分した後の**残りの時間が 2 人で等しくなる**ように配分（できなければ、残りの差が最も小さくなるように） |
- 負の値は `ValueError`。知らない policy も `ValueError`

## 5.3 F3-L2-3　`apply_life_event(conditions, event, t)`

- `event = {"type", "start", "duration", "multiply": {項目: 倍率}, "add": {項目: 加える量}}`（`lifeenv.make_event`）
- **期間中**（start ≤ t、かつ duration が None か t < start + duration）なら、multiply の項目を倍にし、add の項目に足した**新しい条件**を返す。足した結果が負なら 0。期間外なら変えずに（コピーを）返す
- 元が整数（円）の項目は、計算後に round して整数にする
- start が 0 以上の整数でない、duration が 1 以上の整数でも None でもない、条件にない項目 → `ValueError`。引数を変えない
""")
task(2, "F3-L2-1", "場合分け・不足額を消さない", '''
def update_household_budget(budget, income, essential, discretionary, extra=0):
    """1 か月の家計を更新した新しい辞書 {"savings", "shortfall_total", "month_balance", "month_shortfall"} を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(2, "F3-L2-2", "比例配分・上限・未処理の記録", '''
def allocate_household_tasks(task_hours, free_a, free_b, policy):
    """作業の時間を 2 人に配分する。{"a", "b", "unmet"}（h/週）を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(2, "F3-L2-3", "期間の判定・辞書のコピー", '''
def apply_life_event(conditions, event, t):
    """t か月目に event が期間中なら、その影響を反映した新しい条件の辞書を返す（期間外ならそのままのコピー）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "家計は「収支を計算 → 貯蓄に足す → 負になったら、その分を不足額として記録して貯蓄を 0 にする」です。時間の配分は、合計が足りるか足りないかで場合を分けます。イベントは「期間中かどうか」を先に判定します。",
    "`dict(conditions)`（浅いコピー）、`round()`、`isinstance(v, int)`、`min()`・`max()`、`t < start + duration`。",
    """
    update_household_budget：入力を確かめる → 収支 = 収入 − 支出の合計 → 新しい貯蓄 = 貯蓄 + 収支 → 負なら不足額 = その絶対値・貯蓄 0
                             → 4 つの値を持つ新しい辞書を返す
    allocate_household_tasks：入力を確かめる → policy ごとに a と b の配分を求める（それぞれ自分の使える時間を超えない）
                              → unmet = 作業 − a − b
    apply_life_event：start と duration を確かめる → 条件をコピー → 期間中でなければ返す → multiply・add を順に当てる（項目の確認・0 未満は 0・整数は丸める）
    """)
md(CHECK)
code("""
def budget(savings=100_000, total=0):
    return {"savings": savings, "shortfall_total": total, "month_balance": 0, "month_shortfall": 0}


check("家計：黒字は貯蓄に足す", update_household_budget, (budget(), 300_000, 150_000, 50_000),
      {"savings": 200_000, "shortfall_total": 0, "month_balance": 100_000, "month_shortfall": 0})
check("家計：貯蓄で埋められる赤字", update_household_budget, (budget(), 100_000, 150_000, 30_000),
      {"savings": 20_000, "shortfall_total": 0, "month_balance": -80_000, "month_shortfall": 0})
check("家計：貯蓄を超える赤字は不足額として残す", update_household_budget, (budget(50_000, 10_000), 0, 120_000, 0, 30_000),
      {"savings": 0, "shortfall_total": 110_000, "month_balance": -150_000, "month_shortfall": 100_000})
check("家計：所得 0・貯蓄 0", update_household_budget, (budget(0), 0, 10_000, 0),
      {"savings": 0, "shortfall_total": 10_000, "month_balance": -10_000, "month_shortfall": 10_000})
check_raises("家計：負の支出 → ValueError", update_household_budget, (budget(), 100_000, -1, 0), ValueError)
check_raises("家計：金額が整数でない → ValueError", update_household_budget, (budget(), 100_000.5, 0, 0), ValueError)
check("分担 equal：足りない分は回さない", allocate_household_tasks, (20, 30, 4, "equal"), {"a": 10, "b": 4, "unmet": 6})
check("分担 time_aware：比例", allocate_household_tasks, (12, 30, 10, "time_aware"), predicate=lambda r: abs(r["a"] - 9) < 1e-9 and abs(r["b"] - 3) < 1e-9 and abs(r["unmet"]) < 1e-9)
check("分担 fairness：残りを等しく（30−a = 10−b）", allocate_household_tasks, (20, 30, 10, "fairness"),
      predicate=lambda r: abs(r["a"] - 20) < 1e-9 and abs(r["b"]) < 1e-9 and abs(r["unmet"]) < 1e-9)
check("分担：時間が足りなければ全部使い、残りは unmet", allocate_household_tasks, (50, 20, 10, "fairness"),
      predicate=lambda r: abs(r["a"] - 20) < 1e-9 and abs(r["b"] - 10) < 1e-9 and abs(r["unmet"] - 20) < 1e-9)
check("分担：使える時間 0", allocate_household_tasks, (10, 0, 0, "time_aware"), {"a": 0, "b": 0, "unmet": 10})
check_raises("分担：知らない方針 → ValueError", allocate_household_tasks, (10, 5, 5, "random"), ValueError)
check_raises("分担：負の時間 → ValueError", allocate_household_tasks, (10, -1, 5, "equal"), ValueError)
BASE = {"income_a": 250_000, "income_b": 200_000, "essential": 150_000, "discretionary": 60_000, "extra_expense": 0,
        "work_a": 45.0, "work_b": 40.0, "free_loss_a": 0.0, "free_loss_b": 0.0, "task_hours": 30.0, "rest_target": 13.65}
loss = lifeenv.make_event("job_loss_a", 3, 2)
check("イベント：期間の前（t = 2）は変えない", apply_life_event, (BASE, loss, 2), BASE)
check("イベント：期間中（t = 3, 4）は収入が 60%", lambda: [apply_life_event(BASE, loss, t)["income_a"] for t in (3, 4)], (), [150_000, 150_000])
check("イベント：期間の後（t = 5）は元に戻る", lambda: apply_life_event(BASE, loss, 5)["income_a"], (), 250_000)
check("イベント：持続的（duration None）", lambda: apply_life_event(BASE, lifeenv.make_event("price_rise", 1, None), 30)["essential"], (), 162_000)
check("イベント：add（作業 +12 h）", lambda: apply_life_event(BASE, lifeenv.make_event("care_burden", 0, 6), 0)["task_hours"], (), 42.0)
check_raises("イベント：条件にない項目 → ValueError", apply_life_event, (BASE, {"type": "x", "start": 0, "duration": 1, "multiply": {"bonus": 2}, "add": {}}, 0), ValueError)
check_raises("イベント：duration 0 → ValueError", apply_life_event, (BASE, {"type": "x", "start": 0, "duration": 0, "multiply": {}, "add": {}}, 0), ValueError)
""")
md(f"""
## 実験 4：キャリアと生活資源の形成（RQ5）

{EXPERIMENT} `lifeenv.simulate_career`（教員提供のキャリアのモデル）が、あなたの `update_household_budget`・`apply_life_event` を使って、1 人の 5 年間（60 か月）をシミュレーションします。
4 つの戦略（所得重視・技能形成重視・貯蓄重視・バランス）を、**同じ 200 人の初期条件と同じ外生的なイベント（失業・予期しない支出）**で比べます（Common Random Numbers）。

> **モデルの仮定**：技能は戦略ごとに毎年一定量増え、年に 0.04 × 技能 の割合で手取りが増える／失業の期間は技能が高いほど短い／学習には時間と費用がかかる。
> これらは**教育用の仮定**で、技能が賃金や再就職を何%改善するかを示す実証データではありません。結論はこの仮定に依存します。
""")
code("""
def experiment4():
    ga, _ = matchdata.generate_population(200, 0, seed=31)
    rows = []
    for name in lifeenv.CAREER_STRATEGIES:
        out = [lifeenv.simulate_career(agent, name, lifeenv.career_events(i), 60, update_household_budget, apply_life_event)
               for i, agent in enumerate(ga)]
        rows.append({"strategy": name,
                     "median_final_savings": statistics.median(o["final_savings"] for o in out),
                     "p10_final_savings": matchbench.quantile([o["final_savings"] for o in out], 0.1),
                     "shortfall_rate": sum(o["shortfall_total"] > 0 for o in out) / len(out),
                     "mean_months_unemployed": statistics.mean(o["months_unemployed"] for o in out),
                     "median_final_income": statistics.median(o["final_income"] for o in out),
                     "mean_free_hours": statistics.mean(o["mean_free_hours"] for o in out)})
    matchbench.print_table(rows)
    matchviz.plot_bars([r["strategy"] for r in rows], {"median_final_savings": [r["median_final_savings"] for r in rows],
                                                       "p10_final_savings": [r["p10_final_savings"] for r in rows]},
                       ylabel=matchviz.label("5 年後の貯蓄 [円]", "savings after 5 years [yen]"),
                       title=matchviz.label("実験4：キャリアの戦略", "Exp.4 career strategies"))


run_if_implemented(experiment4)
""")
md(f"""
{THINK}（必須）
- どの評価軸（貯蓄・不足の割合・失業の月数・所得・自由時間）で見るかによって、望ましい戦略は変わったか。中央値と悪条件（p10）で順位は同じか。
- 技能形成の効果は、モデルのどの仮定から来ているか。仮定を変えると結論は変わるか（独自研究の候補 C・K）。
""")
# ======================================================================
# 第6章
# ======================================================================
md("""
# 第6章　Crisis Challenge：ストレスイベントとレジリエンス（Level 2・3：必須）

## 6.1 F3-L2-4　`calculate_resilience(series, baseline, start, threshold=0.95)`

生活機能の列 W（`series`、各月 0〜1）と、基準値 W0（`baseline`）、イベントの開始 `start` から、次の辞書を返します。

| キー | 定義 |
| --- | --- |
| `min_value` | start 以降の W の最小値 |
| `max_drop` | max(0, W0 − min_value)（Resistance の逆：小さいほど抵抗力が高い） |
| `recovered` | start 以降に W が threshold × W0 を下回り、その後またそれ以上に戻ったか。一度も下回らなければ True |
| `recovery_time` | 下回らなければ 0。戻ったなら「戻った月 − start」。**戻らなければ None（未回復。0 にしない）** |
| `cumulative_loss` | sum(max(0, W0 − W[t]) for t ≥ start)（W0 を上回った月で損失を打ち消さない） |

- 回復は「最初に下回った後、最初に戻った月」で決める（その後また下がった分は cumulative_loss に入る）
- baseline ≤ 0、start が series の範囲外 → `ValueError`

## 6.2 F3-L3-1　`simulate_household(household, events, months, strategy)`

月 t = 0, 1, …, months − 1 について、**この順番で**処理して、各月の記録のリストを返します（household・events は変えない）。

1. `cond = dict(household["base"])` に、events のすべてを `apply_life_event` で当てる
2. `cond, info = lifeenv.apply_strategy(cond, household["base"], strategy)`（支出の調整・外部支援）
3. `fa, fb = lifeenv.free_hours(cond)`、`policy = lifeenv.choose_policy(strategy, fa, fb)`
4. `alloc = allocate_household_tasks(cond["task_hours"], fa, fb, policy)`
5. `budget = update_household_budget(budget, cond["income_a"] + cond["income_b"], cond["essential"], cond["discretionary"], cond["extra_expense"])`
   （最初の budget = `{"savings": household["savings"], "shortfall_total": 0, "month_balance": 0, "month_shortfall": 0}`）
6. `records.append(lifeenv.make_record(t, cond, household["base"], alloc, budget, fa, fb, policy))`

生活機能 W（`life_function`）は、家計（不足がないか）・作業（未処理がないか）・自由時間（目安の何割あるか）・消費（裁量的な支出が平常の何割か）の 4 要素の平均です（**等しい重み、という教育用の仮定**）。
個別の指標（`month_shortfall`・`unmet_hours`・`leftover_a/b` など）も記録に残ります。
""")
task(2, "F3-L2-4", "最初に条件を満たす位置・未回復の扱い", '''
def calculate_resilience(series, baseline, start, threshold=0.95):
    """{"min_value", "max_drop", "recovered", "recovery_time", "cumulative_loss"} を返す（未回復なら recovery_time は None）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "F3-L3-1", "関数の組み合わせ・状態の更新", '''
def simulate_household(household, events, months, strategy):
    """6.2 節の順番で months か月を処理し、lifeenv.make_record の記録のリストを返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "レジリエンスは「どこで下がり、いつ戻ったか」を、start 以降の列だけで調べます。シミュレーションは、毎月「条件を作る → 配分する → 家計を更新する → 記録する」のくり返しです。budget だけが月をまたいで引き継がれる状態です。",
    "`series[start:]`、`next((i for i, w in enumerate(after) if ...), None)`、`sum(max(0, ...) for ...)`、`for t in range(months):`。",
    """
    calculate_resilience：入力を確かめる → 基準の線 = threshold × baseline → start 以降で最初に線を下回った位置を探す
                          → なければ回復 0。あれば、その後で最初に線以上に戻った位置を探し、あれば (位置) が回復の時間、なければ None
                          → 最小値・最大の低下・累積の損失を求めて返す
    simulate_household：最初の budget を作る → 各月：条件のコピーにイベントを当てる → 戦略を当てる → 使える時間・方針 → 配分 → 家計 → 記録
    """)
md(CHECK)
code("""
W = [1.0, 1.0, 0.7, 0.8, 0.96, 1.0]
check("回復する：t=2 で下がり、t=4 で戻る（回復の時間 2）", calculate_resilience, (W, 1.0, 2),
      predicate=lambda r: r["recovered"] and r["recovery_time"] == 2 and abs(r["cumulative_loss"] - 0.54) < 1e-9 and abs(r["max_drop"] - 0.3) < 1e-9)
check("下がらない：回復の時間 0", calculate_resilience, ([1.0, 0.99, 1.0], 1.0, 1), predicate=lambda r: r["recovered"] and r["recovery_time"] == 0)
check("未回復：recovery_time は None（0 にしない）", calculate_resilience, ([1.0, 0.5, 0.6, 0.7], 1.0, 1),
      predicate=lambda r: r["recovered"] is False and r["recovery_time"] is None)
check("累積の損失：基準を上回った月で打ち消さない", lambda: calculate_resilience([1.0, 0.8, 1.2], 1.0, 1)["cumulative_loss"], (),
      predicate=lambda v: abs(v - 0.2) < 1e-9)
check("2 回下がる：回復は最初の戻り", calculate_resilience, ([1.0, 0.5, 1.0, 0.5, 0.5], 1.0, 1),
      predicate=lambda r: r["recovery_time"] == 1 and abs(r["cumulative_loss"] - 1.5) < 1e-9)
check_raises("start が範囲外 → ValueError", calculate_resilience, ([1.0], 1.0, 3), ValueError)
HH = {"base": dict(BASE), "savings": 100_000, "members": ("A", "B")}
check("シミュレーション：月数と t", lambda: [r["t"] for r in simulate_household(HH, [], 3, lifeenv.STRATEGIES["no_preparation"])], (), [0, 1, 2])
check("シミュレーション：失業の期間だけ収入が減る", lambda: [r["income_total"] for r in simulate_household(HH, [lifeenv.make_event("job_loss_a", 1, 2)], 4, lifeenv.STRATEGIES["no_preparation"])], (),
      [450_000, 350_000, 350_000, 450_000])
check("シミュレーション：貯蓄は月をまたいで引き継ぐ", lambda: [r["savings"] for r in simulate_household(HH, [], 2, lifeenv.STRATEGIES["no_preparation"])], (), [340_000, 580_000])
check("シミュレーション：household を変えない", lambda h: (simulate_household(h, [lifeenv.make_event("care_burden", 0, 2)], 3, lifeenv.STRATEGIES["adaptive_sharing"]), h)[1],
      lambda: (copy.deepcopy(HH),), predicate=lambda h: h == HH)
""")
md(f"""
{EXPERIMENT} 1 つの世帯で、同じイベントの列に対する 2 つの戦略を並べて見ます（イベントのログと生活機能の変化）。
""")
code("""
def crisis_demo():
    sc = lifeenv.make_scenarios(3, 36, seed=5)[1]
    print("イベント:", [(e["type"], e["start"], e["duration"]) for e in sc["events"]])
    series = {}
    for name in ["no_preparation", "combined"]:
        rec = simulate_household(sc["household"], sc["events"], 36, lifeenv.STRATEGIES[name])
        w = [r["life_function"] for r in rec]
        start = lifeenv.first_event_start(sc["events"])
        res = calculate_resilience(w, statistics.mean(w[:start]), start)
        print(f"{name:>15}: 最小 {res['min_value']:.3f}、回復 {res['recovered']}（{res['recovery_time']} か月）、累積の損失 {res['cumulative_loss']:.3f}、"
              f"未処理の作業の平均 {statistics.mean(r['unmet_hours'] for r in rec):.2f} h/週、最後の貯蓄 {rec[-1]['savings']:,} 円")
        series[name] = (list(range(36)), w)
    matchviz.plot_curves(series, xlabel=matchviz.label("月", "month"), ylabel="W(t)", title=matchviz.label("生活機能の変化", "life function"))


run_if_implemented(crisis_demo)
""")

md(f"""
## 実験 2b：短期の相性と長期の条件（RQ9、必須）

{EXPERIMENT} 希望順位を「興味・年齢を重視（短期）」と「価値観・生活を重視（長期）」の 2 つの重みで作り、Gale–Shapley で組を作ります。
それぞれの組が共同生活を選んだ**シナリオ**で、同じ 36 か月のイベントの列（組の ID から決まる）を使ってシミュレーションし、生活機能を比べます。

> この実験は第3章の stable_matching と、この章の simulate_household を使います。
> 長期の結果は、実際の結婚生活の結果ではなく、**このモデルの出力**です。生活機能は収入・仕事の時間・家事の分担方針で決まり、マッチングに使った**興味・価値観のスコアそのものは使っていません**（同じ特徴量で評価して、片方が自明に勝つ循環を避けるため）。
> ただし Synthetic data では、価値観の「仕事を重視（career）」が仕事の時間・月収と相関するように作っています（仮定）。
""")
code("""
SHORT = {"interest": 0.5, "lifestyle": 0.05, "values": 0.05, "age": 0.4}
LONG = {"interest": 0.1, "lifestyle": 0.35, "values": 0.45, "age": 0.1}


def pair_strategy(a, b):
    pa, pb = a["life"]["cooperation_policy"], b["life"]["cooperation_policy"]
    return {"name": "pair", "allocation": pa if pa == pb else "equal"}


def experiment2b():
    ga, gb = matchdata.generate_population(120, 120, seed=41)
    people = {p["id"]: p for p in ga + gb}
    rows = []
    for name, w in [("short", SHORT), ("long", LONG)]:
        m, _ = stable_matching(*build_preference_lists(ga, gb, w))
        lives, unmet = [], []
        for a_id, b_id in sorted(m.items()):
            a, b = people[a_id], people[b_id]
            rec = simulate_household(lifeenv.make_household(a, b, savings=200_000), lifeenv.generate_events(f"{a_id}-{b_id}", 36), 36, pair_strategy(a, b))
            lives.append(statistics.mean(r["life_function"] for r in rec))
            unmet.append(statistics.mean(r["unmet_hours"] for r in rec))
        rows.append({"weights": name, "pairs": len(m), "match_rate_all": 2 * len(m) / (len(ga) + len(gb)),
                     "mean_life": statistics.mean(lives) if lives else None, "p10_life": matchbench.quantile(lives, 0.1) if lives else None,
                     "mean_unmet_hours": statistics.mean(unmet) if unmet else None})
    matchbench.print_table(rows)


run_if_implemented(experiment2b)
""")
md(f"""
{THINK}（必須、RQ9）成立数が多い重みと、長期の生活機能が高い重みは同じだったか。違いがあれば、その理由はモデルのどの仮定にあるか（相関の仮定・分担方針の合意）。
「成立数を最大にする」ことは、サービスの目標として十分か。
""")


# ======================================================================
# 第7章
# ======================================================================
md("""
# 第7章　複数試行による戦略の比較（Level 3：必須）

1 つの成功例で戦略を評価しません。**同じ初期条件・同じ外生的なイベントの列**（先に作っておく：Common Random Numbers）を、すべての戦略に使い、
状態は戦略ごとに**独立したコピー**を使います。

## 7.1 F3-L3-2　`compare_strategies(scenarios, strategies, months)`

- `scenarios = [{"household", "events"}]`（`lifeenv.make_scenarios`）、`strategies = {名前: strategy}`
- 各戦略・各シナリオで `simulate_household(copy.deepcopy(household), events, months, strategy)` を実行する
- 各実行の評価：W = 生活機能の列、start = `lifeenv.first_event_start(events)`。start が None か 0 なら損失 0・回復済み。
  それ以外は baseline = **start より前の W の平均**、`calculate_resilience(W, baseline, start)`
- 出力：`{戦略名: {"n", "mean_life", "mean_loss", "median_loss", "p90_loss", "shortfall_rate", "unrecovered_rate", "mean_unmet_hours", "mean_final_savings"}}`
  - mean_life：各実行の W の平均の平均／p90_loss：損失の 90% 分位点（`matchbench.quantile`、悪条件の目安）
  - shortfall_rate：不足額が 1 か月でも出た実行の割合／unrecovered_rate：未回復の実行の割合（分母はシナリオの数）
  - mean_unmet_hours：各実行の未処理の作業の平均の平均／mean_final_savings：最後の月の貯蓄の平均
""")
task(3, "F3-L3-2", "Common Random Numbers・集計", '''
def compare_strategies(scenarios, strategies, months):
    """すべての戦略を同じシナリオで実行し、戦略ごとの集計の辞書を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "戦略ごとに、すべてのシナリオを同じ順番で実行し、実行ごとの指標をリストに集めてから集計します。家計は実行の中で変わるので、シナリオの世帯をそのまま渡さずにコピーします。",
    "`copy.deepcopy`、`statistics.mean`・`median`、`matchbench.quantile(values, 0.9)`、`any(...)`。",
    """
    戦略ごとに：損失・生活機能の平均・未処理・最後の貯蓄のリストと、不足・未回復の回数を用意する
      各シナリオ：コピーした世帯でシミュレーション → W の列 → 開始の月 → 回復の評価 → リストと回数に加える
      集計して辞書にする（割合の分母はシナリオの数）
    """)
md(CHECK)
code("""
SC3 = lifeenv.make_scenarios(4, 24, seed=7)
check("比較：戦略ごとのキーと n", lambda: {k: v["n"] for k, v in compare_strategies(SC3, lifeenv.ALLOCATION_STRATEGIES, 24).items()}, (),
      {"equal": 4, "time_aware": 4, "fairness": 4, "adaptive": 4})
check("比較：シナリオを変えない", lambda s: (compare_strategies(s, {"e": lifeenv.STRATEGIES["no_preparation"]}, 24), s)[1],
      lambda: (copy.deepcopy(SC3),), predicate=lambda s: s == SC3)
check("比較：同じ戦略を 2 つの名前で比べると同じ結果（同じイベントの列・状態を共有しない）",
      lambda: (lambda r: r["x"] == r["y"])(compare_strategies(SC3, {"x": lifeenv.STRATEGIES["savings"], "y": lifeenv.STRATEGIES["savings"]}, 24)), (), True)
check("比較：損失の平均は、イベントの前の W の平均を基準にした calculate_resilience と一致",
      lambda: abs(compare_strategies(SC3, {"x": lifeenv.STRATEGIES["no_preparation"]}, 24)["x"]["mean_loss"] - statistics.mean(
          (lambda w, st: calculate_resilience(w, statistics.mean(w[:st]), st)["cumulative_loss"])(
              [r["life_function"] for r in simulate_household(sc["household"], sc["events"], 24, lifeenv.STRATEGIES["no_preparation"])],
              lifeenv.first_event_start(sc["events"])) for sc in SC3)) < 1e-9, (), True)
check("比較：同じ入力なら同じ結果（再現性）", lambda: compare_strategies(SC3, {"s": lifeenv.STRATEGIES["savings"]}, 24) == compare_strategies(SC3, {"s": lifeenv.STRATEGIES["savings"]}, 24), (), True)
POOR = [{"household": {"base": dict(BASE, income_a=50_000, income_b=0), "savings": 0, "members": ("A", "B")}, "events": [lifeenv.make_event("care_burden", 2, None)]}] * 3
check("比較：割合の分母はシナリオの数（全シナリオで不足 → 1.0）", lambda: compare_strategies(POOR, {"np": lifeenv.STRATEGIES["no_preparation"]}, 6)["np"]["shortfall_rate"], (), 1.0)
check("比較：割合は 0〜1", lambda: compare_strategies(SC3, lifeenv.STRATEGIES, 24), (),
      predicate=lambda r: all(0 <= v["shortfall_rate"] <= 1 and 0 <= v["unrecovered_rate"] <= 1 for v in r.values()))
""")
md(f"""
## 実験 5：協力と時間配分（RQ6）

{EXPERIMENT} 分担の方針（equal・time_aware・fairness・adaptive）を、同じ 150 のシナリオ（36 か月）で比べます。お金の使い方は同じにしています。
""")
code("""
def experiment5():
    scenarios = lifeenv.make_scenarios(150, 36, seed=2026)
    result = compare_strategies(scenarios, lifeenv.ALLOCATION_STRATEGIES, 36)
    matchbench.print_table([{"policy": k, **v} for k, v in result.items()])
    matchviz.plot_bars(list(result), {"mean_unmet_hours": [v["mean_unmet_hours"] for v in result.values()]},
                       ylabel=matchviz.label("未処理の作業 [h/週]", "unmet tasks [h/week]"), title=matchviz.label("実験5：分担の方針", "Exp.5 allocation"))


run_if_implemented(experiment5)
""")
md(f"""
{THINK}（必須）「均等に分ける（equal）」ことと「公平（fairness）」は同じか。どの方針が未処理の作業・自由時間・生活機能で有利になったか。それはモデルのどの部分から来るか。
""")
md(f"""
## 実験 6：Resilience Challenge（RQ7・RQ10）

{EXPERIMENT} 事前の準備と対応の戦略（準備なし・貯蓄・適応的な分担・外部支援・組み合わせ）を、同じ 200 のシナリオで比べます。
""")
code("""
def experiment6():
    scenarios = lifeenv.make_scenarios(200, 36, seed=2027)
    result = compare_strategies(scenarios, lifeenv.STRATEGIES, 36)
    matchbench.print_table([{"strategy": k, **v} for k, v in result.items()])
    names = list(result)
    matchviz.plot_bars(names, {"mean_loss": [result[n]["mean_loss"] for n in names], "p90_loss": [result[n]["p90_loss"] for n in names]},
                       ylabel=matchviz.label("累積の損失", "cumulative loss"), title=matchviz.label("実験6：戦略と損失", "Exp.6 resilience"))
    print("感度分析の例：シナリオの seed を変えても順位は同じか？")
    other = compare_strategies(lifeenv.make_scenarios(200, 36, seed=99), lifeenv.STRATEGIES, 36)
    print("  mean_loss の順位（seed 2027）:", sorted(names, key=lambda n: result[n]["mean_loss"]))
    print("  mean_loss の順位（seed 99）  :", sorted(names, key=lambda n: other[n]["mean_loss"]))


run_if_implemented(experiment6)
""")
md(f"""
{THINK}（必須）
- 平均・中央値・悪条件（p90）・不足の割合・未回復の割合で、望ましい戦略は同じか。**どの評価軸を選ぶか**で結論はどう変わるか（RQ10）。
- 貯蓄の戦略は、平常時の消費を減らす代わりに何を得たか。生活機能に「消費」を入れたことが、結果にどう影響しているか（**モデルの定義から自明な部分**と、**実験で初めて分かった部分**を区別する）。
- 実際の生活では、安全の確保・相談・外部の支援も適応の選択肢です。このモデルに足りないものは何か。
""")

# ======================================================================
# 第8章 Career（選択）
# ======================================================================
md("""
# 第8章　Career Match 発展ルート（選択）

| 関数 | 仕様 |
| --- | --- |
| `calculate_skill_gap(required, current)` | `{技能: max(0, 必要な水準 − 今の水準)}`（required のすべての技能。current にない技能は水準 0）。負の水準は `ValueError` |
| `recommend_jobs(seeker, jobs, k)` | Hard constraint（**すべての必須技能の不足が 0** かつ 求人の hours ≤ seeker の max_hours）を満たす求人だけを、技能の cosine 類似度（`similarity_score(seeker["skills"], job["skills"], "cosine")`）で上位 k 件 `[(job_id, スコア)]`（`recommend_top_k` を使う） |
| `capacity_stable_matching(prefs_s, prefs_j, capacity)` | 求職者が提案する、採用枠のある受け入れ保留方式。求人は**採用枠の数まで**仮に受け入れ、超えたら最も好まない人を拒否する。採用枠 0 の求人には誰も入らない。出力：`({求人: [採用された人（求人の好む順）]}, 提案の回数)`。負の採用枠は `ValueError` |

> 容量つきの安定マッチングは、求人が候補者について一貫した個別の順位を持つ、などの前提に立ったモデルです。実際の採用がすべてこのモデルで説明できるわけではありません。
> 実在の人物の採用判断には使いません。職務と関係のない属性（性別・家族構成・容姿など）は使いません。
""")
task(3, "F3-B-1（選択）", "辞書・不足の計算", '''
def calculate_skill_gap(required, current):
    """{技能: 不足する水準（0 以上）} を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "F3-B-2（選択）", "Hard constraint と推薦", '''
def recommend_jobs(seeker, jobs, k):
    """条件を満たす求人を、技能の cosine 類似度の高い順に上位 k 件 [(job_id, スコア)] で返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "F3-B-3（選択）", "採用枠つきの受け入れ保留", '''
def capacity_stable_matching(prefs_s, prefs_j, capacity):
    """({求人: [採用された人]}, 提案の回数) を返す。求職者が提案する"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md(CHECK + "（選択課題）")
code("""
check("（選択）技能の不足", calculate_skill_gap, ({"Programming": 4.0, "Systems Analysis": 3.0}, {"Programming": 2.5, "Coordination": 4}),
      {"Programming": 1.5, "Systems Analysis": 3.0})
check("（選択）不足なし（水準を超えても負にしない）", calculate_skill_gap, ({"Programming": 2.0}, {"Programming": 5.0}), {"Programming": 0})
check_raises("（選択）負の水準 → ValueError", calculate_skill_gap, ({"Programming": -1}, {}), ValueError)
JOBS = [{"job_id": "J1", "skills": {"py": 4, "sql": 2}, "required": {"py": 3}, "hours": 40},
        {"job_id": "J2", "skills": {"py": 1, "sql": 4}, "required": {"sql": 3}, "hours": 40},
        {"job_id": "J3", "skills": {"py": 4, "sql": 1}, "required": {"py": 3}, "hours": 50}]
SEEKER = {"skills": {"py": 4, "sql": 1}, "max_hours": 45}
check("（選択）求人の推薦：必須技能と時間の条件", lambda: [j for j, _ in recommend_jobs(SEEKER, JOBS, 5)], (), ["J1"])
check("（選択）技能を学ぶと推薦が増える", lambda: [j for j, _ in recommend_jobs({"skills": {"py": 4, "sql": 3}, "max_hours": 45}, JOBS, 5)], (), ["J1", "J2"])
PS = {"s1": ["X", "Y"], "s2": ["X", "Y"], "s3": ["X"], "s4": ["Y"]}
PJ = {"X": ["s3", "s1", "s2"], "Y": ["s2", "s1", "s4"]}
check("（選択）採用枠つき：X は 2 人、Y は 1 人", lambda: capacity_stable_matching(PS, PJ, {"X": 2, "Y": 1})[0], (), {"X": ["s3", "s1"], "Y": ["s2"]})
check("（選択）採用枠 0", lambda: capacity_stable_matching(PS, PJ, {"X": 0, "Y": 1})[0], (), {"X": [], "Y": ["s2"]})
check_raises("（選択）負の採用枠 → ValueError", capacity_stable_matching, (PS, PJ, {"X": -1, "Y": 1}), ValueError)
""")
md(f"{EXPERIMENT}（選択）**Find Your Best Job**：技能を 1 つ学ぶと、推薦される求人の集合がどう変わるかを調べます（Synthetic な求人。実際の採用の結果ではありません）。")
code("""
def optional_career_experiment():
    jobs, seekers = careerenv.make_jobs(36, seed=8), careerenv.make_seekers(40, seed=8)
    rows = []
    for skill in ["Programming", "Systems Analysis", "Complex Problem Solving", "Coordination"]:
        before = sum(len(recommend_jobs(s, jobs, 50)) for s in seekers)
        after = sum(len(recommend_jobs(careerenv.learn_skill(s, skill, 1.5), jobs, 50)) for s in seekers)
        rows.append({"学ぶ技能": skill, "推薦される求人の数（前）": before, "（後）": after})
    matchbench.print_table(rows)
    prefs_s = {s["seeker_id"]: [j for j, _ in recommend_jobs(s, jobs, 5)] for s in seekers}
    prefs_j = {j["job_id"]: sorted((s for s in prefs_s if j["job_id"] in prefs_s[s]),
                                   key=lambda s: -similarity_score(next(x for x in seekers if x["seeker_id"] == s)["skills"], j["skills"], "cosine"))
               for j in jobs}
    hired, props = capacity_stable_matching(prefs_s, prefs_j, {j["job_id"]: j["capacity"] for j in jobs})
    n_hired = sum(len(v) for v in hired.values())
    print(f"採用された人 {n_hired} / {len(seekers)}、充足した採用枠 {n_hired} / {sum(j['capacity'] for j in jobs)}、提案 {props} 回")


run_if_implemented(optional_career_experiment)
""")

# ======================================================================
# 第9章 Social（選択）
# ======================================================================
md("""
# 第9章　Social Connect 発展ルート（選択）

グラフは `{人: 隣接する人の集合}`（無向）。**推薦されたこと**と**接続が成立したこと**（相手の受諾）は別です。接続の数が多いことは、人間関係の質や幸福とは同じではありません。

| 関数 | 仕様 |
| --- | --- |
| `common_neighbor_score(graph, u, v, method="common")` | `"common"`：共通の知人の数／`"jaccard"`：共通の知人 ÷ どちらかの知人（どちらも知人がなければ 0）。それ以外の method は `ValueError`、存在しない人は `KeyError` |
| `recommend_connections(graph, u, k, method="common", features=None, rejected=())` | **本人・既存の友人・rejected** を除いた全員から上位 k 件 `[(人, スコア)]`。method：`"common"`・`"jaccard"`（common_neighbor_score）、`"interest"`（`similarity_score(features[u], features[v])`）、`"complement"`（相手だけが持つ特徴の数 ÷ 2 人の特徴の和集合の大きさ。和集合が空なら 0） |
| `evaluate_network(graph)` | `{"nodes", "edges"（無向なので 1 本を 1 回）, "mean_degree", "density"（2E / (n(n−1))、n < 2 なら 0）, "isolated", "components", "largest_component_ratio", "clustering"（各人の局所クラスタ係数の平均。次数 2 未満の人は 0 として平均に含める）}`。自己ループ・片方向だけのエッジは `ValueError` |
""")
task(3, "F3-C-1（選択）", "集合の演算", '''
def common_neighbor_score(graph, u, v, method="common"):
    """u と v の共通の知人のスコア（"common" は数、"jaccard" は割合）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "F3-C-2（選択）", "除外と推薦の方式", '''
def recommend_connections(graph, u, k, method="common", features=None, rejected=()):
    """u への接続の推薦を上位 k 件 [(人, スコア)] で返す（本人・既存の友人・rejected を除く）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "F3-C-3（選択）", "グラフの探索（連結成分）・クラスタ係数", '''
def evaluate_network(graph):
    """ネットワークの指標の辞書を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md(CHECK + "（選択課題）")
code("""
G, F = socialenv.TINY_GRAPH, socialenv.TINY_FEATURES
check("（選択）共通の知人：u1 と u4（u3）", common_neighbor_score, (G, "u1", "u4"), 1)
check("（選択）Jaccard：u1 と u2", common_neighbor_score, (G, "u1", "u2", "jaccard"), 1 / 3)
check("（選択）共通の知人なし", common_neighbor_score, (G, "u1", "u7"), 0)
check_raises("（選択）存在しない人 → KeyError", common_neighbor_score, (G, "u1", "zz"), KeyError)
check("（選択）推薦：本人と既存の友人を除く", lambda: [v for v, _ in recommend_connections(G, "u1", 3)], (), ["u4", "u5", "u6"])
check("（選択）推薦：rejected を除く", lambda: [v for v, _ in recommend_connections(G, "u1", 1, rejected={"u4"})], (), ["u5"])
check("（選択）推薦：興味", lambda: recommend_connections(G, "u1", 1, "interest", F)[0][0], (), "u7")
check("（選択）推薦：補完的な特徴", lambda: recommend_connections(G, "u1", 1, "complement", F), (), [("u4", 0.4)])
check("（選択）ネットワークの評価", evaluate_network, (G,), predicate=lambda r: r["nodes"] == 8 and r["edges"] == 7 and r["components"] == 2
      and r["isolated"] == 0 and abs(r["density"] - 0.25) < 1e-9 and abs(r["largest_component_ratio"] - 0.75) < 1e-9 and abs(r["clustering"] - 7 / 24) < 1e-9)
check("（選択）孤立した人も数える・空のグラフ", lambda: ([evaluate_network({"a": {"b"}, "b": {"a"}, "c": set()})[k] for k in ("nodes", "isolated", "components")],
                                         evaluate_network({})["nodes"]), (), ([3, 1, 2], 0))
check_raises("（選択）自己ループ → ValueError", evaluate_network, ({"a": {"a"}},), ValueError)
check_raises("（選択）片方向のエッジ → ValueError", evaluate_network, ({"a": {"b"}, "b": set()},), ValueError)
""")
md(f"{EXPERIMENT}（選択）**Network Builder**：推薦の方式ごとに、同じ 80 人のネットワークを 5 ステップ成長させ、密度・孤立・コミュニティ間のエッジを比べます（受諾は `socialenv` の仮定の確率）。")
code("""
def optional_network_experiment():
    graph, features, community = socialenv.make_social_graph(80, seed=4)
    rows = []
    for method in ["common", "interest", "complement"]:
        final, history = socialenv.simulate_network_growth(
            graph, features, lambda g, u, k, rej, m=method: recommend_connections(g, u, k, m, features, rej), steps=5, k=2, seed=1,
            evaluate=evaluate_network)
        cross = sum(1 for u in final for v in final[u] if u < v and community[u] != community[v])
        rows.append({"method": method, **{k: history[-1][k] for k in ("edges", "density", "isolated", "components", "clustering")}, "cross_community_edges": cross})
    matchbench.print_table(rows)


run_if_implemented(optional_network_experiment)
""")

# ======================================================================
# 第10章 AI（選択）
# ======================================================================
md("""
# 第10章　AI・推薦システムの発展（選択）

| 関数 | 仕様 |
| --- | --- |
| `predict_mutual_choice(train_rows, test_rows, features, epochs=300, lr=0.5)` | ロジスティック回帰（勾配降下法、重みは 0 から始める）で、各テスト行の `liked` = 1 の確率のリストを返す。`liked` が目的変数 |
| `adaptive_cooperation(partner_actions, partner_capacity, capacity_threshold=0.5)` | 相手の過去の行動（True = 協力）と、その時の相手の余力（0〜1）から、次に協力するか（bool）。**余力があるのに協力しなかった**（意図的な非協力）が**直近 2 回続いた**ときだけ False。余力がなくて協力できなかった回は許す。長さが違えば `ValueError` |
| `pareto_front(points)` | 各点（すべての目的を最大化する数のタプル）のうち、**ほかのどの点にも支配されない**点の添字の昇順のリスト（支配 = すべての目的で以上、少なくとも 1 つで大きい）。同じ点はどちらも残す |

> 予測には、予測の時点で使えない情報（相手の決定・事後の評価）を説明変数に使いません。**同じ人が訓練とテストの両方に入らない**ように、人ごとに分けて評価します（データの漏れ）。
> 練習用のデータ（`matchdata.generate_choice_data`）は架空です。実在の Speed Dating のデータは同梱していません（`data/optional/README.md`）。
""")
task(3, "F3-A-1（選択）", "ロジスティック回帰・勾配降下法", '''
def predict_mutual_choice(train_rows, test_rows, features, epochs=300, lr=0.5):
    """test_rows の各行について、liked = 1 の予測確率のリストを返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "F3-A-2（選択）", "協力できないことと、協力しないことの区別", '''
def adaptive_cooperation(partner_actions, partner_capacity, capacity_threshold=0.5):
    """次の回に協力するなら True"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "F3-X-1（選択）", "支配関係", '''
def pareto_front(points):
    """支配されない点の添字の昇順のリストを返す（すべての目的を最大化）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md(CHECK + "（選択課題）")
code("""
ROWS = [{"x": 0.0, "liked": 0}, {"x": 0.1, "liked": 0}, {"x": 0.9, "liked": 1}, {"x": 1.0, "liked": 1}]
check("（選択）予測：確率は 0〜1、大きい x ほど高い", lambda: predict_mutual_choice(ROWS, [{"x": 0.0}, {"x": 1.0}], ["x"]), (),
      predicate=lambda p: len(p) == 2 and 0 < p[0] < 0.5 < p[1] < 1)
check("（選択）協力：履歴なし → 協力", adaptive_cooperation, ([], []), True)
check("（選択）協力：余力がなくて 2 回協力できなかった → 許す", adaptive_cooperation, ([True, False, False], [1.0, 0.2, 0.1]), True)
check("（選択）協力：余力があるのに 2 回続けて協力しなかった → 協力しない", adaptive_cooperation, ([True, False, False], [1.0, 0.9, 0.8]), False)
check("（選択）協力：1 回だけなら協力", adaptive_cooperation, ([False], [0.9]), True)
check("（選択）Pareto：支配されない点", pareto_front, ([(1, 5), (2, 4), (2, 2), (0, 6), (1, 5)],), [0, 1, 3, 4])
""")
md(f"{EXPERIMENT}（選択）**相互選択の予測**（人ごとに訓練とテストを分ける）と、**AUC**（`matchbench` にない場合は自分で計算する）・ベースライン（全員に同じ確率）との比較。")
code("""
def optional_prediction_experiment():
    rows = matchdata.generate_choice_data(80, seed=3)
    people = sorted({r["person_id"] for r in rows})
    test_people = set(people[::4])                            # 人ごとに分ける（同じ人が訓練とテストに入らない）
    train = [r for r in rows if r["person_id"] not in test_people]
    test = [r for r in rows if r["person_id"] in test_people]
    feats = ["interest_sim", "value_sim", "age_gap"]
    probs = predict_mutual_choice(train, test, feats)
    pos = [p for p, r in zip(probs, test) if r["liked"] == 1]
    neg = [p for p, r in zip(probs, test) if r["liked"] == 0]
    auc = sum((p > q) + 0.5 * (p == q) for p in pos for q in neg) / (len(pos) * len(neg))
    print(f"訓練 {len(train)} 行・テスト {len(test)} 行（テストの人 {len(test_people)} 人）、AUC {auc:.3f}（ベースライン 0.5）")
    print("片側の選択（liked）の割合:", round(statistics.mean(r["liked"] for r in rows), 3),
          "／ 相互の選択（mutual）の割合:", round(statistics.mean(r["mutual"] for r in rows if r["mutual"] is not None), 3))


run_if_implemented(optional_prediction_experiment)
""")
md(f"{EXPERIMENT}（選択）**多目的**：実験 6 の戦略を、平均の生活機能と（−悪条件の損失）の 2 つの目的で比べ、Pareto front を求めます。")
code("""
def optional_pareto_experiment():
    result = compare_strategies(lifeenv.make_scenarios(100, 36, seed=11), lifeenv.STRATEGIES, 36)
    names = list(result)
    points = [(result[n]["mean_life"], -result[n]["p90_loss"]) for n in names]
    front = pareto_front(points)
    for i, n in enumerate(names):
        print(f"{n:>17}: mean_life {points[i][0]:.3f}、−p90_loss {points[i][1]:.3f}  {'← Pareto front' if i in front else ''}")


run_if_implemented(optional_pareto_experiment)
""")

# ======================================================================
# 第11・12章
# ======================================================================
md("""
# 第11章　サービス開発・チーム独自研究（必須）

少なくとも 1 つの発展ルート（Life・Career・Social、または統合）を選び、**研究上の問い・仮説・実装・実験・考察**を行います。テーマはチームで決めます（下は候補）。

| ルート | 候補 |
| --- | --- |
| Life Match / Life Quest | A 推薦アルゴリズム ／ B 相互選択の予測 ／ C キャリア形成と生活の選択肢 ／ D 共同生活の時間配分 ／ E レジリエンス ／ F 協力・信頼・コミュニケーション |
| Career Match / Career Quest | G AI 求人推薦 ／ H 採用枠つきマッチング ／ I Skill gap と学習計画の推薦 ／ J 転職・キャリアのシミュレーター ／ K 技能形成と職業の選択肢 |
| Social Connect / Network Quest | L 趣味・学習仲間の推薦 ／ M 共同開発者の推薦 ／ N 起業チームの形成（Build Your Dream Team） ／ O Link prediction ／ P 推薦とネットワークの多様性 ／ Q メンター・メンティーのマッチング |
| 統合・発展 | R Hybrid recommendation ／ S 多目的最適化 ／ T AI Agent による意思決定（AI Agent Tournament） ／ U Web アプリの開発 ／ V ビジネスモデルの設計 |

**守ること**：Synthetic data か、利用条件を確認した公開データを使う／学生本人や同級生の個人情報・SNS の非公開情報を使わない／実在の人物を評価しない／
正しさを確かめてから測る／固定の seed／仮説と違う結果になっても、適切に分析・考察できれば研究の成果になる。
自分たちの恋愛経験・家庭環境・家計・健康などを書く必要はありません。

**サービスへの発展（任意）**：解決したい社会課題 → 想定する利用者と困りごと → 既存のサービスとの違い → アルゴリズム → 必要なデータ → 同意とプライバシー
→ 評価指標 → MVP の機能 → 収益モデル（サブスクリプション・法人向け・API など）→ 運用コスト → リスクと改善。
人材紹介や個人情報を扱う事業には、法令の確認が必要です（この課題では、法令に適合したサービスであるとは主張しません）。
Web アプリ（Streamlit・Flask・FastAPI など）は任意です。必須の課題は Notebook の中で完結します。
""")
md(WRITE + """

1. **Research Question**：
2. **社会的背景**：
3. **仮説**：
4. **比較対象**：
5. **独立変数**：
6. **従属変数**：
7. **統制条件**：
8. **データとモデルの仮定**（実測か仮定かを区別する）：
9. **アルゴリズムの実装**：
""")
md(f"{TEACHER.replace('そのまま実行してください。', '')} 独自研究の実装・実験のセルは、この下に追加してください（ひな形）。")
code("""
def my_experiment():
    rows = []
    # 例：for seed in range(5):
    #         scenarios = lifeenv.make_scenarios(50, 36, seed=seed)
    #         ...（正しさを確かめる → 測る）...
    #         rows.append({...})
    return rows


matchbench.print_table(my_experiment())
""")
md(WRITE + """

10. **実験結果**（表・図、実験条件）：
11. **考察**：
12. **限界と改善案**：
13. **サービスへの応用可能性**：
""")
md("""
# 第12章　研究結果のまとめ（必須）
""")
md(WRITE + """

### RQ ごとの結果（根拠となる表・図）

### 考察（理論・実装・モデルの仮定と結びつける）

### モデルの限界（Synthetic data、仮定、Python の実装、現実との違い）

### 改善案と実社会への応用
""")
md("""
## 提出前チェック

- [ ] 必須の 12 関数を実装し、下の確認セルで [未実装]・[NG]・[エラー] が出ない
- [ ] `python -m unittest discover -s tests -v` が成功する（選択課題のテストは、未実装ならスキップでよい）
- [ ] 「再起動」→「すべて実行」で、最後まで例外なく実行できる
- [ ] 実験 1〜6（と 2b）の結果と実験条件（seed・人数・シナリオの数・月数）を記録した
- [ ] 実測（公開統計）と仮定を区別して書いた。グラフの軸・単位・凡例が分かる
- [ ] 独自研究（第11章）と総合のまとめ（第12章）を書いた
- [ ] 役割分担と、各メンバーが関わった実装・実験を、Git の履歴で説明できる
- [ ] コミットする前に Notebook の実行結果を消した。個人情報・大きなデータをコミットしていない
""")
md("**【教員提供コード】** 学生実装課題の状況をまとめて確かめます（必須 12 関数 ＋ 選択 9 関数）。")
code("""
matchcheck.reset()
check("L1-1 similarity_score", similarity_score, ({"a"}, {"a", "b"}), 0.5)
check("L1-2 compatibility_score", lambda: round(compatibility_score(GROUP_A[0], GROUP_B[0]), 3), (), 0.905)
check("L1-3 recommend_top_k", recommend_top_k, ({"a": 1, "b": 2}, 1), [("b", 2)])
check("L1-4 build_preference_lists", lambda: build_preference_lists(GROUP_A, GROUP_B)[1]["B2"][0], (), "A3")
check("L1-5 greedy_matching", lambda: len(greedy_matching(*build_preference_lists(GROUP_A, GROUP_B))), (), 4)
check("L1-6 stable_matching", lambda: stable_matching(*build_preference_lists(GROUP_A, GROUP_B))[0]["A3"], (), "B2")
check("L2-1 update_household_budget", lambda: update_household_budget(budget(0), 10, 20, 0)["month_shortfall"], (), 10)
check("L2-2 allocate_household_tasks", lambda: allocate_household_tasks(10, 3, 3, "equal")["unmet"], (), 4)
check("L2-3 apply_life_event", lambda: apply_life_event(BASE, lifeenv.make_event("job_loss_a", 0, 1), 0)["income_a"], (), 150_000)
check("L2-4 calculate_resilience", lambda: calculate_resilience([1.0, 0.5], 1.0, 1)["recovery_time"], (), None)
check("L3-1 simulate_household", lambda: len(simulate_household(HH, [], 5, lifeenv.STRATEGIES["no_preparation"])), (), 5)
check("L3-2 compare_strategies", lambda: compare_strategies(SC3, {"x": lifeenv.STRATEGIES["no_preparation"]}, 24)["x"]["n"], (), 4)
check("（選択）calculate_skill_gap", calculate_skill_gap, ({"a": 2}, {"a": 1}), {"a": 1})
check("（選択）recommend_jobs", lambda: len(recommend_jobs(SEEKER, JOBS, 5)), (), 1)
check("（選択）capacity_stable_matching", lambda: capacity_stable_matching(PS, PJ, {"X": 1, "Y": 1})[0]["X"], (), ["s3"])
check("（選択）common_neighbor_score", common_neighbor_score, (G, "u1", "u2"), 1)
check("（選択）recommend_connections", lambda: len(recommend_connections(G, "u7", 3)), (), 3)
check("（選択）evaluate_network", lambda: evaluate_network(G)["edges"], (), 7)
check("（選択）predict_mutual_choice", lambda: len(predict_mutual_choice(ROWS, ROWS, ["x"], epochs=5)), (), 4)
check("（選択）adaptive_cooperation", adaptive_cooperation, ([], []), True)
check("（選択）pareto_front", pareto_front, ([(1, 1), (0, 0)],), [0])
matchcheck.summary()
""")


# ======================================================================
# 書き出し
# ======================================================================
def source_fingerprint(nb_cells):
    payload = json.dumps([[c["cell_type"], c["source"]] for c in nb_cells], ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def overwrite_problem(path):
    existing = nbformat.read(path, as_version=4)
    if any(c.get("outputs") or c.get("execution_count") for c in existing.cells if c.cell_type == "code"):
        return "実行結果が残っています"
    stored = existing.metadata.get(GENERATOR_KEY, {}).get("source_fingerprint")
    if stored is None:
        return "生成スクリプトの記録（指紋）がありません"
    if source_fingerprint(existing.cells) != stored:
        return "生成した後にセルの内容が編集されています"
    return None


def build():
    nb = new_notebook(cells=cells)
    for i, cell in enumerate(nb.cells, start=1):
        cell.id = f"cell-{i:03d}"
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nb.metadata["language_info"] = {"name": "python"}
    nb.metadata[GENERATOR_KEY] = {
        "note": "scripts/build_notebook.py で生成。再生成時に、生成後の編集を検出するための指紋。",
        "source_fingerprint": source_fingerprint(nb.cells),
    }
    nbformat.validate(nb)
    return nb


def main():
    parser = argparse.ArgumentParser(description="F-3 統合 Notebook の生成（教員用マスター）")
    parser.add_argument("--output", default=str(OUTPUT))
    parser.add_argument("--force", action="store_true", help="編集・実行された Notebook でも上書きする")
    parser.add_argument("--drop-figures", action="store_true", help="図表（vl- のセル）を含む Notebook を、図表なしで上書きしてよい")
    args = parser.parse_args()
    output = Path(args.output)
    if output.exists() and not args.drop_figures and any(str(c.get("id", "")).startswith("vl-") for c in nbformat.read(output, as_version=4).cells):
        # Visual Learning Edition：このスクリプトは図表を扱わない。--force でも図表が消えないよう、ここで止める
        raise SystemExit(f"{output.name}：図表（vl- のセル）が入っています。再生成は starter リポジトリの直下で\n"
                         "  <python> tools/visual_learning/vlbuild.py --topic-dir f3-matching-algorithms --notebook main\n"
                         "を使ってください（生成と図表の埋め込みを一度に行う）。図表なしで上書きしてよい場合だけ --drop-figures を付けます。")
    if output.exists() and not args.force:
        problem = overwrite_problem(output)
        if problem:
            raise SystemExit(f"{output.name}：{problem}。学生が編集した Notebook の可能性があるため、上書きしません。\n"
                             "別のファイルに出力する場合は --output、上書きしてよい場合は --force を指定してください。")
    nb = build()
    nbformat.write(nb, output)
    n_md = sum(c.cell_type == "markdown" for c in cells)
    n_code = sum(c.cell_type == "code" for c in cells)
    n_tasks = sum(c.cell_type == "code" and c.source.startswith("# 【学生実装課題：") for c in cells)
    n_stubs = sum(c.source.count(STUB) for c in cells if c.cell_type == "code")
    n_checks = sum(c.cell_type == "markdown" and c.source.startswith(CHECK) for c in cells)
    print(f"作成: {output.name}（Markdown {n_md}、コード {n_code}、学生実装課題のセル {n_tasks}（関数 {n_stubs}）、動作確認 {n_checks} か所）")


if __name__ == "__main__":
    main()
