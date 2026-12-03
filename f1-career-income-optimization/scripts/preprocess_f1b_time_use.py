"""【教員用】F-1B：社会生活基本調査（令和3年）第12-1表・第12-2表 → data/f1b/time_use_small.csv

原データ（e-Stat の統計表ファイル。scripts/download_datasets.py で取得）:
  f1b/time_use_2021_husband_with_children.xlsx  第12-1表（子供がいる世帯の夫、夫婦と子供の世帯）
  f1b/time_use_2021_wife_with_children.xlsx     第12-2表（子供がいる世帯の妻、夫婦と子供の世帯）
  表題：共働きか否か，末子の年齢，行動の種類別総平均時間－週全体

処理（docs/preprocessing_policy.md の方針）:
- 単位は原表のまま「分／日（週全体の平均）」。週あたりの時間（× 7 ÷ 60）への変換は**学生が行う**。
- 「総平均時間」は、その行動をしなかった人も含めた平均（行動者平均ではない）。
- 「(再掲)」の行（３歳未満・６歳未満・６～９歳・10～14歳・15歳以上）は is_regrouped = 1 として残す。
  同じ人を二重に数えないよう、合計を作るときは is_regrouped = 0 の行だけを使う。
- 欠損・秘匿の記号は空欄（0 にしない）。標準ライブラリだけで動く。
"""

import sys

from preprocess_common import require_raw, to_number, write_csv
from xlsx_reader import read_xlsx

SOURCES = [
    ("husband", "夫", "f1b/time_use_2021_husband_with_children.xlsx", "12-1"),
    ("wife", "妻", "f1b/time_use_2021_wife_with_children.xlsx", "12-2"),
]
# 原表の列（0 始まり）。行の構成は 1 行目〜9 行目の見出しで確認済み（2026-12-03）
COL_ROW_NO, COL_POP = 10, 11
ACTIVITIES = [  # (出力の列名, 原表の列, 原表の見出し)
    ("sleep", 12, "睡眠"), ("personal_care", 13, "身の回りの用事"), ("meals", 14, "食事"),
    ("commuting", 15, "通勤・通学"), ("work", 16, "仕事"), ("schoolwork", 17, "学業"),
    ("housework", 18, "家事"), ("caring_nursing", 19, "介護・看護"), ("childcare", 20, "育児"),
    ("shopping", 21, "買い物"), ("primary_activities", 32, "１次活動"),
    ("secondary_activities", 33, "２次活動"), ("tertiary_activities", 34, "３次活動"),
]
COL_SAMPLE = 35
STATUS = {  # 原表の見出し → (コード, 表示名)
    "総数": ("all", "総数"),
    "うち夫が有業で妻も有業(共働き)": ("dual_earner", "夫が有業で妻も有業（共働き）"),
    "うち夫も妻も雇用されている人": ("dual_employee", "うち夫も妻も雇用されている"),
    "うち夫が有業で妻が無業": ("husband_only_earner", "夫が有業で妻が無業"),
}
REGROUPED = {"３歳未満", "６歳未満", "６～９歳", "10～14歳", "15歳以上"}
EXPECTED_HEADERS = {12: "睡眠", 16: "仕事", 18: "家事", 19: "介護・看護", 20: "育児", 32: "１次活動"}


def clean(text):
    return text.replace("\n", "").replace(" ", "").replace("　", "").strip()


def parse(spouse_code, spouse, rel_path, table_no):
    sheet = next(iter(read_xlsx(require_raw(rel_path)).values()))
    header = sheet[7]
    for col, name in EXPECTED_HEADERS.items():       # 列の位置がずれていたら止める（推測しない）
        if clean(header[col]) != name:
            raise SystemExit(f"{rel_path}：列 {col} の見出しが「{name}」ではありません: {header[col]!r}")
    rows, status, regrouped = [], None, False
    for r in sheet[10:]:
        if not r or not r[0].startswith("012"):
            if any("再掲" in c for c in r):
                regrouped = True
            continue
        label7, label8, label9 = clean(r[7]).replace("ソウスウ", ""), clean(r[8]), clean(r[9])
        if label7 or label8:
            key = label7 or label8
            if key not in STATUS:
                raise SystemExit(f"{rel_path}：未知の区分 {key!r}")
            status, regrouped, age = STATUS[key], False, "総数"
        else:
            age = label9
        if status is None:
            raise SystemExit(f"{rel_path}：区分の前にデータ行があります")
        row = {"table_no": table_no, "spouse_code": spouse_code, "spouse": spouse,
               "work_status_code": status[0], "work_status": status[1], "youngest_child_age": age,
               "is_regrouped": 1 if (regrouped and age in REGROUPED) else 0,
               "population_thousand": to_number(r[COL_POP])}
        for name, col, _ in ACTIVITIES:
            row[name] = to_number(r[col])
        row.update({"sample_size": to_number(r[COL_SAMPLE]), "unit": "分／日（週全体平均・総平均時間）",
                    "survey_year": 2021, "source": "survey_time_use_2021"})
        rows.append(row)
    return rows


def main():
    rows = []
    for src in SOURCES:
        rows.extend(parse(*src))
    columns = (["table_no", "spouse_code", "spouse", "work_status_code", "work_status", "youngest_child_age",
                "is_regrouped", "population_thousand"] + [a[0] for a in ACTIVITIES]
               + ["sample_size", "unit", "survey_year", "source"])
    write_csv("f1b/time_use_small.csv", columns, rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
