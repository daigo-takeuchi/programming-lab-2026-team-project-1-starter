"""統合 Notebook（E2_cpu_gpu_computational_complexity_starter.ipynb）を生成するスクリプト（教員用マスター）

- **教材の正本はこのスクリプトと scripts/nb_stage*.py**。Notebook を直すときは、これらを直してから再生成する（ipynb を直接編集しない）。
- 単一のメイン Notebook を Stage 0〜5 に分ける。**学生実装課題はすべてこの Notebook の中**
  （管理スクリプトの main_notebook・expected_student_functions で全課題を検証できるようにする）。
- 学生実装課題のセルは「# 【学生実装課題：Level N】E2-…」で始め、関数の定義だけを書く（tests/notebook_tasks.py がこのセルを読み込む）。
  Level 1：全員必須（Stage 1・2）、Level 2：研究ルート別の必須（A〜D）、Level 3：発展（Route E）。
  スタック・キューの課題はクラス（メソッドが TODO）。土台のクラス（StackBase・QueueBase）は「# 【学生実装課題の準備】」のセル（教員提供）。
- **このスクリプトに完成解答を書かない**（TODO は日本語の手順だけ）。学生に配布しない。
- Run All で外部への接続・データのダウンロード・ライブラリのインストール・Google Drive の自動マウント・認証を行わない。
- 学生が編集した Notebook に上書きしないよう、実行結果が残っている場合・生成時の指紋（metadata.e2_generator）と内容が違う場合は
  上書きを拒否する（--force で強制）。セルの id は決定的（e2-000 …）。

使い方（e2-computing-performance ディレクトリで）:
    <python> scripts/build_notebook.py [--output x.ipynb] [--force]
必要なライブラリ: nbformat（教員の開発環境のみ）
"""

import argparse
import hashlib
import json
import sys
import textwrap
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT = PROJECT_DIR / "E2_cpu_gpu_computational_complexity_starter.ipynb"
GENERATOR_KEY = "e2_generator"

TEACHER = "**【教員提供コード】** そのまま実行してください。"
CHECK = "**【動作確認】** 上の課題のセルを実行してから、このセルを実行します。未実装のときは「[未実装]」と表示されます。"
THINK = "**【考察課題】**"
EXPERIMENT = "**【実験】**"
WRITE = "**【記入欄】** このセルをダブルクリックして書きかえます。"
STUB = 'raise NotImplementedError("学生実装課題")'
KIND = {1: "全員必須（Stage 1・2）", 2: "研究ルート別の必須", 3: "発展（選択）"}

cells = []


def md(text):
    cells.append(new_markdown_cell(textwrap.dedent(text).strip()))


def code(text):
    cells.append(new_code_cell(textwrap.dedent(text).strip()))


def task(level, task_id, lesson, body, route=None):
    """学生実装課題のセル。level 1：全員必須、2：ルート別の必須、3：発展"""
    who = KIND[level] + (f"・Route {route}" if route else "")
    md(f"**【学生実装課題：{who}】{task_id}** このセルの TODO を実装して、実行してください。（使う考え方：{lesson}）")
    code(f"# 【学生実装課題：Level {level}】{task_id}\n" + textwrap.dedent(body).strip())


def hints(*items):
    parts = [f"<details><summary>ヒント{i + 1}</summary>\n\n{textwrap.dedent(h).strip()}\n\n</details>" for i, h in enumerate(items)]
    md("**【ヒント】**（分からないときだけ、順番に開いてください）\n\n" + "\n\n".join(parts))


def chapter(title, kind, prereq, goals, experiments, metrics, next_):
    """章の冒頭の案内（区分・前提となる関数・学習目標・実験・評価指標・次に進む章）"""
    md(f"""
## {title}

| 区分 | 前提となる実装関数 | 学習目標 | 実験 | 評価指標 | 次に進む章 |
| --- | --- | --- | --- | --- | --- |
| {kind} | {prereq} | {goals} | {experiments} | {metrics} | {next_} |
""")


def stage(title, text):
    md(f"# {title}\n\n" + textwrap.dedent(text).strip())


sys.path.insert(0, str(Path(__file__).resolve().parent))
import nb_stage0_1  # noqa: E402
import nb_stage2  # noqa: E402
import nb_stage3_5  # noqa: E402

for part in (nb_stage0_1, nb_stage2, nb_stage3_5):
    part.build(sys.modules[__name__])


def fingerprint(nb_cells):
    h = hashlib.sha256()
    for c in nb_cells:
        h.update(c["cell_type"].encode())
        h.update("".join(c["source"]).encode("utf-8"))
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=str(OUTPUT))
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--drop-figures", action="store_true", help="図表（vl- のセル）を含む Notebook を、図表なしで上書きしてよい")
    args = parser.parse_args()
    out = Path(args.output)
    if out.exists() and not args.drop_figures and any(str(c.get("id", "")).startswith("vl-") for c in nbformat.read(out, as_version=4).cells):
        # Visual Learning Edition：このスクリプトは図表を扱わない。--force でも図表が消えないよう、ここで止める
        raise SystemExit(f"{out.name}：図表（vl- のセル）が入っています。再生成は starter リポジトリの直下で\n"
                         "  <python> tools/visual_learning/vlbuild.py --topic-dir e2-computing-performance --notebook main\n"
                         "を使ってください（生成と図表の埋め込みを一度に行う）。図表なしで上書きしてよい場合だけ --drop-figures を付けます。")
    if out.exists() and not args.force:
        old = json.loads(out.read_text(encoding="utf-8"))
        if any(c.get("outputs") for c in old["cells"] if c["cell_type"] == "code"):
            raise SystemExit("実行結果が残っている Notebook には上書きしません（--force で強制）")
        if old.get("metadata", {}).get(GENERATOR_KEY) != fingerprint(old["cells"]):
            raise SystemExit("生成した後に編集された Notebook には上書きしません（--force で強制）")
    for i, c in enumerate(cells):
        c["id"] = f"e2-{i:03d}"
    nb = new_notebook(cells=cells)
    nb.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                   "language_info": {"name": "python"}}
    nb.metadata[GENERATOR_KEY] = fingerprint(nb.cells)
    nbformat.validate(nb)
    nbformat.write(nb, str(out))
    import ast
    n_units = sum(1 for c in nb.cells if c.cell_type == "code" and "".join(c.source).startswith("# 【学生実装課題："))
    n_defs = n_top = 0
    for c in nb.cells:
        if c.cell_type == "code" and "".join(c.source).startswith("# 【学生実装課題："):
            tree = ast.parse("".join(c.source))
            n_defs += sum(isinstance(x, ast.FunctionDef) for x in ast.walk(tree))
            n_top += sum(isinstance(x, ast.FunctionDef) for x in tree.body)
    n_tasks = n_units
    by_level = {lv: sum(1 for c in nb.cells if c.cell_type == "code" and "".join(c.source).startswith(f"# 【学生実装課題：Level {lv}】"))
                for lv in (1, 2, 3)}
    n_checks = sum(1 for c in nb.cells if c.cell_type == "markdown" and "".join(c.source).startswith("**【動作確認】**"))
    print(f"{out.name}：セル {len(nb.cells)}（コード {sum(c.cell_type == 'code' for c in nb.cells)}）、学生実装課題 {n_tasks}"
          f"（Level 1 {by_level[1]}・Level 2 {by_level[2]}・Level 3 {by_level[3]}）、関数の定義 {n_defs}（うちトップレベル {n_top}）、動作確認 {n_checks}")


if __name__ == "__main__":
    main()
