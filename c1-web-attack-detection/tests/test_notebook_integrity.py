# C-1：v1.3（Visual Learning Edition）の Notebook が、直前の正式版 v1.2 から「許可した変更」だけであることのテスト。
# Phase 1.6b で追加（教員承認 C-3）。基準は editions/ に保存した v1.2 の入力（Git の blob と同じ内容）。
# 許可リストを広げるときは、教員の承認と Colab 実機での再確認が必要（notebook_integrity_policy の N8）。
import ast
import json
import unittest
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
EDITIONS = json.loads((PROJECT_DIR / "editions" / "EDITIONS.json").read_text(encoding="utf-8"))

POLICY = {
    "C1_cybersecurity_starter.ipynb": {
        "changed": {"cell-011": "日本語フォント", "cell-028": "表の表示", "cell-032": "グラフの関数"},
        "added": ["vl-c1-fig01", "vl-c1-tab01", "vl-c1-fig02", "vl-c1-fig03"],
        "display_functions_changed": {"plot_bars", "plot_speed", "show_records"},
        "functions_added": {"_find_japanese_font", "_install_japanese_font_in_colab", "_in_notebook", "_text_width", "show_table"},
    },
    "C1_real_data_extension.ipynb": {
        "changed": {"c1ext-005": "日本語フォント", "c1ext-006": "表の表示", "c1ext-007": "グラフの関数"},
        "added": ["vl-c1-rfig01", "vl-c1-rfig02", "vl-c1-rtab01"],
        "display_functions_changed": {"plot_bars", "plot_speed", "show_records"},
        "functions_added": {"_find_japanese_font", "_install_japanese_font_in_colab", "_in_notebook", "_text_width", "show_table"},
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
            base_path = PROJECT_DIR / EDITIONS["editions"]["1.2"]["inputs"][name]["path"]
            yield name, policy, load(base_path), load(PROJECT_DIR / name)

    def test_baseline_is_the_recorded_v12_input(self):
        for name, _, _, _ in self.pairs():
            item = EDITIONS["editions"]["1.2"]["inputs"][name]
            self.assertEqual(item["source"], "frozen")
            self.assertTrue(item["git"]["blob"])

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
                self.assertTrue(student, "学生実装のセルが見つからない")
                for cell in student:
                    self.assertNotIn(cell["id"], policy["changed"])
                    self.assertEqual(source(new_by_id[cell["id"]]), source(cell), cell["id"])

    def test_todo_and_stub_counts_unchanged(self):
        # （TODO の数, 未実装のひな形の文字列の数）。ひな形の文字列は説明のセルにも 1 回ずつ出てくる（v1.2 と同じ）
        expected = {"C1_cybersecurity_starter.ipynb": (33, 34), "C1_real_data_extension.ipynb": (3, 4)}
        for name, policy, old, new in self.pairs():
            count = lambda cells, word: sum(source(c).count(word) for c in cells if c["cell_type"] == "code")
            with self.subTest(notebook=name):
                self.assertEqual((count(old, "TODO"), count(old, STUB)), expected[name])
                self.assertEqual((count(new, "TODO"), count(new, STUB)), expected[name])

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
