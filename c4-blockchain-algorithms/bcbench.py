"""C-4：実行時間の測定・PoW 実験の集計・Merkle Tree の理論値（【教員提供コード】このファイルは編集しなくてよい）

  timed(func, *args, repeat=5)          : (最後の結果, 実行時間の中央値[秒])
  timed_with_setup(setup, func, repeat) : 毎回 setup() で作ったデータに func を実行し、func の時間だけの中央値（準備の時間を含めない）
  summarize(values)                     : 平均・中央値・標準偏差・最小・最大・四分位範囲
  print_table(rows, columns)            : dict のリストを表にして表示する
  run_mining_experiment(...)            : 学生の mine_block を使って、難易度ごとに PoW を試し、集計する
  merkle_theory(n)                      : Merkle Tree（N が 2 のべき乗）の高さ・ノード数・ハッシュ計算回数の理論値

測定のルール:
  - 測りたい処理だけを測る。データの生成・表示・print の時間は含めない。複数回測って中央値を使う。
  - 結果が正しいことを確かめてから、速さを比べる。PC・Python のバージョン・測定日を記録する。
"""

import random
import statistics
import time

try:
    import visual_style      # 表の表示（Notebook では HTML の表）。計算・測定には使わない
except ImportError:
    visual_style = None

import bcdata

MAX_EXPERIMENT_ATTEMPTS = 1_000_000      # 1 回のマイニングの試行回数の上限（これより大きい値は受け付けない）


def timed(func, *args, repeat=5, **kwargs):
    """func(*args) を repeat 回実行して、(最後の結果, 実行時間の中央値[秒]) を返す"""
    if repeat < 1:
        raise ValueError("repeat は 1 以上にしてください")
    times, result = [], None
    for _ in range(repeat):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        times.append(time.perf_counter() - start)
    return result, statistics.median(times)


def timed_with_setup(setup, func, repeat=5):
    """毎回 data = setup() を作ってから func(data) の時間だけを測り、中央値[秒] を返す（setup の時間は含めない）"""
    if repeat < 1:
        raise ValueError("repeat は 1 以上にしてください")
    times = []
    for _ in range(repeat):
        data = setup()
        start = time.perf_counter()
        func(data)
        times.append(time.perf_counter() - start)
    return statistics.median(times)


def summarize(values):
    """数のリストの要約（平均・中央値・標準偏差（n − 1 で割る標本標準偏差）・最小・最大・四分位範囲）"""
    values = list(values)
    if not values:
        raise ValueError("値がありません")
    q = statistics.quantiles(values, n=4, method="inclusive") if len(values) >= 2 else [values[0]] * 3
    return {"n": len(values), "mean": statistics.mean(values), "median": statistics.median(values),
            "stdev": statistics.stdev(values) if len(values) >= 2 else 0.0,
            "min": min(values), "max": max(values), "iqr": q[2] - q[0]}


def print_table(rows, columns=None):
    """dict のリストを表として表示する（小数は 4 桁）"""
    if not rows:
        print("（結果がありません）")
        return
    columns = list(columns or rows[0].keys())

    def fmt(v):
        if isinstance(v, float):
            return f"{v:.4f}"
        if isinstance(v, int) and not isinstance(v, bool):
            return f"{v:,}"
        return "-" if v is None else str(v)

    if visual_style is not None:      # 値の書式（fmt）は同じ。全角の幅をそろえ、Notebook では HTML の表にする
        visual_style.show_table(columns, [[fmt(row.get(c)) for c in columns] for row in rows])
        return
    table = [columns] + [[fmt(row.get(c)) for c in columns] for row in rows]
    widths = [max(len(r[i]) for r in table) for i in range(len(columns))]
    for i, r in enumerate(table):
        print("  ".join(v.rjust(w) for v, w in zip(r, widths)))
        if i == 0:
            print("  ".join("-" * w for w in widths))


def run_mining_experiment(mine_func, block_factory, difficulties, trials, max_attempts, seed=0):
    """難易度ごとに trials 回マイニングを試し、結果を集計する（mine_func は学生の mine_block）

    block_factory(trial_seed) : 試行ごとに内容の違うブロックを作る関数（seed + 試行番号を渡す）
    戻り値：難易度ごとの行（dict）のリスト
      successes           成功数（max_attempts 以内に見つかった試行の数）
      success_rate        成功した割合
      total_attempts      打ち切りも含めた総試行回数
      censored            打ち切り（max_attempts に達して見つからなかった）回数。**「解がない」という意味ではない**
      mean_attempts_ok    成功した試行だけの試行回数の平均（打ち切りがあると小さめにかたよる）
      estimated_expected  総試行回数 ÷ 成功数（打ち切りも含めた推定値。成功 0 なら None）
      theory_expected     理論上の期待試行回数 16^d
      hashes_per_sec      総試行回数 ÷ 総時間
    """
    if not isinstance(max_attempts, int) or not 1 <= max_attempts <= MAX_EXPERIMENT_ATTEMPTS:
        raise ValueError(f"max_attempts は 1〜{MAX_EXPERIMENT_ATTEMPTS:,} の整数にしてください")
    if not isinstance(trials, int) or trials < 1:
        raise ValueError("trials は 1 以上の整数にしてください")
    rows = []
    for d in difficulties:
        if not isinstance(d, int) or not 0 <= d <= bcdata.SAFE_DIFFICULTY:
            raise ValueError(f"この関数で試せる難易度は 0〜{bcdata.SAFE_DIFFICULTY} です（{d!r}）。それより大きい難易度は理論値で考えてください")
        attempts_ok, total_attempts, total_time, censored = [], 0, 0.0, 0
        for t in range(trials):
            block = block_factory(seed + t)
            result = mine_func(block, d, max_attempts)
            total_attempts += result["attempts"]
            total_time += result["elapsed"]
            if result["success"]:
                attempts_ok.append(result["attempts"])
            else:
                censored += 1
        ok = len(attempts_ok)
        rows.append({
            "difficulty": d, "trials": trials, "successes": ok, "success_rate": ok / trials, "censored": censored,
            "total_attempts": total_attempts,
            "mean_attempts_ok": statistics.mean(attempts_ok) if ok else None,
            "median_attempts_ok": statistics.median(attempts_ok) if ok else None,
            "sd_attempts_ok": statistics.stdev(attempts_ok) if ok >= 2 else None,
            "estimated_expected": total_attempts / ok if ok else None,
            "theory_expected": 16 ** d,
            "total_seconds": total_time,
            "hashes_per_sec": total_attempts / total_time if total_time > 0 else None,
        })
    return rows


def random_block_factory(create_genesis, create_block, tx_per_block=3):
    """run_mining_experiment 用：seed ごとに取引の内容が違う、index 1 のブロックを作る関数を返す（学生の関数を使う）"""
    genesis = create_genesis()

    def factory(trial_seed):
        txs = bcdata.generate_transactions(tx_per_block, seed=trial_seed, start_id=random.Random(trial_seed).randint(1, 90000))
        return create_block(genesis, txs, bcdata.block_timestamp(1))
    return factory


def merkle_theory(n):
    """Merkle Tree（N が 2 のべき乗の完全二分木）の理論値。ハッシュ計算の「回数」で、1 回の時間はデータの長さによる

    hashes_build = 2N − 1（葉 N ＋ 内部ノード N − 1）、hashes_verify_proof = 1 + log2 N（葉 1 ＋ 兄弟と組み合わせる log2 N）、
    hashes_update = 1 + log2 N（既存の木を保持しているとき、1 件の葉から Root まで）。
    N が 2 のべき乗でない場合は奇数個の段の処理規則で回数が変わるので、この関数は ValueError にする。
    """
    if not isinstance(n, int) or n < 1 or n & (n - 1):
        raise ValueError("N は 1, 2, 4, 8, ...（2 のべき乗）にしてください")
    height = n.bit_length() - 1
    return {"n": n, "height": height, "leaves": n, "internal_nodes": n - 1, "total_nodes": 2 * n - 1,
            "hashes_build": 2 * n - 1, "proof_hashes": height, "hashes_verify_proof": 1 + height, "hashes_update": 1 + height,
            "hashes_verify_all": 2 * n - 1, "proof_bytes": 32 * height}
