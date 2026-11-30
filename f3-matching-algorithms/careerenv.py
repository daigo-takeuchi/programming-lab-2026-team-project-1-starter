"""F-3：Career Match の教材データ（【教員提供コード】このファイルは編集しなくてよい）

  load_onet_profiles()        : O*NET 31.0（CC BY 4.0）の IT 系 12 職業 × 25 技能の水準（Level、0〜7）と重要度（Importance、1〜5）
  make_jobs(n, seed)          : 職業の技能プロフィールをもとにした**架空の求人**（Synthetic data。実在の求人・採用の結果ではない）
  make_seekers(n, seed)       : 架空の求職者（技能の水準、希望する最大の労働時間）
  is_eligible(seeker, job)    : Hard constraint の確認（必須技能の水準を満たし、労働時間が希望の範囲内）
  learn_skill(seeker, skill, amount) : 技能を学んだ後の求職者（新しい辞書を返す）
  job_preferences(seekers, jobs) / seeker_preferences(...) : 多対一マッチング（選択課題）用の希望順位の例

■ 技能の水準と必須条件（教育用の仮定）
  求人の技能プロフィール = 元の職業の Level（重要度が 3.0 以上の技能だけ）に、求人ごとの小さな差（±0.5）を加えたもの。
  必須技能 = 重要度が上位 3 つの技能。必須水準 = その技能の Level − 0.5（求人ごとの仮定）。
  性別・年齢・家族構成など、職務と関係のない属性は使わない。実在の人物の採用判断には使わない。

出典：This file uses information from the O*NET 31.0 Database by the U.S. Department of Labor,
Employment and Training Administration (USDOL/ETA). Used under the CC BY 4.0 license. O*NET is a trademark of USDOL/ETA.
（data/career/onet_it_skills_31_0.csv は、元の transferable_skills.csv から 12 職業を抜き出したもの。変更点は data/dataset_sources.md）
"""

import csv
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data" / "career" / "onet_it_skills_31_0.csv"
IMPORTANCE_MIN = 3.0


def load_onet_profiles():
    """{soc_code: {"occupation", "level": {技能: 水準}, "importance": {技能: 重要度}}}"""
    out = {}
    for r in csv.DictReader(open(DATA, encoding="utf-8")):
        occ = out.setdefault(r["soc_code"], {"occupation": r["occupation"], "level": {}, "importance": {}})
        key = "level" if r["scale_id"] == "LV" else "importance"
        occ[key][r["skill"]] = float(r["value"])
    return out


def make_jobs(n=24, seed=0):
    """架空の求人のリスト。{"job_id", "soc_code", "occupation", "skills", "required", "hours", "capacity"}"""
    rng = random.Random(f"jobs-{seed}")
    profiles = load_onet_profiles()
    codes = sorted(profiles)
    jobs = []
    for i in range(n):
        code = codes[i % len(codes)]
        prof = profiles[code]
        skills = {s: round(max(0.0, lv + rng.uniform(-0.5, 0.5)), 2)
                  for s, lv in prof["level"].items() if prof["importance"].get(s, 0) >= IMPORTANCE_MIN}
        top = sorted(skills, key=lambda s: (-prof["importance"][s], s))[:3]
        jobs.append({"job_id": f"J{i + 1:03d}", "soc_code": code, "occupation": prof["occupation"], "skills": skills,
                     "required": {s: round(max(0.0, skills[s] - 0.5), 2) for s in top},
                     "hours": rng.choice([35, 40, 40, 45, 50]), "capacity": rng.choice([0, 1, 1, 2, 3])})
    return jobs


def make_seekers(n=30, seed=0):
    """架空の求職者のリスト。{"seeker_id", "background", "skills": {技能: 水準 0〜7}, "max_hours"}

    各求職者は、12 職業のどれか 1 つの技能プロフィールを「これまでの経験」とし、技能ごとに 0.70〜1.15 倍の個人差を掛ける（教育用の仮定）。
    この仮定では、全組合せの約 1 割が Hard constraint を満たす（求人の側は make_jobs）。
    """
    rng = random.Random(f"seekers-{seed}")
    profiles = load_onet_profiles()
    codes = sorted(profiles)
    seekers = []
    for i in range(n):
        code = rng.choice(codes)
        seekers.append({"seeker_id": f"S{i + 1:03d}", "background": code,
                        "skills": {s: round(min(7.0, lv * rng.uniform(0.70, 1.15)), 2)
                                   for s, lv in sorted(profiles[code]["level"].items())},
                        "max_hours": rng.choice([35, 40, 45, 50])})
    return seekers


def is_eligible(seeker, job):
    """Hard constraint：必須技能をすべて必須水準以上で持ち、労働時間が希望の範囲内（スコアの大小とは別に判定する）"""
    return (all(seeker["skills"].get(s, 0.0) >= lv for s, lv in job["required"].items())
            and job["hours"] <= seeker["max_hours"])


def learn_skill(seeker, skill, amount):
    """技能 skill を amount だけ上げた新しい求職者（上限 7、元の辞書は変えない）"""
    new = {**seeker, "skills": dict(seeker["skills"])}
    new["skills"][skill] = round(min(7.0, new["skills"].get(skill, 0.0) + amount), 2)
    return new
