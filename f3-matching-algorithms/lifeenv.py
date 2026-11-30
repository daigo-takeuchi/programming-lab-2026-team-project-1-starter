"""F-3：Life Quest のシミュレーション環境（【教員提供コード】このファイルは編集しなくてよい）

■ 単位（混ぜない）
  お金：**円**（整数）、**1 か月あたり**。時間：**時間（h）**、**1 週間あたり**。シミュレーションの 1 期 = 1 か月。
  （1 か月の家計と 1 週間の時間を同じ期で扱うのは、「その月の典型的な 1 週間」を表すという簡略化）

■ 世帯の条件（conditions、辞書）
  income_a, income_b         : 2 人の手取りの月収（円/月）
  essential, discretionary   : 必要な支出・裁量的な支出（円/月）
  extra_expense              : 予期しない支出など、その月だけの追加の支出（円/月）
  work_a, work_b             : 通勤を含む仕事の時間（h/週）
  free_loss_a, free_loss_b   : 病気などで使えなくなった時間（h/週）
  task_hours                 : 家事・育児・介護などの必要な作業の時間（h/週）
  rest_target                : 1 人あたりの最低限の休息の時間（h/週。睡眠・身の回りとは別）

■ 公開統計で校正した値と、教育用の仮定（docs と data/README.md に一覧）
  SLEEP_H・CARE_H・TASK_H_PER_PERSON・REST_TARGET_H・LEISURE_TARGET_H：社会生活基本調査（令和3年、10 歳以上の総数・週全体の平均）
  ESSENTIAL・DISCRETIONARY：家計調査（2025 年、二人以上の世帯・世帯主 34 歳以下）を 2 人分に換算（平方根の等価尺度、という仮定）
  NET_RATIO（手取りの割合）、イベントの確率・大きさ、外部支援の価格、生活機能 W の定義：**教育用の仮定**（実測の根拠はない）

■ 主な関数（学生の関数を引数で受け取るものは、その関数を中で使う）
  make_household(agent_a, agent_b, savings)     : 2 人の Agent から世帯を作る
  free_hours(conditions)                        : 作業に使える時間 (free_a, free_b)（h/週）
  apply_strategy(conditions, base, strategy)    : 戦略（貯蓄・支出の調整・外部支援）を条件に反映 → (新しい条件, 情報)
  choose_policy(strategy, free_a, free_b)       : その月の分担の方針（equal・time_aware・fairness）
  make_record(t, conditions, base, allocation, budget, free_a, free_b, policy) : 1 か月の記録（生活機能 W を含む）
  generate_events(seed, months, profile)        : 外生的なイベントの列を**先に**作る（戦略に関係なく同じ列を使う）
  make_scenarios(n, months, seed)               : モンテカルロ用の (世帯, イベントの列) のリスト（Common Random Numbers）
  STRATEGIES / ALLOCATION_STRATEGIES            : 比較する戦略
  simulate_career(...)                          : キャリアのモデル（実験 3）。学生の update_household_budget・apply_life_event を使う

このファイルには、学生が実装する家計の更新・イベントの適用・分担・シミュレーション・レジリエンスの処理は書いていない。
"""

import copy
import math
import random

import matchdata

HOURS_PER_WEEK = 168.0
WEEKS_PER_MONTH = 52 / 12

# ---- 社会生活基本調査（令和3年）表1-1 総数・週全体（10 歳以上の平均）から ----
SLEEP_H = round(474 / 60 * 7, 2)                 # 睡眠 7 時間 54 分/日 → 55.3 h/週
CARE_H = round((84 + 99) / 60 * 7, 2)            # 身の回りの用事 1:24 ＋ 食事 1:39 → 21.35 h/週
TASK_H_PER_PERSON = round(130 / 60 * 7, 2)       # 家事関連 2:10/日 → 15.17 h/週（1 人あたりの平均。世帯の作業量の目安）
REST_TARGET_H = round(117 / 60 * 7, 2)           # 休養・くつろぎ 1:57/日 → 13.65 h/週（最低限の休息として確保する、という仮定）
LEISURE_TARGET_H = round((48 + 13 + 10) / 60 * 7, 2)   # 趣味・娯楽 ＋ スポーツ ＋ 交際・付き合い → 8.28 h/週（「自由時間の目安」という仮定）

# ---- 教育用の仮定 ----
NET_RATIO = 0.78                 # 額面の所定内給与に対する手取りの割合の目安（税・社会保険の詳細は扱わない）
SUPPORT_PRICE_PER_H = 2_500      # 外部支援（家事代行など）の 1 時間あたりの費用（円）
ESSENTIAL_CODES = ["food", "housing", "utilities", "medical", "transport_communication", "furniture_household"]
DISCRETIONARY_CODES = ["clothing", "culture_recreation", "other_consumption", "education"]


def _base_expenses():
    rows = [r for r in matchdata.load_public_table("household_expenses_2025") if r["age_group"] == "～34歳"]
    by_code = {r["category_code"]: r["value_man_yen_per_month"] for r in rows}
    size = 3.28                      # 同じ表の世帯人員（～34 歳、二人以上の世帯）
    scale = math.sqrt(2) / math.sqrt(size)   # 2 人分に換算する（平方根の等価尺度 OECD square root scale を使う、という仮定）
    essential = round(sum(by_code[c] for c in ESSENTIAL_CODES) * 10_000 * scale)
    discretionary = round(sum(by_code[c] for c in DISCRETIONARY_CODES) * 10_000 * scale)
    return essential, discretionary


ESSENTIAL, DISCRETIONARY = _base_expenses()
CONDITION_KEYS = ["income_a", "income_b", "essential", "discretionary", "extra_expense", "work_a", "work_b",
                  "free_loss_a", "free_loss_b", "task_hours", "rest_target"]


def make_household(agent_a, agent_b, savings=300_000, task_hours=None):
    """2 人の Agent（life の属性を持つ）から世帯を作る。{"base": 条件, "savings": 円, "members": (ID, ID)}"""
    task = round(2 * TASK_H_PER_PERSON, 2) if task_hours is None else task_hours
    base = {"income_a": agent_a["life"]["monthly_net_income"], "income_b": agent_b["life"]["monthly_net_income"],
            "essential": ESSENTIAL, "discretionary": DISCRETIONARY, "extra_expense": 0,
            "work_a": agent_a["life"]["work_hours"], "work_b": agent_b["life"]["work_hours"],
            "free_loss_a": 0.0, "free_loss_b": 0.0, "task_hours": task, "rest_target": REST_TARGET_H}
    return {"base": base, "savings": savings, "members": (agent_a["id"], agent_b["id"])}


def free_hours(cond):
    """作業（家事など）に使える時間 (free_a, free_b)（h/週）。睡眠・身の回り・仕事・使えない時間・最低限の休息を先に引く。0 未満は 0"""
    fixed = SLEEP_H + CARE_H + cond["rest_target"]
    fa = max(0.0, HOURS_PER_WEEK - fixed - cond["work_a"] - cond["free_loss_a"])
    fb = max(0.0, HOURS_PER_WEEK - fixed - cond["work_b"] - cond["free_loss_b"])
    return round(fa, 4), round(fb, 4)


def in_crisis(cond, base):
    """基準の条件より悪い状態か（収入が少ない・追加の支出・作業が多い・使えない時間がある）"""
    return (cond["income_a"] < base["income_a"] or cond["income_b"] < base["income_b"] or cond["extra_expense"] > 0
            or cond["task_hours"] > base["task_hours"] or cond["free_loss_a"] > 0 or cond["free_loss_b"] > 0
            or cond["essential"] > base["essential"])


def apply_strategy(cond, base, strategy):
    """戦略を条件に反映した新しい条件と、情報 {"crisis", "support_hours", "saved"} を返す（cond は変えない）

    strategy のキー：
      save_rate         平常時に裁量的な支出を減らす割合（その分は自然に貯蓄になる）
      emergency_cut     危機のときに裁量的な支出を減らす割合
      external_support  作業が 2 人の時間を超えるときに使う外部支援の上限（h/週）。費用は extra_expense に加える
    """
    new = dict(cond)
    crisis = in_crisis(cond, base)
    cut = strategy.get("emergency_cut", 0.0) if crisis else strategy.get("save_rate", 0.0)
    new["discretionary"] = round(cond["discretionary"] * (1 - cut))
    support = 0.0
    if strategy.get("external_support", 0) > 0:
        fa, fb = free_hours(new)
        need = max(0.0, new["task_hours"] - fa - fb)
        support = min(strategy["external_support"], need)
        new["task_hours"] = round(new["task_hours"] - support, 4)
        new["extra_expense"] = new["extra_expense"] + round(support * WEEKS_PER_MONTH * SUPPORT_PRICE_PER_H)
    return new, {"crisis": crisis, "support_hours": support}


def choose_policy(strategy, free_a, free_b):
    """その月の分担の方針。strategy["allocation"] が "adaptive" なら、2 人の時間の差が大きい月は time_aware、それ以外は fairness"""
    policy = strategy.get("allocation", "equal")
    if policy != "adaptive":
        return policy
    big, small = max(free_a, free_b), min(free_a, free_b)
    return "time_aware" if big > 0 and small < 0.5 * big else "fairness"


def life_components(cond, base, allocation, budget, free_a, free_b):
    """生活機能 W の 4 つの要素（それぞれ 0〜1）。重みは等しい、という**教育用の仮定**"""
    shortfall = budget["month_shortfall"]
    financial = 1.0 if shortfall <= 0 else max(0.0, 1 - shortfall / max(1, cond["essential"]))
    tasks = 1.0 if cond["task_hours"] <= 0 else max(0.0, 1 - allocation["unmet"] / cond["task_hours"])
    leftover = min(free_a - allocation["a"], free_b - allocation["b"])
    rest = max(0.0, min(1.0, leftover / LEISURE_TARGET_H))
    consumption = 1.0 if base["discretionary"] <= 0 else min(1.0, cond["discretionary"] / base["discretionary"])
    return {"financial": financial, "tasks": tasks, "rest": rest, "consumption": consumption}


def make_record(t, cond, base, allocation, budget, free_a, free_b, policy):
    """1 か月の記録。life_function（W）は 4 要素の平均。個別の指標もすべて残す"""
    comp = life_components(cond, base, allocation, budget, free_a, free_b)
    return {"t": t, "policy": policy, "income_total": cond["income_a"] + cond["income_b"],
            "savings": budget["savings"], "month_shortfall": budget["month_shortfall"],
            "shortfall_total": budget["shortfall_total"], "task_hours": cond["task_hours"],
            "assigned_a": allocation["a"], "assigned_b": allocation["b"], "unmet_hours": allocation["unmet"],
            "leftover_a": round(free_a - allocation["a"], 4), "leftover_b": round(free_b - allocation["b"], 4),
            **{f"w_{k}": round(v, 6) for k, v in comp.items()},
            "life_function": round(sum(comp.values()) / len(comp), 6)}


# ---------------------------------------------------------------------------
# 外生的なイベント（確率・大きさはすべて教育用の仮定）
# ---------------------------------------------------------------------------
EVENT_TYPES = {
    "job_loss_a": "a の失業（失業給付などで手取りの 60% になる、という仮定）",
    "income_cut_b": "b の収入の減少（80% になる）",
    "illness_b": "b の病気・けが（使える時間が 25 h/週 減り、収入が 70% になる）",
    "care_burden": "介護・育児などの作業の増加（+12 h/週）",
    "unexpected_expense": "予期しない支出（1 か月だけ）",
    "price_rise": "物価の上昇（必要な支出が 8% 増える。持続的）",
}
DEFAULT_PROFILE = {"job_loss_a": 0.25, "income_cut_b": 0.2, "illness_b": 0.3, "care_burden": 0.3,
                   "unexpected_expense": 0.5, "price_rise": 0.15}


def make_event(kind, start, duration, size=None):
    """イベントの辞書 {"type", "start", "duration", "multiply", "add"} を作る（duration が None なら持続的）"""
    if kind == "job_loss_a":
        return {"type": kind, "start": start, "duration": duration, "multiply": {"income_a": 0.6}, "add": {}}
    if kind == "income_cut_b":
        return {"type": kind, "start": start, "duration": duration, "multiply": {"income_b": 0.8}, "add": {}}
    if kind == "illness_b":
        return {"type": kind, "start": start, "duration": duration, "multiply": {"income_b": 0.7}, "add": {"free_loss_b": 25.0}}
    if kind == "care_burden":
        return {"type": kind, "start": start, "duration": duration, "multiply": {}, "add": {"task_hours": 12.0}}
    if kind == "unexpected_expense":
        return {"type": kind, "start": start, "duration": 1, "multiply": {}, "add": {"extra_expense": size or 300_000}}
    if kind == "price_rise":
        return {"type": kind, "start": start, "duration": None, "multiply": {"essential": 1.08}, "add": {}}
    raise ValueError(f"知らないイベントの種類: {kind}")


def generate_events(seed, months=36, profile=None, first_start=(6, 18)):
    """外生的なイベントの列を作る（同じ seed なら同じ列。戦略に関係なく、先に作って全戦略に使う）

    少なくとも 1 つのイベントが first_start の範囲で始まる（レジリエンスを測るため）。ほかは profile の確率で起きる。
    """
    rng = random.Random(f"events-{seed}")
    profile = DEFAULT_PROFILE if profile is None else profile
    events = []
    first_kind = rng.choice(["job_loss_a", "illness_b", "care_burden"])
    first = rng.randint(*first_start)
    events.append(make_event(first_kind, first, rng.randint(3, 9)))
    for kind, prob in profile.items():
        if kind == first_kind or rng.random() >= prob:
            continue
        start = rng.randint(first, max(first, months - 2))
        duration = {"job_loss_a": rng.randint(3, 9), "income_cut_b": rng.randint(6, 18), "illness_b": rng.randint(1, 4),
                    "care_burden": rng.randint(6, 24)}.get(kind)
        events.append(make_event(kind, start, duration, size=rng.choice([100_000, 200_000, 400_000])))
    return sorted(events, key=lambda e: (e["start"], e["type"]))


def make_scenarios(n, months=36, seed=0, population=None):
    """モンテカルロ用の [{"household", "events"}] を n 個（同じ seed なら同じ。Common Random Numbers）

    世帯は Synthetic な参加者から 2 人ずつ組にして作り、初期の貯蓄は 0〜60 万円の一様分布（仮定）。
    3 割の世帯は、b が短時間勤務（収入 40%・仕事の時間 50%。学習・育児・介護などの理由を想定した仮定）。
    """
    if population is None:
        group_a, group_b = matchdata.generate_population(n, n, seed=f"pop-{seed}")
    else:
        group_a, group_b = population
    rng = random.Random(f"scen-{seed}")
    scenarios = []
    for i in range(n):
        savings = rng.randrange(0, 600_001, 10_000)
        household = make_household(group_a[i % len(group_a)], group_b[i % len(group_b)], savings=savings)
        if rng.random() < 0.3:
            household["base"]["income_b"] = round(household["base"]["income_b"] * 0.4)
            household["base"]["work_b"] = round(household["base"]["work_b"] * 0.5, 1)
        scenarios.append({"household": household, "events": generate_events(f"{seed}-{i}", months)})
    return scenarios


STRATEGIES = {
    "no_preparation": {"name": "no_preparation", "allocation": "equal"},
    "savings": {"name": "savings", "allocation": "equal", "save_rate": 0.3, "emergency_cut": 0.6},
    "adaptive_sharing": {"name": "adaptive_sharing", "allocation": "adaptive"},
    "external_support": {"name": "external_support", "allocation": "equal", "external_support": 10.0},
    "combined": {"name": "combined", "allocation": "adaptive", "save_rate": 0.3, "emergency_cut": 0.6, "external_support": 10.0},
}
ALLOCATION_STRATEGIES = {p: {"name": p, "allocation": p} for p in ["equal", "time_aware", "fairness", "adaptive"]}


def first_event_start(events):
    return min((e["start"] for e in events), default=None)


# ---------------------------------------------------------------------------
# キャリアのモデル（実験 3。数値はすべて教育用の仮定。1 期 = 1 か月）
# ---------------------------------------------------------------------------
CAREER_STRATEGIES = {
    "income_focus": {"extra_work": 6.0, "study": 0.0, "study_cost": 0, "save_rate": 0.0, "skill_gain": 0.02},
    "skill_up": {"extra_work": 0.0, "study": 6.0, "study_cost": 15_000, "save_rate": 0.0, "skill_gain": 0.12},
    "save_focus": {"extra_work": 0.0, "study": 0.0, "study_cost": 0, "save_rate": 0.4, "skill_gain": 0.02},
    "balanced": {"extra_work": 2.0, "study": 3.0, "study_cost": 7_500, "save_rate": 0.2, "skill_gain": 0.06},
}


def career_events(seed, months=60):
    """キャリアの実験の外生的なイベント（失業 1 回と予期しない支出 1 回。開始月・基準の期間は seed で決まる）"""
    rng = random.Random(f"career-{seed}")
    loss = make_event("job_loss_a", rng.randint(12, months - 12), rng.randint(4, 10))
    expense = make_event("unexpected_expense", rng.randint(6, months - 2), 1, size=rng.choice([100_000, 200_000]))
    return [loss, expense]


def simulate_career(agent, strategy_name, events, months, update_household_budget, apply_life_event, savings=200_000):
    """1 人のキャリアを months か月シミュレーションする。学生の関数を 2 つ使う

    - 技能（skill）は年に strategy の skill_gain だけ増える（上限 1）。12 か月ごとに、手取りの月収が (1 + 0.04 × skill) 倍になる（仮定）。
    - 失業の期間は、その時点の技能で短くなる：round(基準の期間 × (1 − 0.5 × skill))、最低 1 か月（仮定）。
    - 学習（study）と追加の仕事（extra_work）は自由時間を減らす。学習の費用は毎月の追加の支出。
    戻り値：{"final_savings", "shortfall_total", "months_unemployed", "final_income", "final_skill", "mean_free_hours"}
    """
    st = CAREER_STRATEGIES[strategy_name]
    income = round(agent["life"]["monthly_net_income"] * (1 + 0.03 * st["extra_work"] / 6))
    skill = agent["life"]["skill"]
    budget = {"savings": savings, "shortfall_total": 0, "month_balance": 0, "month_shortfall": 0}
    essential = round(ESSENTIAL / math.sqrt(2))   # 1 人分（平方根の等価尺度で 2 人分から換算、という仮定）
    discretionary = round(DISCRETIONARY / math.sqrt(2))
    fixed_events = []
    for e in events:
        e = copy.deepcopy(e)
        if e["type"] == "job_loss_a":
            e["duration"] = max(1, round(e["duration"] * (1 - 0.5 * min(1.0, skill + st["skill_gain"] * e["start"] / 12))))
        fixed_events.append(e)
    months_unemployed, free_total = 0, 0.0
    for t in range(months):
        if t > 0 and t % 12 == 0:
            skill = min(1.0, skill + st["skill_gain"])
            income = round(income * (1 + 0.04 * skill))
        cond = {"income_a": income, "income_b": 0, "essential": essential, "discretionary": discretionary,
                "extra_expense": st["study_cost"], "work_a": agent["life"]["work_hours"] + st["extra_work"], "work_b": 0.0,
                "free_loss_a": st["study"], "free_loss_b": 0.0, "task_hours": TASK_H_PER_PERSON, "rest_target": REST_TARGET_H}
        for e in fixed_events:
            cond = apply_life_event(cond, e, t)
        if cond["income_a"] < income:
            months_unemployed += 1
        spend = round(cond["discretionary"] * (1 - st["save_rate"]))
        budget = update_household_budget(budget, cond["income_a"], cond["essential"], spend, cond["extra_expense"])
        free_total += free_hours(cond)[0]
    return {"final_savings": budget["savings"], "shortfall_total": budget["shortfall_total"],
            "months_unemployed": months_unemployed, "final_income": income, "final_skill": round(skill, 4),
            "mean_free_hours": round(free_total / months, 3)}
