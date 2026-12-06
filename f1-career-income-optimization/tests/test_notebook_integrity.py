# F-1：v1.3（Visual Learning Edition）の Notebook が、直前の正式版 v1.2 から「許可した変更」だけであることのテスト。
# Phase 1.6b で追加（教員承認 C-3）。基準は v1.2 の正式リリースの merge commit（starter_packages.json の F1 merge_commit）の
# Notebook（git show で読む。教員用のテストなので Git を前提とし、Git がなければ失敗する。スキップしない）。
# 許可リストを広げるときは、教員の承認と Colab 実機での再確認が必要（notebook_integrity_policy の N8）。
import ast
import json
import subprocess
import unittest
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
V12_COMMIT = "f50dee7e3a8ea4ae53b5d7296ed80f338a1b889f"   # F1 v1.2（PR #17）の merge commit

POLICY = {
    "F1_life_planning_starter.ipynb": {
        "changed": {"cell-011": "日本語フォント", "cell-020": "表の表示", "cell-024": "グラフの関数", "cell-349": "表の表示"},
        "added": ["vl-f1-fig01", "vl-f1-tab01", "vl-f1-fig02", "vl-f1-fig03"],
        "display_functions_changed": {"plot_bars", "plot_hist", "plot_lines", "plot_scatter", "print_table", "show_records"},
        "functions_added": {"_find_japanese_font", "_install_japanese_font_in_colab", "_in_notebook", "_text_width", "show_table"},
        "counts": (78, 29),
    },
    "F1_real_data_extension.ipynb": {
        "changed": {"ext-003": "共通の設定（日本語フォント）", "ext-010": "グラフ", "ext-024": "グラフ", "ext-027": "グラフ",
                    "ext-029": "グラフ", "ext-032": "グラフ", "ext-037": "グラフ"},
        "added": ["vl-f1-rfig01", "vl-f1-rfig02", "vl-f1-rtab01"],
        "display_functions_changed": set(),
        "functions_added": {"_find_japanese_font", "_install_japanese_font_in_colab", "jp"},
        "counts": (0, 0),
    },
}
DISPLAY_NAMES = {"plt", "HAS_PLT", "HAS_MATPLOTLIB", "JAPANESE_FONT", "matplotlib", "font_manager", "GRAPH_STYLE"}
CLASSES_ADDED = {"_Table"}   # 表を HTML で表示するための小さなクラス（表示専用）
STUB = 'raise NotImplementedError("学生実装課題")'


def source(cell):
    return "".join(cell["source"])


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))["cells"]


def functions(cells):
    out = {}
    for cell in cells:
        if cell["cell_type"] == "code":
            for node in ast.parse(source(cell)).body:
                if isinstance(node, ast.FunctionDef):
                    out[node.name] = ast.dump(node)
    return out


def logic_statements(cell):
    """関数定義と表示（matplotlib・フォント）にかかわる文を除いた、トップレベルの文"""
    def is_display(node):
        return any(isinstance(x, ast.Name) and x.id in DISPLAY_NAMES for x in ast.walk(node))
    return [ast.dump(n) for n in ast.parse(source(cell)).body
            if not isinstance(n, (ast.FunctionDef, ast.ClassDef)) and not is_display(n)]


class NotebookIntegrityTest(unittest.TestCase):
    def pairs(self):
        for name, policy in POLICY.items():
            text = subprocess.run(["git", "-C", str(PROJECT_DIR), "show", f"{V12_COMMIT}:f1-career-income-optimization/{name}"],
                                  capture_output=True, text=True, check=True).stdout
            yield name, policy, json.loads(text)["cells"], load(PROJECT_DIR / name)

    def test_baseline_is_the_v12_release(self):
        packages = json.loads((PROJECT_DIR.parent.parent / "team_project" / "starter_packages.json").read_text(encoding="utf-8"))["packages"] \
            if (PROJECT_DIR.parent.parent / "team_project" / "starter_packages.json").exists() else None
        if packages is not None:   # 教員環境の登録情報と照合（登録情報がない場所では、固定した commit だけで比べる）
            self.assertTrue(V12_COMMIT.startswith(packages["F1"]["merge_commit"]))
        for name, _, old, _ in self.pairs():
            self.assertTrue(old)

    def test_only_allowed_cells_changed(self):
        for name, policy, old, new in self.pairs():
            new_by_id = {c["id"]: c for c in new}
            changed = {c["id"] for c in old if source(c) != source(new_by_id[c["id"]]) or c["cell_type"] != new_by_id[c["id"]]["cell_type"]}
            with self.subTest(notebook=name):
                self.assertEqual(changed, set(policy["changed"]))

    def test_no_cell_removed_and_order_kept(self):
        for name, policy, old, new in self.pairs():
            old_ids = [c["id"] for c in old]
            new_ids = [c["id"] for c in new]
            with self.subTest(notebook=name):
                self.assertEqual(len(set(new_ids)), len(new_ids), "セル ID が重複している")
                self.assertEqual([i for i in new_ids if i in set(old_ids)], old_ids)
                self.assertEqual([i for i in new_ids if i not in set(old_ids)], policy["added"])

    def test_added_cells_are_teacher_markdown_only(self):
        for name, policy, old, new in self.pairs():
            for cell in new:
                if cell["id"] in policy["added"]:
                    with self.subTest(notebook=name, cell=cell["id"]):
                        self.assertEqual(cell["cell_type"], "markdown")
                        self.assertNotIn("TODO", source(cell))
                        self.assertNotIn("学生実装課題", source(cell))

    def test_student_cells_identical(self):
        for name, policy, old, new in self.pairs():
            new_by_id = {c["id"]: c for c in new}
            student = [c for c in old if c["cell_type"] == "code" and (STUB in source(c) or "【学生実装課題" in source(c) or "TODO" in source(c))]
            with self.subTest(notebook=name):
                self.assertEqual(bool(student), policy["counts"] != (0, 0), "学生実装のセルの有無が想定と違う")
                for cell in student:
                    self.assertNotIn(cell["id"], policy["changed"])
                    self.assertEqual(source(new_by_id[cell["id"]]), source(cell), cell["id"])

    def test_todo_and_stub_counts_unchanged(self):
        for name, policy, old, new in self.pairs():
            count = lambda cells, word: sum(source(c).count(word) for c in cells if c["cell_type"] == "code")
            with self.subTest(notebook=name):
                self.assertEqual((count(old, "TODO"), count(old, STUB)), policy["counts"])
                self.assertEqual((count(new, "TODO"), count(new, STUB)), policy["counts"])

    def test_computation_logic_unchanged(self):
        for name, policy, old, new in self.pairs():
            fo, fn = functions(old), functions(new)
            with self.subTest(notebook=name):
                self.assertEqual(set(fo) - set(fn), set(), "関数が消えている")
                self.assertEqual({k for k in fo if fo[k] != fn[k]}, policy["display_functions_changed"])
                self.assertEqual(set(fn) - set(fo), policy["functions_added"])
            new_by_id = {c["id"]: c for c in new}
            for cell_id in policy["changed"]:
                old_cell = next(c for c in old if c["id"] == cell_id)
                new_cell = new_by_id[cell_id]
                with self.subTest(notebook=name, cell=cell_id):
                    kept = logic_statements(new_cell)
                    self.assertEqual([s for s in logic_statements(old_cell) if s not in kept], [])
                    self.assertEqual([s for s in kept if s not in logic_statements(old_cell)], [])
                    classes = {n.name for n in ast.parse(source(new_cell)).body if isinstance(n, ast.ClassDef)}
                    self.assertLessEqual(classes, CLASSES_ADDED)

    def test_no_outputs_in_teacher_notebooks(self):
        for name, policy, old, new in self.pairs():
            with self.subTest(notebook=name):
                self.assertEqual([c["id"] for c in new if c["cell_type"] == "code" and (c.get("outputs") or c.get("execution_count"))], [])


if __name__ == "__main__":
    unittest.main()
