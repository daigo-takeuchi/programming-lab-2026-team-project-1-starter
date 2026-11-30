"""F-3：参加者（Agent）データと公開統計の読み込み・生成（【教員提供コード】このファイルは編集しなくてよい）

  load_participants(path)            : 参加者の JSON を読み込み、検証して (group_a, group_b) を返す
  validate_participants(people)      : 参加者のリストの問題点のリスト（なければ []）
  generate_population(n_a, n_b, seed): 実験用の架空の参加者を作る（同じ引数なら毎回同じ。Synthetic data）
  load_public_table(name)            : data/public_statistics/ の公開統計（加工済みの CSV）を読む
  wage_reference(age)                : 年齢に対応する賃金構造基本統計調査の所定内給与額（万円/月、男女計・学歴計）
  generate_choice_data(n_people, seed): 相互選択の予測（選択課題）用の、スピードデート形式の架空のデータ
  load_speed_dating_csv(path)        : （任意）利用条件を確認したうえで各自が用意した Speed Dating の CSV を読む

■ データの 3 種類（README と data/README.md を参照）
  A：公開統計（加工して同梱）　B：実際の相互選択の研究データ（同梱しない）　C：Synthetic data（このファイルで生成）
  Synthetic data は実在の人物ではない。属性の分布・相関は教育用の仮定（generate_population の説明を参照）。
  Group A・B はアルゴリズム上の区分で、性別や性的指向を意味しない。

このファイルには、学生が実装する適合性・希望順位・マッチングの処理は書いていない。
"""

import csv
import json
import random
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
TINY_PARTICIPANTS = DATA_DIR / "tiny" / "participants_tiny.json"
PUBLIC_TABLES = {"wage_by_age_2025", "household_expenses_2025", "time_use_2021"}
INTERESTS = ["hiking", "cooking", "photography", "music", "travel", "games", "reading", "gardening", "movies",
             "art", "running", "coffee", "fishing", "programming", "sports", "volunteering"]
LIFESTYLE_KEYS = ["morning", "social", "tidy"]
VALUE_KEYS = ["family", "career", "adventure"]
WEIGHT_KEYS = ["interest", "lifestyle", "values", "age"]
COOPERATION_POLICIES = ["equal", "time_aware", "fairness"]


def _is_number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def validate_participants(people):
    """参加者のリストの問題点（日本語の説明）のリスト。問題がなければ []"""
    problems = []
    ids = [p.get("id") for p in people]
    if len(set(ids)) != len(ids):
        problems.append("ID が重複しています")
    groups = {p.get("id"): p.get("group") for p in people}
    for p in people:
        pid = p.get("id")
        if p.get("group") not in ("A", "B"):
            problems.append(f"{pid}：group は A か B")
        if not isinstance(p.get("age"), int) or isinstance(p.get("age"), bool):
            problems.append(f"{pid}：age は整数")
        if not isinstance(p.get("interests"), list):
            problems.append(f"{pid}：interests はリスト")
        for key in ("lifestyle", "values"):
            block = p.get(key)
            if not isinstance(block, dict) or not all(_is_number(v) and 0 <= v <= 1 for v in block.values()):
                problems.append(f"{pid}：{key} は 0〜1 の数の辞書")
        pref = p.get("preferences", {})
        weights = pref.get("weights", {})
        if set(weights) != set(WEIGHT_KEYS) or not all(_is_number(w) and w >= 0 for w in weights.values()) \
                or abs(sum(weights.values()) - 1) > 1e-6:
            problems.append(f"{pid}：weights は {WEIGHT_KEYS} の 0 以上の重みで、合計 1")
        rng = pref.get("age_range")
        if not (isinstance(rng, list) and len(rng) == 2 and rng[0] <= rng[1]):
            problems.append(f"{pid}：age_range は [下限, 上限]")
        if not (_is_number(pref.get("min_score")) and 0 <= pref["min_score"] <= 1):
            problems.append(f"{pid}：min_score は 0〜1")
        for c in p.get("acceptable_candidates", []):
            if c not in groups:
                problems.append(f"{pid}：候補 {c} は存在しません")
            elif groups[c] == p.get("group"):
                problems.append(f"{pid}：候補 {c} は同じグループです")
    return problems


def load_participants(path=TINY_PARTICIPANTS):
    """JSON を読み込んで検証し、(group_a, group_b) を返す（ID の昇順）。問題があれば ValueError"""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    people = data["participants"]
    problems = validate_participants(people)
    if problems:
        raise ValueError("参加者データの問題: " + "; ".join(problems))
    group_a = sorted((p for p in people if p["group"] == "A"), key=lambda p: p["id"])
    group_b = sorted((p for p in people if p["group"] == "B"), key=lambda p: p["id"])
    return group_a, group_b


def load_public_table(name):
    """data/public_statistics/<name>.csv を辞書のリストで返す（整数・小数は数に変換、空欄は None。time_h_mm は「時間.分」の表記なので計算には minutes_per_day を使う）"""
    if name not in PUBLIC_TABLES:
        raise ValueError(f"name は {sorted(PUBLIC_TABLES)} のどれか")
    rows = list(csv.DictReader(open(DATA_DIR / "public_statistics" / f"{name}.csv", encoding="utf-8")))
    out = []
    for r in rows:
        row = {}
        for k, v in r.items():
            if v == "":
                row[k] = None
            else:
                for convert in (int, float, str):
                    try:
                        row[k] = convert(v)
                        break
                    except ValueError:
                        continue
        out.append(row)
    return out


def wage_reference(age):
    """年齢 age に対応する年齢階級の所定内給与額（万円/月、額面、男女計・学歴計、令和7年賃金構造基本統計調査）"""
    for r in load_public_table("wage_by_age_2025"):
        lo = r["age_min"] if r["age_min"] is not None else 0
        hi = r["age_max"] if r["age_max"] is not None else 200
        if lo <= age <= hi:
            return r["monthly_scheduled_earnings_man_yen"]
    raise ValueError(f"age {age} に対応する年齢階級がありません")


def generate_population(n_a, n_b, seed=0, net_ratio=0.78, acceptable_rate=1.0):
    """実験用の架空の参加者を作る（Synthetic data。同じ引数なら毎回同じ）

    - 年齢は 22〜39 歳の一様分布（教育用の仮定）。
    - 手取りの月収 = 年齢階級の所定内給与額（公開統計、男女計） × net_ratio（手取りの割合の目安、教育用の仮定）
      × 個人差（0.8〜1.25 の一様分布、仮定）。性別などの属性で決めない。
    - values.career が高い人ほど仕事の時間（work_hours）が長く、月収が少し高くなるように相関をつけている（教育用の仮定）。
    - 25% の人を非正規雇用（employment_type = "non_regular"、手取りは上の値の 65%）とする（教育用の仮定。元の統計は一般労働者だけ）。
    - acceptable_rate < 1 なら、各人が「会ってみてもよい」候補をその割合だけ無作為に選ぶ。
    """
    if n_a < 0 or n_b < 0:
        raise ValueError("人数は 0 以上")
    rng = random.Random(seed)
    people = []
    for group, n in (("A", n_a), ("B", n_b)):
        for i in range(n):
            age = rng.randint(22, 39)
            values = {k: round(rng.random(), 2) for k in VALUE_KEYS}
            raw_w = [rng.random() + 0.2 for _ in WEIGHT_KEYS]
            weights = [round(w / sum(raw_w), 3) for w in raw_w]
            weights[-1] = round(1 - sum(weights[:-1]), 3)
            work_hours = round(38 + 16 * values["career"] + rng.uniform(-4, 4), 1)
            income = round(wage_reference(age) * 10_000 * net_ratio * rng.uniform(0.8, 1.25) * (0.9 + 0.2 * values["career"]))
            employment = "non_regular" if rng.random() < 0.25 else "regular"
            if employment == "non_regular":
                income = round(income * 0.65)
            people.append({
                "id": f"{group}{i + 1:04d}", "group": group, "age": age,
                "interests": sorted(rng.sample(INTERESTS, rng.randint(2, 5))),
                "lifestyle": {k: round(rng.random(), 2) for k in LIFESTYLE_KEYS},
                "values": values,
                "preferences": {"weights": dict(zip(WEIGHT_KEYS, weights)),
                                "age_range": [max(18, age - rng.randint(3, 8)), age + rng.randint(3, 8)],
                                "min_score": round(rng.uniform(0.2, 0.5), 2)},
                "life": {"monthly_net_income": income, "work_hours": work_hours, "skill": round(rng.random(), 2),
                         "employment_type": employment,
                         "cooperation_policy": rng.choice(COOPERATION_POLICIES)},
            })
    others = {"A": [p["id"] for p in people if p["group"] == "B"], "B": [p["id"] for p in people if p["group"] == "A"]}
    if acceptable_rate < 1.0:
        for p in people:
            pool = others[p["group"]]
            p["acceptable_candidates"] = sorted(rng.sample(pool, round(len(pool) * acceptable_rate)))
    group_a = [p for p in people if p["group"] == "A"]
    group_b = [p for p in people if p["group"] == "B"]
    return group_a, group_b


def generate_choice_data(n_people=60, seed=0, partners_per_person=8):
    """相互選択の予測（選択課題 L3-1）用の架空のデータ。スピードデート形式（Synthetic data。実在の研究データではない）

    各行 = 1 人（person）が 1 人の相手（partner）に会った記録：
      person_id, partner_id, interest_sim, value_sim, age_gap, liked（person が相手を選んだら 1）, mutual（両方が選んだら 1）
    liked はロジスティックモデル（教育用の仮定）で乱数から作る。予測の練習用で、現実の選択の仕組みを表すものではない。
    """
    rng = random.Random(f"choice-{seed}")
    people = [{"id": f"P{i:03d}", "values": [rng.random() for _ in range(3)], "interests": set(rng.sample(INTERESTS, 4)),
               "age": rng.randint(20, 35), "pickiness": rng.uniform(-1.0, 1.0)} for i in range(n_people)]
    rows, liked = [], {}
    import math
    for i, p in enumerate(people):
        partners = rng.sample([q for q in people if q is not p], min(partners_per_person, n_people - 1))
        for q in partners:
            interest_sim = len(p["interests"] & q["interests"]) / len(p["interests"] | q["interests"])
            value_sim = 1 - sum(abs(a - b) for a, b in zip(p["values"], q["values"])) / 3
            age_gap = abs(p["age"] - q["age"])
            z = -1.0 + 2.5 * interest_sim + 2.0 * value_sim - 0.15 * age_gap - p["pickiness"]
            liked[(p["id"], q["id"])] = 1 if rng.random() < 1 / (1 + math.exp(-z)) else 0
            rows.append({"person_id": p["id"], "partner_id": q["id"], "interest_sim": round(interest_sim, 4),
                         "value_sim": round(value_sim, 4), "age_gap": age_gap})
    for r in rows:
        r["liked"] = liked[(r["person_id"], r["partner_id"])]
        back = liked.get((r["partner_id"], r["person_id"]))
        r["mutual"] = None if back is None else int(r["liked"] == 1 and back == 1)
    return rows


SPEED_DATING_REQUIRED = ["iid", "pid", "wave", "dec", "dec_o", "match"]


def load_speed_dating_csv(path):
    """（任意・発展）各自が**利用条件を確認したうえで**用意した Speed Dating の CSV を読み込む

    この教材にはデータを同梱していない（再配布の条件を確認できなかったため。data/optional/README.md）。
    最低限 SPEED_DATING_REQUIRED の列が必要。dec_o・match は「相手の決定・結果」なので、**予測の説明変数に使わない**（目的変数側）。
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"{path} がありません（この教材には同梱していません。data/optional/README.md を読む）")
    with open(path, encoding="utf-8", errors="replace", newline="") as f:
        rows = list(csv.DictReader(f))
    missing = [c for c in SPEED_DATING_REQUIRED if rows and c not in rows[0]]
    if missing:
        raise ValueError(f"必要な列がありません: {missing}")
    return rows
