"""F-3：Social Connect の教材データ（【教員提供コード】このファイルは編集しなくてよい）

  TINY_GRAPH / TINY_FEATURES     : 手で確かめられる 8 人の無向グラフと、各人の興味・技能（架空）
  make_social_graph(n, seed, communities) : 架空のネットワーク（コミュニティ内は接続しやすい、という仮定。Synthetic data）
  add_edge(graph, u, v)          : 無向のエッジを加える（自己ループと重複は加えない）
  simulate_network_growth(graph, features, recommend, steps, k, seed, evaluate) : 推薦によるネットワークの成長（選択課題 Network Quest）

グラフは {ノード: 隣接ノードの集合} の辞書（無向。u の集合に v があれば、v の集合にも u がある）。
推薦されたことと、接続が成立したこと（受諾）は別。受諾は「興味が近いほど受け入れやすい」という教育用の仮定の確率で決まる。
接続の数が多いことは、現実の人間関係の質や幸福とは同じではない。
"""

import copy
import random

TINY_GRAPH = {
    "u1": {"u2", "u3"}, "u2": {"u1", "u3"}, "u3": {"u1", "u2", "u4"}, "u4": {"u3", "u5"},
    "u5": {"u4", "u6"}, "u6": {"u5"}, "u7": {"u8"}, "u8": {"u7"},
}
TINY_FEATURES = {
    "u1": {"python", "web", "music"}, "u2": {"python", "ai", "music"}, "u3": {"design", "web"},
    "u4": {"security", "network"}, "u5": {"network", "cloud"}, "u6": {"business", "design"},
    "u7": {"python", "ai"}, "u8": {"ai", "math"},
}
TOPICS = ["python", "web", "ai", "data", "design", "security", "network", "cloud", "business", "music", "games", "math"]


def add_edge(graph, u, v):
    if u == v or v in graph[u]:
        return False
    graph[u].add(v)
    graph[v].add(u)
    return True


def make_social_graph(n=60, seed=0, communities=4, p_in=0.15, p_out=0.01):
    """架空のネットワーク。(graph, features, community_of)。同じコミュニティは確率 p_in、違うと p_out で接続（仮定）"""
    rng = random.Random(f"social-{seed}")
    nodes = [f"v{i:03d}" for i in range(n)]
    community_of = {v: i % communities for i, v in enumerate(nodes)}
    base_topics = {c: rng.sample(TOPICS, 3) for c in range(communities)}
    features = {}
    for v in nodes:
        own = set(rng.sample(base_topics[community_of[v]], 2))
        own |= set(rng.sample(TOPICS, rng.randint(0, 2)))
        features[v] = own
    graph = {v: set() for v in nodes}
    for i, u in enumerate(nodes):
        for v in nodes[i + 1:]:
            p = p_in if community_of[u] == community_of[v] else p_out
            if rng.random() < p:
                add_edge(graph, u, v)
    return graph, features, community_of


def acceptance_probability(features, u, v):
    """接続リクエストの受諾確率（教育用の仮定）：0.2 ＋ 0.6 × 興味の Jaccard 係数"""
    a, b = features[u], features[v]
    union = a | b
    return 0.2 + 0.6 * (len(a & b) / len(union) if union else 0.0)


def simulate_network_growth(graph, features, recommend, steps=5, k=2, seed=0, evaluate=None):
    """推薦によるネットワークの成長。recommend(graph, u, k) → [(候補, スコア)]（学生の関数を包んで渡す）

    各ステップで、すべてのノードが上位 k 人に接続リクエストを送り、受諾確率で接続が成立する。拒否された相手は記録し、再び推薦しない。
    graph はコピーしてから変更する（元のグラフは変えない）。evaluate があれば各ステップの評価を記録する。
    乱数は「ステップ・送信者・相手」ごとに決まるので、推薦の方法が違っても、同じ組の受諾の乱数は同じ（Common Random Numbers）。
    """
    g = copy.deepcopy(graph)
    rejected = {v: set() for v in g}
    history = [] if evaluate is None else [evaluate(g)]
    for step in range(steps):
        for u in sorted(g):
            for v, _ in recommend(g, u, k, rejected[u]):
                draw = random.Random(f"{seed}-{step}-{min(u, v)}-{max(u, v)}").random()
                if draw < acceptance_probability(features, u, v):
                    add_edge(g, u, v)
                else:
                    rejected[u].add(v)
        if evaluate is not None:
            history.append(evaluate(g))
    return g, history
