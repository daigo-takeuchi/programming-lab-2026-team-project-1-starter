"""Notebook の Stage 2（研究ルート別のアルゴリズムの実装）。build_notebook.py から呼ぶ（教員用、配布しない）"""


def build(b):
    md, code, task, hints, chapter, stage = b.md, b.code, b.task, b.hints, b.chapter, b.stage
    TEACHER, CHECK, THINK, EXPERIMENT, WRITE, STUB = b.TEACHER, b.CHECK, b.THINK, b.EXPERIMENT, b.WRITE, b.STUB

    stage("Stage 2　研究ルート別のアルゴリズムの実装", """
**選んだルートの章だけが必須**です（選んでいないルートの課題は [未実装] のままでかまいません。動作確認は [未実装] と表示されるだけで、
Run All は止まりません）。比較実験は Stage 3 で行います。

| 章 | ルート | 必須の関数 |
| --- | --- | --- |
| 第2A章 | A：Language Intelligence | levenshtein_distance・build_tfidf_index・cosine_similarity・retrieve_command（発展：compare_llm_outputs） |
| 第2B章 | B：Planning Intelligence | template_plan・astar_plan・nearest_neighbor_task_order・exhaustive_task_order（発展：dp_task_order・two_opt_task_order） |
| 第2E章 | E：Motor Control Intelligence | plant_step・pid_step・lqr_step・evaluate_controller ＋ 第2N章 |
| 第2N章 | **E・F 共通** | ann_forward・lif_step・decode_spikes・snn_step |
| 第2F章 | F：Neuromorphic Computing | 第2N章 ＋ rnn_step・event_driven_synapse・estimate_operation_count |
""")

    # ==================================================================
    # Route A
    # ==================================================================
    chapter("第2A.1章　編集距離（Route A）", "Route A の必須", "normalize_command", "動的計画法・O(mn)", "動作確認", "距離", "第2A.2章")
    md("""
文字列 a を b に変えるのに必要な、**1 文字の挿入・削除・置換**の最小回数です（隣どうしの入れ替えは 2 回と数える）。
`D[i][j]` = 「a の先頭 i 文字」を「b の先頭 j 文字」に変える最小回数：`D[i][0] = i`、`D[0][j] = j`、
`D[i][j] = min(D[i-1][j] + 1（削除）, D[i][j-1] + 1（挿入）, D[i-1][j-1] + (a[i-1] != b[j-1])（置換・一致）)`。
時間 **O(mn)**、表全体を持つと空間 O(mn)、直前の行だけなら O(min(m, n))。
""")
    task(2, "F5-A1 levenshtein_distance", "動的計画法", f'''
def levenshtein_distance(a, b):
    """Levenshtein 距離（挿入・削除・置換をそれぞれ 1 回と数える）。日本語も 1 文字ずつ数える

    例     levenshtein_distance("kitten", "sitting") → 3
    計算量 時間 O(mn)、空間 O(mn) または O(min(m, n))（考察：命令候補 N 件と比べると全体でいくつ？）
    """
    # TODO 1: 1 行目（a が空のとき）の値を作る
    # TODO 2: a の 1 文字ごとに、新しい行を漸化式で作る
    # TODO 3: 最後の行の最後の値を返す
    {STUB}
''', route="A")
    md(CHECK)
    code('''
check("kitten → sitting", levenshtein_distance, ("kitten", "sitting"), 3)
check("空と abc", levenshtein_distance, ("", "abc"), 3)
check("同じ文字列", levenshtein_distance, ("abc", "abc"), 0)
check("入れ替えは 2", levenshtein_distance, ("ab", "ba"), 2)
check("flaw → lawn", levenshtein_distance, ("flaw", "lawn"), 2)
check("日本語：1 文字の置換", levenshtein_distance, ("赤いブロック", "青いブロック"), 1)
check("日本語：挿入", levenshtein_distance, ("赤を右へ", "赤いのを右へ"), 2)
''')
    chapter("第2A.2章　TF-IDF と類似度検索（Route A）", "Route A の必須", "normalize_command・levenshtein_distance",
            "文字 n-gram・TF-IDF・コサイン類似度・閾値による棄却", "動作確認", "類似度・選んだ候補", "第2A.3章")
    md("""
日本語は単語の区切りがないので、**文字 n-gram** を使います（`robotdata.char_ngrams(text, n)`：n=2 で `"赤を右へ"` → `["赤を", "を右", "右へ"]`。
長さが n 未満の空でない文は文全体を 1 つ、空文字は []）。命令候補 N 件の文（正規化したもの）について：
**df(t)**（t を含む文の数）、**idf(t) = ln((1 + N) / (1 + df(t))) + 1**、**tf(t, d)**（出現回数）、文のベクトル `{t: tf × idf}`（疎ベクトル）。
**索引の構築**と**検索**を分けて考えます。**コサイン類似度** `cos(u, v) = (u · v) / (|u| |v|)`（0 ベクトルなら 0.0。共通のキーだけ掛ける）。

**検索による解釈（retrieve_command）**：最も近い命令候補の正解を答えにします。method="edit" はスコア `1 − 編集距離 / max(len(q), len(c))`
（両方が空なら 1.0）、"tfidf" はコサイン類似度。正規化した q が空なら reject・`empty`（candidate_id None・score 0.0）。最高スコアが同じなら
**番号の小さい候補**。最高スコア < threshold なら clarify・`low_confidence`（tasks は []、candidate_id は最高の候補）。戻り値に `candidate_id`・
`score` を加え、tasks は候補の tasks の**コピー**。method が不正、candidates と index["texts"] の件数が違えば ValueError。
""")
    task(2, "F5-A2 build_tfidf_index", "文字 n-gram・TF-IDF", f'''
def build_tfidf_index(texts, n=2):
    """命令候補の文から TF-IDF の索引を作る

    戻り値 {{"n": n, "N": 文の数, "texts": 正規化した文のリスト, "df": {{n-gram: df}}, "idf": {{n-gram: idf}},
            "vectors": [文ごとの {{n-gram: tf×idf}}, ...]}}
    計算量 全文の n-gram の総数を G として O(G)
    """
    # TODO 1: 文を正規化し、n-gram のリストにする　TODO 2: df を数える（文の中の重複は 1 回）
    # TODO 3: idf を計算する　TODO 4: 文ごとに tf × idf の dict を作る
    {STUB}
''', route="A")
    task(2, "F5-A3 cosine_similarity", "疎ベクトルの内積とノルム", f'''
def cosine_similarity(u, v):
    """疎ベクトル（dict）のコサイン類似度。どちらかが 0 ベクトル・空なら 0.0。計算量 O(|u| + |v|)"""
    # TODO 1: 内積（共通のキーだけ）　TODO 2: ノルム　TODO 3: 0 ベクトルなら 0.0
    {STUB}
''', route="A")
    task(2, "F5-A4 retrieve_command", "最近傍検索・閾値による棄却", f'''
def retrieve_command(query, candidates, index, method="tfidf", threshold=0.5):
    """登録済みの命令候補から最も近いものを探して解釈する

    戻り値 {{"status", "tasks", "reason", "candidate_id", "score"}}
    計算量 edit：候補 N 件で O(N·m·n)。tfidf：O(N·k)（k はベクトルの成分の数）
    """
    # TODO 1: 引数を確かめ、query を正規化する（空なら reject・empty）
    # TODO 2: method ごとに、全候補のスコアを計算する
    # TODO 3: 最高スコアの候補を選ぶ（同点は番号の小さい方）
    # TODO 4: 閾値より低ければ clarify・low_confidence、そうでなければ候補の答えのコピーを返す
    {STUB}
''', route="A")
    md(CHECK + "　Tiny の命令候補（「赤を右へ」「青を右へ」「赤をつかんで」「戻って」）で、手計算した値と比べます。")
    code('''
TC = TINY["candidates"]
LN = math.log
TI = lambda: build_tfidf_index([c["text"] for c in TC], 2)
check("df（赤を は 2 文に出る）", lambda: TI()["df"]["赤を"], (), 2)
check("idf（df=2）= ln(5/3)+1", lambda: TI()["idf"]["赤を"], (), LN(5 / 3) + 1)
check("idf（df=1）= ln(5/2)+1", lambda: TI()["idf"]["青を"], (), LN(5 / 2) + 1)
check("ベクトル（文 0）", lambda: TI()["vectors"][0], (), {"赤を": LN(5 / 3) + 1, "を右": LN(5 / 3) + 1, "右へ": LN(5 / 3) + 1})
check("tf が 2 のとき", lambda: build_tfidf_index(["abab", "x"], 2)["vectors"][0]["ab"], (), 2 * (LN(3 / 2) + 1))
check("正規化した文を持つ", lambda: build_tfidf_index(["ＲＥＤ！", "Blue"], 2)["texts"], (), ["red", "blue"])
check("コサイン：45 度", cosine_similarity, ({"a": 1, "b": 1}, {"a": 1}), 1 / math.sqrt(2))
check("コサイン：大きさによらない", cosine_similarity, ({"a": 2}, {"a": 5}), 1.0)
check("コサイン：0 ベクトル", cosine_similarity, ({}, {"a": 1}), 0.0)
check("TF-IDF：赤を右に → 赤を右へ（2/√6）", lambda: (lambda r: (r["candidate_id"], r["score"]))(retrieve_command("赤を右に", TC, TI(), "tfidf", 0.5)), (), ("T-C1", 2 / math.sqrt(6)))
check("閾値より低い → clarify", lambda: retrieve_command("赤を右に", TC, TI(), "tfidf", 0.9)["status"], (), "clarify")
check("編集距離：赤を左へ → 赤を右へ（0.75）。検索型の誤り！", lambda: (lambda r: (r["candidate_id"], r["score"]))(retrieve_command("赤を左へ", TC, TI(), "edit", 0.6)), (), ("T-C1", 0.75))
check("同点は番号の小さい候補", lambda: retrieve_command("を右へ", TC, TI(), "edit", 0.5)["candidate_id"], (), "T-C1")
check("検索の文も正規化する（赤を右へ！ → 1.0）", lambda: retrieve_command("赤を右へ！", TC, TI(), "edit", 0.5)["score"], (), 1.0)
def _copy_ok():
    cands = copy.deepcopy(TC)
    r = retrieve_command("赤を右へ", cands, TI(), "tfidf", 0.1)
    r["tasks"].append({"intent": "home"})
    return cands == TC
check("返した tasks を変えても候補は変わらない（コピー）", _copy_ok, (), True)
check("空の命令 → reject", lambda: retrieve_command("", TC, TI(), "tfidf", 0.5), (),
      {"status": "reject", "tasks": [], "reason": "empty", "candidate_id": None, "score": 0.0})
check_raises("method が不正 → ValueError", retrieve_command, lambda: ("赤", TC, TI(), "bm25", 0.5), ValueError)
''')
    md(THINK + "　「赤を左へ」が「赤を右へ」として受理されました。検索型の解釈で、このような誤りを減らす方法を考えてください。")

    chapter("第2A.3章　生成 AI（LLM）との接続（Route A、RQ7）", "Route A（LLM の利用は発展）", "rule_based_interpret・evaluate_predictions",
            "LLM の出力を検証して使う、Recorded と Live の区別", "模擬応答の検証、（許可があれば）ライブの比較",
            "スキーマ適合率・正答率・再現性・推論時間・トークン", "第2B章 または Stage 3")
    md("""
| 方式 | LLM が返すもの | この教材 |
| --- | --- | --- |
| 方式 1（基本） | 構造化タスク | `robotllm.interpret_with_llm`：厳密に JSON として読み、スキーマを確かめる。だめなら reject |
| 方式 2（選択） | 動作系列 | `robotllm.plan_from_llm`：形を確かめ、**学生の検証と Backend の強制チェック**を通す |
| 任意のコード生成 | Python のコード | **実行しない**（研究するなら、許可された命令の形か限定した DSL に変換して、シミュレータで） |

- **RecordedResponseBackend**：教員が作った**模擬応答**（`fixture_simulated`）。**実際の LLM の推論性能として報告しない。**
- **Live（LocalLLMBackend・APIBackend）**：自分で用意した `generate_fn(prompt)` を渡す。`USE_LIVE_LLM = True` と環境変数 `F5_ENABLE_LIVE_LLM=1` の
  **両方**がないと呼ばない。モデル名・バージョン・プロンプト・設定・実行日を記録し、**API の応答時間（通信を含む）とアルゴリズムの実行時間を
  同じものとして比べない**。LLM の内部の計算量が公開されていない場合、推測の値を断定しない。
""")
    code('''
REC = robotllm.RecordedResponseBackend()
rec_rows = []
for rid in REC.ids():
    item = next(it for it in BENCH if it["id"] == rid)
    pred, record = robotllm.interpret_with_llm(REC, item["text"], BASIC, item_id=rid)
    rec_rows.append({"id": rid, "style": record["style"], "mode": record["mode"], "schema_ok": record["schema_ok"], "prediction": pred,
                     "pred": pred["status"], "expected": item["expected"]["status"], "errors": "; ".join(record["schema_errors"])[:50]})
robotbench.table(rec_rows[:10], ["id", "style", "mode", "schema_ok", "pred", "expected", "errors"], "模擬応答（実際の LLM の出力ではない）の検証の例")
print("\\n応答の形ごとのスキーマ適合:", dict(collections.Counter((r["style"], r["schema_ok"]) for r in rec_rows)))
REC2 = robotllm.RecordedResponseBackend("action_sequence")
print("\\n方式 2（動作系列）の模擬応答を、学生の検証と Backend に通す:")
for style in ("plan_ok", "plan_skip_lift", "plan_unknown_action", "plan_place_releases"):
    plan, record = robotllm.plan_from_llm(REC2, "", BASIC, item_id=REC2.rows[0]["id"], style=style)
    v = run_if_implemented(validate_action_sequence, plan, BASIC.initial_state(), BASIC) if plan is not None else None
    out = robotbackend.MockBackend(BASIC).execute_plan(plan) if plan is not None else {"status": "-"}
    reached = out["status"] == "success" and BASIC.goal_test(PP("red_block", "left_bin"))(robotbench.simulate_plan(BASIC, BASIC.initial_state(), plan)["final_state"])
    print(f"  {style:<20} 学生の検証: {None if v is None else (v['valid'], v['reason'])}  Backend: {out['status']}  目標: {reached}")
''')
    task(3, "F5-A5 compare_llm_outputs（発展）", "記録の集計・再現性", f'''
def compare_llm_outputs(records, gold_by_id):
    """LLM の解釈の記録を、mode（recorded・live）ごとに**分けて**集計する（混ぜない）

    引数   records：[{{"id", "mode", "run", "schema_ok", "prediction": 解釈の結果}}, ...]、gold_by_id：{{id: 正解}}
    戻り値 {{mode: {{"n", "n_items", "schema_ok_rate", "exact_match_rate", "reproducibility"}}}}
           exact_match は status が同じで、accept なら tasks も同じ。reproducibility は、2 回以上記録された id のうち、
           すべての回の prediction が同じだった割合（そのような id がなければ None）
    前提   mode が recorded・live 以外（ない場合を含む）の記録があれば ValueError
    """
    # TODO 1: mode ごとに分ける　TODO 2: 件数・スキーマ適合率・完全一致率　TODO 3: 再現性
    {STUB}
''', route="A")
    md(CHECK)
    code('''
GB = {"a": R("accept", [{"intent": "home"}]), "b": R("reject", [], "negation")}
RECS = [{"id": "a", "mode": "recorded", "run": 0, "schema_ok": True, "prediction": R("accept", [{"intent": "home"}])},
        {"id": "a", "mode": "recorded", "run": 1, "schema_ok": True, "prediction": R("accept", [{"intent": "home"}])},
        {"id": "b", "mode": "recorded", "run": 0, "schema_ok": False, "prediction": R("reject", [], "invalid_llm_output")},
        {"id": "b", "mode": "live", "run": 0, "schema_ok": True, "prediction": R("accept", [{"intent": "home"}])}]
check("mode ごとに分ける", compare_llm_outputs, (RECS, GB),
      {"recorded": {"n": 3, "n_items": 2, "schema_ok_rate": 2 / 3, "exact_match_rate": 1.0, "reproducibility": 1.0},
       "live": {"n": 1, "n_items": 1, "schema_ok_rate": 1.0, "exact_match_rate": 0.0, "reproducibility": None}})
check_raises("mode がない → ValueError", compare_llm_outputs, ([{"id": "a", "run": 0, "schema_ok": True, "prediction": GB["a"]}], GB), ValueError)
''')
    md(TEACHER + "　ライブの LLM（**既定では実行しません**）。使う場合は、教員の許可を得て `my_generate` を自分で書きます（API キーはここに書かない）。")
    code('''
def my_generate(prompt):
    """プロンプト（文字列）を受け取り、LLM の応答の文字列（または {"text": ..., "usage": {...}}）を返す関数を、自分で書く"""
    raise NotImplementedError("ライブの LLM の呼び出し関数は、自分で用意してください")

LIVE_RECORDS = []
if USE_LIVE_LLM and route("A"):
    live = robotllm.APIBackend(my_generate, model_name="（モデル名とバージョンを書く）", settings={"temperature": 0}, allow_live=True)
    if not live.live_enabled():
        print("[スキップ] 環境変数 F5_ENABLE_LIVE_LLM=1 がないので、ライブの LLM は呼びません")
    else:
        for it in BENCH[:10]:
            pred, rec = robotllm.interpret_with_llm(live, it["text"], BASIC, item_id=it["id"])
            LIVE_RECORDS.append(dict(rec, prediction=pred))
else:
    print("[スキップ] USE_LIVE_LLM = False（ライブの LLM は未実施。RQ7 は未検証）")
recs = [{"id": r["id"], "mode": r["mode"], "run": 0, "schema_ok": r["schema_ok"], "prediction": r["prediction"]} for r in rec_rows]
recs += [{"id": r["id"], "mode": r["mode"], "run": r["run"], "schema_ok": r["schema_ok"], "prediction": r["prediction"]} for r in LIVE_RECORDS]
out = run_if_implemented(compare_llm_outputs, recs, {it["id"]: it["expected"] for it in BENCH})
if out:
    for mode, m in out.items():
        print(f"{mode}: {m}" + ("（模擬応答。LLM の性能ではない）" if mode == "recorded" else ""))
''')

    # ==================================================================
    # Route B
    # ==================================================================
    chapter("第2B.1章　テンプレートの計画と A*（Route B）", "Route B の必須", "reconstruct_plan・dijkstra_plan",
            "固定の手順と探索の違い、ヒューリスティック", "動作確認", "計画・展開数", "第2B.2章")
    md("""
**テンプレートの計画（template_plan）**：あらかじめ決めた固定の動作系列。`world.hub` は中継の位置。`route(frm, to)`：frm と to が同じなら []、
frm が hub なら [MOVE(to)]、それ以外は [MOVE(hub), MOVE(to)]。

- home：すでに home なら []、そうでなければ [HOME]
- pick：すでにその物体を把持していれば []。そうでなければ route(今の位置, 物体の場所の接近位置) + [GRASP(object)]
- pick_and_place：その物体を把持中なら（下ろしていれば [LIFT]）+ route(今, 配置先の接近位置) + [PLACE, RELEASE]／物体がすでに配置先にあり
  何も把持していなければ []／それ以外：route(今, 物体の接近位置) + [GRASP, LIFT] + route(物体の接近位置, 配置先の接近位置) + [PLACE, RELEASE]
- 上記以外の intent は ValueError。**実行できるかは確かめない**（確かめるのは検証）。

**A\\***：Dijkstra 法の優先度を `g + h(状態)` にする（h：目標までのコストの推定。`world.heuristic(task)` は許容的な例）。ヒープに
`(g + h, 通し番号, 状態)`。取り出した f が `dist[状態] + h(状態)` より大きければ古い記録として飛ばす。目標の確認・上限・展開・更新は
Dijkstra 法と同じ。h が 0 なら Dijkstra 法と同じ結果。
""")
    task(2, "F5-B1 template_plan", "固定の手順", f'''
def template_plan(task, state, world):
    """テンプレートの動作系列（探索しない）。計算量 O(1)（考察：速いが、どんなときに失敗するか）"""
    # TODO 1: home　TODO 2: route(frm, to)　TODO 3: pick　TODO 4: pick_and_place（把持中・配置済み・通常）
    {STUB}
''', route="B")
    task(2, "F5-B2 astar_plan", "ヒューリスティック探索", f'''
def astar_plan(start, is_goal, successors, heuristic, max_expansions=100000):
    """A*（heuristic(state) は目標までのコストの推定）。戻り値は bfs_plan と同じ形

    計算量 最悪は Dijkstra 法と同じ。h がよいほど展開数が減る（考察：許容的・整合的の意味）
    """
    # TODO: dijkstra_plan と同じ流れで、ヒープの優先度を g + h にする
    {STUB}
''', route="B")
    md(CHECK)
    code('''
check("Tiny：赤を右の箱へ（8 動作）", template_plan, (TPP, T0, TINY_W), VALID_TINY)
check("home にいる → []", template_plan, ({"intent": "home"}, T0, TINY_W), [])
check("pick", template_plan, ({"intent": "pick", "object": "red_block"}, T0, TINY_W),
      [A_("MOVE", "hub"), A_("MOVE", "wp_slot1"), A_("GRASP", "red_block")])
check("青を持ったまま赤を運ぶ：テンプレートは GRASP してしまう", template_plan, (PP("red_block", "left_bin"), HOLD.initial_state(), HOLD),
      [A_("MOVE", "wp_slot1"), A_("GRASP", "red_block"), A_("LIFT", "red_block"), A_("MOVE", "via_high"),
       A_("MOVE", "wp_left_bin"), A_("PLACE", "left_bin"), A_("RELEASE")])
check("把持中の物体を運ぶ", template_plan, (PP("blue_block", "left_bin"), HOLD.initial_state(), HOLD),
      [A_("MOVE", "wp_left_bin"), A_("PLACE", "left_bin"), A_("RELEASE")])
check_raises("未対応の intent → ValueError", template_plan, ({"intent": "dance"}, T0, TINY_W), ValueError)
check("障害物のシーンでは実行できない",
      lambda: robotbench.simulate_plan(OBST, OBST.initial_state(), template_plan(TPP, OBST.initial_state(), OBST))["ok"], (), False)
check("A*：h=0 なら Dijkstra 法と同じ（G1）", lambda: astar_plan("S", isG, G1, lambda s: 0.0)["cost"], (), 3.0)
check("A*：Tiny はコスト 8", lambda: astar_plan(T0, tg, TINY_W.successors, TINY_W.heuristic(TPP))["cost"], (), 8.0)
G_RE = graph_successors({"S": [("A", 1.0), ("B", 1.0), ("X", 4.5)], "A": [("C", 1.0)], "B": [("C", 2.0)], "C": [("G", 3.0)], "X": [("G", 1.0)]})
H_RE = {"S": 0.0, "A": 4.0, "B": 0.0, "C": 0.0, "X": 0.0, "G": 0.0}     # 許容的だが整合的でない（A）
check("A*：整合的でない h でも開き直して最適（コスト 5）", lambda: astar_plan("S", isG, G_RE, H_RE.get)["cost"], (), 5.0)
check_raises("A*：負のコスト → ValueError", astar_plan, ("S", isG, graph_successors({"S": [("G", -1.0)]}), lambda s: 0.0), ValueError)
''')
    chapter("第2B.2章　複数タスクの順序（Route B：Greedy・全探索、発展：DP・2-opt）", "Route B の必須（Greedy・全探索）、発展（DP・2-opt）",
            "なし（コスト行列）", "貪欲法・全探索の階乗の増加・ビット DP・局所探索", "動作確認", "合計コスト・時間", "Stage 3（第3B章）")
    md("""
n 個の pick_and_place の順序を決めます。`start_cost[j]`：開始から j を完了するコスト、`cost[i][j]`：i の後に j を行うコスト（非対称）。
合計 = `start_cost[o[0]] + Σ cost[o[k]][o[k+1]]`（`robotbench.order_cost`）。

| 手法 | 計算量 | 上限 |
| --- | --- | --- |
| 最近傍（Greedy）：最小の start_cost、以後は今のタスクから最小の cost（同点は番号の小さい方） | O(n²) | — |
| 全探索：`itertools.permutations` の順に調べ、**より小さいとき**だけ更新 | O(n!·n) | **8 タスク**（超えたら ValueError） |
| 動的計画法（発展）：`dp[集合][最後]`（Held–Karp） | O(2ⁿ·n²) 時間・O(2ⁿ·n) メモリ | **12 タスク** |
| 2-opt（発展）：区間を逆順にして改善する間くり返す（入力を変えない） | 1 回の走査 O(n³) | — |
""")
    task(2, "F5-B3 nearest_neighbor_task_order", "貪欲法", f'''
def nearest_neighbor_task_order(start_cost, cost):
    """最近傍法（Greedy）の順序（タスクの番号のリスト）。n=0 なら []"""
    # TODO
    {STUB}
''', route="B")
    task(2, "F5-B4 exhaustive_task_order", "全探索", f'''
def exhaustive_task_order(start_cost, cost, max_n=8):
    """全探索で最小の順序。n > max_n なら ValueError。n=0 なら []"""
    # TODO
    {STUB}
''', route="B")
    task(3, "F5-B5 dp_task_order（発展）", "ビット DP（Held–Karp）", f'''
def dp_task_order(start_cost, cost, max_n=12):
    """動的計画法で最小の順序。n > max_n なら ValueError。n=0 なら []"""
    # TODO 1: dp[mask][j] と前のタスク　TODO 2: 最小の j から順序を復元する
    {STUB}
''', route="B")
    task(3, "F5-B6 two_opt_task_order（発展）", "局所探索", f'''
def two_opt_task_order(order, start_cost, cost):
    """2-opt：区間 [i..k] を逆順にした順序の合計が小さければ採用し、改善がなくなるまでくり返す。新しいリストを返す"""
    # TODO
    {STUB}
''', route="B")
    md(CHECK + "　3 タスクの手計算の例：start = [1, 2, 5]、cost = [[0, 9, 1], [3, 0, 1], [1, 8, 0]]。最近傍は [0, 2, 1]（合計 10）、最適は [1, 2, 0]（合計 4）。")
    code('''
S3, C3 = [1.0, 2.0, 5.0], [[0.0, 9.0, 1.0], [3.0, 0.0, 1.0], [1.0, 8.0, 0.0]]
check("最近傍", nearest_neighbor_task_order, (S3, C3), [0, 2, 1])
check("全探索", exhaustive_task_order, (S3, C3), [1, 2, 0])
check("動的計画法", dp_task_order, (S3, C3), [1, 2, 0])
check("2-opt は [0, 2, 1] を [1, 2, 0] に改善", two_opt_task_order, ([0, 2, 1], S3, C3), [1, 2, 0])
check("最近傍：同点は番号の小さいタスク", nearest_neighbor_task_order, ([1.0, 1.0, 1.0], [[0, 2, 2], [2, 0, 2], [2, 2, 0]]), [0, 1, 2])
def _two_opt_local_opt():
    import random as _r
    rng = _r.Random(0)
    for seed in range(5):
        s, c = robotbench.random_cost_matrix(7, seed)
        start = list(range(7))
        rng.shuffle(start)
        out = two_opt_task_order(start, s, c)
        t = robotbench.order_cost(out, s, c)
        if any(robotbench.order_cost(out[:i] + out[i:k + 1][::-1] + out[k + 1:], s, c) < t - 1e-9 for i in range(6) for k in range(i + 1, 7)):
            return False
    return True
check("2-opt：改善がなくなるまでくり返す（局所最適）", _two_opt_local_opt, (), True)
check("0 タスク（最近傍・全探索）", lambda: (nearest_neighbor_task_order([], []), exhaustive_task_order([], [])), (), ([], []))
check_raises("全探索は 9 タスクで ValueError", exhaustive_task_order, lambda: robotbench.random_cost_matrix(9, 0), ValueError)
check_raises("動的計画法は 13 タスクで ValueError", dp_task_order, lambda: robotbench.random_cost_matrix(13, 0), ValueError)
''')

    # ==================================================================
    # Route E
    # ==================================================================
    chapter("第2E.1章　制御対象：1 自由度の回転関節（Route E）", "Route E の必須", "なし",
            "状態方程式・物理単位・時間刻み・積分の方法・線形と非線形", "動作確認", "状態の更新", "第2E.2章")
    md("""
**状態方程式**：`J·dω/dt = u − b·ω − g_l·sin θ + d(t)`、`dθ/dt = ω`

| 記号 | 意味 | 単位 | 既定値（`robotcontrol.PLANT_DEFAULT`） |
| --- | --- | --- | --- |
| θ・ω | 関節の角度・角速度（状態 x = (θ, ω)） | rad・rad/s | 初期値 (0, 0) |
| u | 制御入力（関節トルク。**全制御器で共通の単位**） | N·m | ±u_max = ±1.0 で飽和（共通の Controller が行う） |
| J | 慣性モーメント | kg·m² | 0.02 |
| b | 粘性摩擦係数 | N·m·s/rad | 0.05 |
| g_l | 重力トルクの係数 m·g·l（0 なら**線形モデル**、> 0 なら sin θ を含む**非線形モデル**） | N·m | 0 |
| d(t) | 外乱トルク | N·m | 0 |
| dt_phys | 物理の時間刻み | s | 0.001（制御周期 0.01 s の間に 10 回） |

**plant_step の仕様（半陰的 Euler 法）**：`acc = (u − b·ω − g_l·sin θ) / J`、`ω_new = ω + dt·acc`、`θ_new = θ + dt·ω_new`（新しい ω で θ を進める）。
戻り値は `[θ_new, ω_new]`。dt ≤ 0 なら ValueError。引数の x を変更しない。外乱 d は、シミュレーション（`robotcontrol.simulate`）が u に足して渡します。
""")
    task(2, "F5-E1 plant_step", "状態方程式の数値積分（半陰的 Euler 法）", f'''
def plant_step(x, u, params, dt):
    """制御対象を dt 秒進める

    引数   x：[θ, ω]、u：トルク [N·m]、params：{{"J", "b", "g_l", ...}}、dt：時間刻み [s]
    戻り値 [θ_new, ω_new]
    計算量 O(1)（考察：dt を大きくすると何が起きるか。陽的 Euler 法との違い）
    """
    # TODO 1: dt を確かめる　TODO 2: 角加速度　TODO 3: 先に ω、次に新しい ω で θ を更新する
    {STUB}
''', route="E")
    md(CHECK)
    code('''
P0 = {"J": 0.02, "b": 0.05, "g_l": 0.0}
check("ゼロ入力・ゼロ状態は動かない", plant_step, ([0.0, 0.0], 0.0, P0, 0.001), [0.0, 0.0])
check("トルク 1 N·m を 1 ms", plant_step, ([0.0, 0.0], 1.0, P0, 0.001), [5e-05, 0.05])
check("摩擦で減速（ω=2）", plant_step, ([0.0, 2.0], 0.0, P0, 0.01), [0.0195, 1.95])
check("重力（θ=π/2、b=0）", plant_step, ([math.pi / 2, 0.0], 0.0, {"J": 0.02, "b": 0.0, "g_l": 0.3}, 0.01), [math.pi / 2 - 0.0015, -0.15])
check("負のトルクは逆向き", lambda: plant_step([0.0, 0.0], -1.0, P0, 0.001)[1] < 0, (), True)
check_raises("dt が 0 → ValueError", plant_step, ([0.0, 0.0], 0.0, P0, 0.0), ValueError)
''')

    chapter("第2E.2章　PID 制御と LQR（Route E）", "Route E の必須", "plant_step（実験で）",
            "比例・積分・微分、積分の飽和対策、状態フィードバック", "動作確認", "制御入力の値と符号", "第2E.3章")
    md("""
**PID**：誤差 `e = θ_ref − θ` から `u = kp·e + ki·∫e dt + kd·de/dt`。

- **積分**：`integral ← integral + e·dt` を ±`i_limit` に制限する（**積分の飽和対策**：トルクが飽和している間に積分が大きくなりすぎ、
  オーバーシュートが大きくなる現象（ワインドアップ）を抑える）。`gains` に i_limit がなければ制限しない。
- **微分**：`(e − prev_error) / dt`。最初の呼び出し（prev_error が None）は 0。
- pid_step(error, state, gains, dt) → (u, 新しい state)。state = {"integral", "prev_error"}。**引数の state を変更せず、新しい dict を返す**
  （状態を持つ制御器）。dt ≤ 0 なら ValueError。飽和は Controller が行う（pid_step は飽和させない）。

**LQR**：状態空間モデル `x[k+1] = A_d x[k] + B_d u[k]`（離散時間）で、評価関数 `J = Σ (xᵀQx + uᵀRu)` を最小にする状態フィードバック
`u = −K (x − x_ref)`。Q は状態の誤差の重み、R は入力の大きさの重み。

- **ゲイン K の計算（事前計算）**は教員提供（`robotcontrol.dlqr`：離散時間の Riccati 方程式を反復で解く。SciPy は使わない）。
  学生に Riccati ソルバーの実装は求めません。**制御の実行時**の計算は行列ベクトル積だけ（O(状態の次元 × 入力の次元)）。
- **連続時間の LQR と離散時間の LQR は別物**です。この教材のゲインは制御周期ごとに離散化したモデルで求めた離散時間のゲインです。
- 設計に使ったモデルは θ=0 のまわりの**線形モデル（重力なし）**。重力のある**非線形モデル**に使うと、重力は外乱として残ります（第3E章）。
- lqr_step(x, x_ref, K) → u（スカラー、K は 1×2 の行列 `[[k_θ, k_ω]]`）。次元が合わなければ ValueError。
""")
    task(2, "F5-E2 pid_step", "PID・積分の飽和対策", f'''
def pid_step(error, state, gains, dt):
    """PID の 1 ステップ

    引数   error：θ_ref − θ [rad]、state：{{"integral", "prev_error"}}、gains：{{"kp", "ki", "kd", "i_limit"（なくてもよい）}}、dt [s]
    戻り値 (u [N·m], 新しい state)
    計算量 O(1)：積和 3 回（考察：状態の数）
    """
    # TODO 1: dt を確かめる　TODO 2: 積分を更新して制限する　TODO 3: 微分（最初は 0）　TODO 4: u と新しい state
    {STUB}
''', route="E")
    task(2, "F5-E3 lqr_step", "状態フィードバック", f'''
def lqr_step(x, x_ref, K):
    """LQR の制御入力 u = −K (x − x_ref)

    引数   x・x_ref：[θ, ω]、K：[[k_θ, k_ω]]
    戻り値 u [N·m]（飽和させない）
    計算量 O(n·m)（n：状態の次元、m：入力の次元）
    """
    # TODO: 次元を確かめ、行列ベクトル積の符号に注意して計算する
    {STUB}
''', route="E")
    md(CHECK)
    code('''
GAINS = {"kp": 2.0, "ki": 1.0, "kd": 0.5, "i_limit": 10.0}
S0 = {"integral": 0.0, "prev_error": None}
check("PID：最初の呼び出し（微分は 0）", pid_step, (0.5, S0, GAINS, 0.1), (1.05, {"integral": 0.05, "prev_error": 0.5}))
check("PID：2 回目（微分が効く）", pid_step, (0.3, {"integral": 0.05, "prev_error": 0.5}, GAINS, 0.1),
      (-0.32, {"integral": 0.08, "prev_error": 0.3}))
check("PID：誤差 0 なら 0", lambda: pid_step(0.0, S0, GAINS, 0.1)[0], (), 0.0)
check("PID：積分の制限", lambda: pid_step(10.0, S0, dict(GAINS, i_limit=0.1), 0.1)[1]["integral"], (), 0.1)
check("PID：正の誤差 → 正のトルク", lambda: pid_step(0.2, S0, GAINS, 0.01)[0] > 0, (), True)
check_raises("PID：dt=0 → ValueError", pid_step, (0.1, S0, GAINS, 0.0), ValueError)
check("LQR：u = −K(x − x_ref)", lqr_step, ([0.1, -0.2], [0.5, 0.0], [[2.0, 0.5]]), 0.9)
check("LQR：誤差 0 なら 0", lqr_step, ([0.5, 0.0], [0.5, 0.0], [[2.0, 0.5]]), 0.0)
check_raises("LQR：次元が違う → ValueError", lqr_step, ([0.1], [0.5, 0.0], [[2.0, 0.5]]), ValueError)
''')
    md(TEACHER + "　教員が計算したゲイン（`data/control/gains.json`）と、その計算の条件。")
    code('''
GAINS_FILE = robotcontrol.load_gains()
print(GAINS_FILE["note"])
print("Q =", GAINS_FILE["Q"], "R =", GAINS_FILE["R"], "／ 方法:", GAINS_FILE["method"])
for T, v in GAINS_FILE["lqr"].items():
    print(f"  制御周期 {T} s：K = {v['K']}")
print("PID（手で調整）:", GAINS_FILE["pid"])
K_LQR = GAINS_FILE["lqr"]["0.01"]["K"]
''')

    chapter("第2E.3章　制御器の評価指標（Route E）", "Route E の必須", "なし（記録 trace）",
            "制御性能の定義・計測区間・単位", "動作確認", "RMSE・定常偏差・オーバーシュート・整定時間・回復時間・制御入力・飽和率・成功",
            "第2N章")
    md("""
`robotcontrol.simulate` の記録 trace（制御周期ごと）：`t`（s）・`theta`・`ref`（rad）・`u`（N·m）・`saturated`（bool）・`diverged`・`period`（s）。
**evaluate_controller(trace, params)** の仕様（e = ref − θ、n はサンプル数、params：`band`・`ss_window`・`tol`・`initial`・`event_time`）：

| 指標 | 定義 | 単位 |
| --- | --- | --- |
| rmse | √(Σe²/n)（全区間） | rad |
| steady_state_error | 最後の w = ceil(ss_window / period) 個の \\|e\\| の平均（w は 1 以上 n 以下） | rad |
| overshoot_pct | **目標が一定のときだけ**：step = ref[-1] − initial、max(0, max(sign(step)·(θ − ref[-1]))) / \\|step\\| × 100。目標が一定でなければ None。step=0 なら 0 | % |
| settling_time | **目標が一定のときだけ**：許容幅 tol_band = band × \\|step\\|（step=0 なら band [rad]）を最後に超えたサンプルの次の時刻 t。一度も超えなければ t[0]、最後のサンプルで超えていれば inf。一定でなければ None | s |
| recovery_time | event_time があるとき：t ≥ event_time の最初のサンプルから同じ方法で求めた時刻 − event_time。なければ None | s |
| control_effort | Σu² × period | N²·m²·s |
| saturation_rate | saturated が True のサンプルの割合 | — |
| diverged・success | diverged は trace のまま。success = 発散していない かつ steady_state_error ≤ tol | — |

目標が一定でないとき（サイン波など）の tol_band は band [rad] です。n = 0 なら ValueError。
""")
    task(2, "F5-E4 evaluate_controller", "制御性能の指標", f'''
def evaluate_controller(trace, params):
    """閉ループの記録から制御性能の指標を計算する

    戻り値 {{"rmse", "steady_state_error", "overshoot_pct", "settling_time", "recovery_time", "control_effort",
            "saturation_rate", "diverged", "success"}}
    計算量 O(n)
    """
    # TODO 1: 誤差と RMSE・定常偏差　TODO 2: 目標が一定かを調べ、オーバーシュート・整定時間
    # TODO 3: 回復時間（event_time があるとき）　TODO 4: 制御入力の大きさ・飽和率・成功
    {STUB}
''', route="E")
    md(CHECK + "　手で作った記録（制御周期 0.1 s、目標 1.0 rad、θ = 0.2, 0.6, 0.9, 1.1, 1.05, 1.0, 0.99, 1.0, 1.0, 1.0）。")
    code('''
def hand_trace(theta, ref, period=0.1, diverged=False):
    n = len(theta)
    return {"t": [k * period for k in range(n)], "theta": theta, "ref": ref, "u": [0.5] * n, "saturated": [k < 2 for k in range(n)],
            "diverged": diverged, "period": period}
TH = [0.2, 0.6, 0.9, 1.1, 1.05, 1.0, 0.99, 1.0, 1.0, 1.0]
EP = {"band": 0.02, "ss_window": 0.3, "tol": 0.02, "initial": 0.0}
check("RMSE・定常偏差・オーバーシュート・整定時間", lambda: (lambda m: (m["rmse"], m["steady_state_error"], m["overshoot_pct"], m["settling_time"]))(
      evaluate_controller(hand_trace(TH, [1.0] * 10), EP)), (), (math.sqrt(0.08226), 0.0, 10.000000000000009, 0.5))
check("制御入力・飽和率・成功", lambda: (lambda m: (m["control_effort"], m["saturation_rate"], m["success"], m["recovery_time"]))(
      evaluate_controller(hand_trace(TH, [1.0] * 10), EP)), (), (0.25, 0.2, True, None))
check("回復時間（event_time 0.3 s）", lambda: evaluate_controller(hand_trace(TH, [1.0] * 10), dict(EP, event_time=0.3))["recovery_time"], (), 0.2)
check("目標が変わる → オーバーシュート・整定時間は None", lambda: (lambda m: (m["overshoot_pct"], m["settling_time"]))(
      evaluate_controller(hand_trace(TH, [0.1 * k for k in range(10)]), EP)), (), (None, None))
check("発散 → 成功ではない", lambda: evaluate_controller(hand_trace(TH, [1.0] * 10, diverged=True), EP)["success"], (), False)
check("一度入ってから外れた → 最後に外れた後の時刻", lambda: evaluate_controller(hand_trace([0.5, 0.99, 1.05, 1.0, 1.0, 1.0], [1.0] * 6), EP)["settling_time"], (), 0.3)
check("最後まで収まらない → 整定時間 inf", lambda: evaluate_controller(hand_trace([0.0] * 10, [1.0] * 10), EP)["settling_time"], (), math.inf)
''')

    # ==================================================================
    # N（E・F 共通）
    # ==================================================================
    chapter("第2N章　神経回路の共通の部品：ANN・LIF・SNN（Route E・F 共通）", "Route E・F の必須（どちらか、または両方を選んだチーム。1 回だけ実装）",
            "なし", "順伝播・活性化関数、LIF ニューロンの膜電位・閾値・リセット、入力の符号化・出力のデコード、内部時間刻みと制御周期",
            "動作確認", "出力の値・スパイク数", "第2F章（F）または Stage 3（E）")
    md("""
### ANN（非スパイキング型の順伝播ネットワーク）

層のリスト `layers`（各層は `{"W": 出力×入力の行列, "b": バイアス, "activation": "tanh" | "relu" | "linear"}`）で、`z = W·a + b`、`a = 活性化(z)` を
くり返します。入力の長さと W の列の数、W の行の数と b の長さが合わなければ ValueError、未対応の活性化関数も ValueError。
**ann_forward(x, layers)** は最後の層の出力（リスト）を返します。

### LIF ニューロン（Leaky Integrate-and-Fire）

| 量 | 記号 | この教材 |
| --- | --- | --- |
| 膜電位 | v | 静止電位 0（無次元） |
| 時定数 | τ（tau） | 既定 0.02 s |
| 内部時間刻み | dt | 既定 0.001 s（**SNN の内部の時間刻み**。物理の時間刻み・制御周期とは別） |
| 入力（シナプス入力を含む電流） | I | 無次元 |
| 閾値・リセット | threshold・v_reset | 1.0・0.0 |

更新（陽的 Euler 法）：`v ← v + (dt/τ)·(−v + I)`。**v ≥ threshold** なら発火（1）して `v ← v_reset`、そうでなければ 0。
`0 < dt/τ ≤ 1` でなければ ValueError（数値的に不安定なため）。v と I の長さが違えば ValueError。
**lif_step(v, current, params)** → (新しい v のリスト, スパイクのリスト（0/1）)。

### SNN（入力の符号化・内部ステップ・出力のデコード）

- **入力の符号化（電流）**：特徴 x（誤差 (θ−θ_ref)/1 rad、(ω−ω_ref)/5 rad/s）から、ニューロン i の入力電流 `I_i = Σ_j W_in[i][j]·x_j + b_i`
  （**制御 1 回の間は一定**）。
- **内部ステップ**：**制御 1 回（制御周期）の間に K 回**、LIF を更新する（既定 K=20、dt=1 ms → 内部の時間は 20 ms）。再帰結合（`net["adjacency"]` が
  None でない）があるときは、各内部ステップで、**前の内部ステップのスパイク**から `synapse(前のスパイク, net)` で再帰の電流を求めて I に足す
  （synapse は (電流のリスト, シナプスの演算・イベントの数) を返す関数。adjacency があるのに synapse が None なら ValueError）。
- **snn_step(x, net, state, synapse=None)** → (counts：ニューロンごとの K 回の発火数, 新しい state = {"v": 膜電位, "spikes": 最後の内部ステップの
  スパイク}, stats = {"spikes": 発火数の合計, "synaptic_events": synapse が返した数の合計, "internal_steps": K})。state が None なら v も
  spikes も 0 から始める（**リセット**）。state を渡せば**保持**した状態から続ける（どちらにするかは Controller の keep_state）。
- **出力のデコード（符号付き）**：発火率 `r_i = counts_i / K` の線形読み出し `u = Σ w_i·r_i + b`（重み w は正負の値を取るので、u も正負になる）。
  **decode_spikes(counts, K, readout)** → u。K ≤ 0、counts と w の長さが違えば ValueError。
""")
    task(2, "F5-N1 ann_forward", "順伝播・活性化関数", f'''
def ann_forward(x, layers):
    """全結合の順伝播。戻り値は最後の層の出力（リスト）

    計算量 層の大きさを n_0, n_1, ..., n_L として O(Σ n_l·n_(l+1))（積和の回数）
    """
    # TODO 1: 各層で大きさを確かめる　TODO 2: z = W·a + b　TODO 3: 活性化関数（tanh・relu・linear、ほかは ValueError）
    {STUB}
''', route="E・F")
    task(2, "F5-N2 lif_step", "LIF ニューロンの膜電位の更新", f'''
def lif_step(v, current, params):
    """LIF ニューロンの 1 内部ステップ

    引数   v：膜電位のリスト、current：入力電流のリスト、params：{{"dt", "tau", "threshold", "v_reset", ...}}
    戻り値 (新しい v のリスト, スパイクのリスト（0/1）)
    計算量 O(N)（N：ニューロンの数）
    """
    # TODO 1: dt/tau と長さを確かめる　TODO 2: 膜電位を更新する　TODO 3: 閾値以上なら発火してリセット
    {STUB}
''', route="E・F")
    task(2, "F5-N3 decode_spikes", "発火率の線形読み出し", f'''
def decode_spikes(counts, K, readout):
    """発火数から符号付きの出力 u = Σ w_i·(counts_i / K) + b を作る。readout = {{"w": [...], "b": ...}}。計算量 O(N)"""
    # TODO
    {STUB}
''', route="E・F")
    task(2, "F5-N4 snn_step", "内部ステップ・入力の符号化・シナプス入力", f'''
def snn_step(x, net, state, synapse=None):
    """SNN の制御 1 回分（K 内部ステップ）

    引数   x：入力の特徴、net：{{"W_in", "b", "tau", "dt", "threshold", "v_reset", "K", "adjacency"（None 可）, ...}}、
           state：None（リセット）か {{"v", "spikes"}}、synapse：再帰結合の計算の関数（adjacency があるとき必要）
    戻り値 (counts, 新しい state, stats)
    計算量 入力の符号化 O(N·n_in)、内部ステップ O(K·N) ＋ シナプスの計算（密：K·N²、イベント駆動：発火の数 × 出る結合の数）
    """
    # TODO 1: 再帰結合と synapse を確かめる　TODO 2: 入力電流を 1 回だけ計算する（I = W_in·x + b）
    # TODO 3: state から v・前のスパイクを用意する（None なら 0）
    # TODO 4: K 回：（再帰があれば synapse で電流を足す）→ lif_step → 発火数を数える
    # TODO 5: counts・新しい state・stats を返す
    {STUB}
''', route="E・F")
    md(CHECK)
    code('''
L2 = [{"W": [[1.0, -1.0], [0.5, 0.5]], "b": [0.0, 0.1], "activation": "relu"}, {"W": [[2.0, -1.0]], "b": [0.5], "activation": "linear"}]
check("ANN：2 層（relu → linear）", ann_forward, ([1.0, 0.5], L2), [0.65])
check("ANN：tanh", ann_forward, ([0.5], [{"W": [[1.0]], "b": [0.0], "activation": "tanh"}]), [math.tanh(0.5)])
check("ANN：relu は負を 0 に", ann_forward, ([-1.0], [{"W": [[1.0]], "b": [0.0], "activation": "relu"}]), [0.0])
check_raises("ANN：大きさが違う → ValueError", ann_forward, ([1.0], L2), ValueError)
check_raises("ANN：未対応の活性化 → ValueError", ann_forward, ([1.0], [{"W": [[1.0]], "b": [0.0], "activation": "sigmoid"}]), ValueError)
LP = {"dt": 0.001, "tau": 0.01, "threshold": 1.0, "v_reset": 0.0}
check("LIF：積分・発火とリセット・減衰", lif_step, ([0.0, 0.95, 0.5], [1.0, 2.0, -1.0], LP), ([0.1, 0.0, 0.35], [0, 1, 0]))
check("LIF：閾値ちょうどで発火", lif_step, ([0.5], [5.5], LP), ([0.0], [1]))
check_raises("LIF：dt/tau > 1 → ValueError", lif_step, ([0.0], [1.0], dict(LP, dt=0.02)), ValueError)
RO = {"w": [1.0, -1.0, 0.5], "b": 0.1}
check("デコード：正の出力", decode_spikes, ([2, 0, 4], 4, RO), 1.1)
check("デコード：負の出力（符号付き）", decode_spikes, ([0, 4, 0], 4, RO), -0.9)
check_raises("デコード：K=0 → ValueError", decode_spikes, ([1, 1, 1], 0, RO), ValueError)
NET1 = {"W_in": [[1.0], [-1.0]], "b": [0.5, 0.5], "tau": 0.002, "dt": 0.001, "threshold": 1.0, "v_reset": 0.0, "K": 3, "adjacency": None}
check("SNN：リセットから 3 内部ステップ", snn_step, ([1.5], NET1, None),
      ([3, 0], {"v": [0.0, -0.875], "spikes": [1, 0]}, {"spikes": 3, "synaptic_events": 0, "internal_steps": 3}))
check("SNN：状態を保持して続ける", lambda: (lambda r: (r[0], r[1]["v"][1]))(snn_step([0.6], NET1, {"v": [0.6, 0.0], "spikes": [0, 0]})), (),
      ([1, 0], -0.0875))
NET2 = dict(NET1, adjacency=[[(1, 2.0)], []])
fake_syn = lambda spikes, net: ([0.0, 4.0 * spikes[0]], 1)     # 確認用の簡単なシナプス（前のスパイクを使っているか）
check("SNN：再帰結合（前のスパイクで次の電流）", lambda: (lambda r: (r[0], r[2]["synaptic_events"]))(snn_step([1.5], NET2, None, fake_syn)), (), ([3, 2], 3))
check_raises("SNN：再帰結合があるのに synapse がない → ValueError", snn_step, ([1.5], NET2, None), ValueError)
''')
    md(TEACHER + "　**学習（模倣学習）**：LQR を教師として、ANN・SNN の**出力層だけ**をリッジ回帰で学習します（隠れ層は乱数で固定。学習の計算は教員提供の "
       "robotneuro。学生の ann_forward・snn_step で隠れ層の特徴を計算する）。学習データと評価データは別のファイルです。")
    code('''
TRAIN, EVAL = robotneuro.load_imitation("train"), robotneuro.load_imitation("eval")
print(f"学習データ {len(TRAIN['u'])} 件（seed {TRAIN['seed']}）、評価データ {len(EVAL['u'])} 件（seed {EVAL['seed']}、外挿 {sum(EVAL['extrapolation'])} 件）")
print("教師:", TRAIN["teacher"], "／ 範囲:", TRAIN["range"])
NN_CONFIG = {"n_neurons": 32, "seed": 1, "K": 20, "tau": 0.02, "dt": 0.001}     # ANN の隠れ層と SNN のニューロンの数は同じ（比較の条件 A）


def train_networks(n=NN_CONFIG["n_neurons"], seed=NN_CONFIG["seed"], K=NN_CONFIG["K"], tau=NN_CONFIG["tau"], dt=NN_CONFIG["dt"], quiet=False):
    """学生の ann_forward・snn_step・decode_spikes で ANN と SNN を学習する。未実装の部分は None。学習の時間も記録する"""
    import time
    out = {"ANN": None, "SNN": None, "train_s": {}}
    if implemented(ann_forward, [0.0], [{"W": [[1.0]], "b": [0.0], "activation": "linear"}]):
        t0 = time.perf_counter()
        out["ANN"] = robotneuro.train_ann_readout(ann_forward, robotneuro.init_ann(2, n, seed), TRAIN)
        out["train_s"]["ANN"] = time.perf_counter() - t0
    if implemented(snn_step, [0.0], {**NET1, "K": 1}, None) and implemented(decode_spikes, [0], 1, {"w": [0.0], "b": 0.0}):
        t0 = time.perf_counter()
        net = robotneuro.init_snn(2, n, seed, K=K, tau=tau, dt=dt)
        out["SNN"] = (net, robotneuro.train_snn_readout(snn_step, net, TRAIN))
        out["train_s"]["SNN"] = time.perf_counter() - t0
    if not quiet:
        for name in ("ANN", "SNN"):
            if out[name] is None:
                continue
            pred = (lambda x: ann_forward(x, out["ANN"])[0]) if name == "ANN" else (lambda x: decode_spikes(snn_step(x, out["SNN"][0], None)[0], K, out["SNN"][1]))
            e = robotneuro.readout_error(pred, EVAL)
            print(f"{name}: 学習 {out['train_s'][name]:.2f} s、評価データの RMSE {e['rmse']:.3f} N·m（最大 {e['max_abs']:.3f}）")
    return out


NETS = train_networks() if ("E" in SELECTED_ROUTES or "F" in SELECTED_ROUTES) else {"ANN": None, "SNN": None, "train_s": {}}
''')

    # ==================================================================
    # Route F
    # ==================================================================
    chapter("第2F章　RNN・イベント駆動のシナプス・演算数（Route F）", "Route F の必須", "第2N章の 4 関数",
            "回路の形式（順伝播・再帰・スパイク）、疎結合とイベント駆動、理論の演算数", "動作確認", "電流・イベントの数・演算数",
            "Stage 3（第3F章）")
    md("""
**RNN**：内部状態 h を持つ再帰ネットワーク。**rnn_step(x, h, params)** → 新しい h：`h_i ← tanh(Σ_j W_x[i][j]·x_j + Σ_j W_h[i][j]·h_j + b_i)`
（params = {"W_x", "W_h", "b"}）。h の長さが W_h の行の数と違えば ValueError。出力は線形の読み出し（教員提供の学習）。

**イベント駆動のシナプス**：再帰結合を**隣接リスト**（`net["adjacency"][i]` = 前のニューロン i から出る [(後のニューロン j, 重み), ...]）で持ち、
**発火したニューロン i の結合だけ**を処理します。**event_driven_synapse(spikes, net)** → (電流のリスト（長さ N）, イベントの数 = 処理した結合の数)。
密行列の基準（`robotneuro.dense_synapse`）は、発火の有無によらず N×N の積和をします。**結果（電流）は同じで、手間が違う**ことを確かめます。

**演算数の見積もり（estimate_operation_count(kind, dims)）** → `{"mac": 積和の回数, "neuron_updates": 膜電位の更新の回数}`（制御 1 回あたり）：

| kind | dims | mac | neuron_updates |
| --- | --- | --- | --- |
| "pid" | — | 3 | 0 |
| "lqr" | n_state・n_input | n_state × n_input | 0 |
| "ann" | layers（各層の大きさのリスト。例 [2, 32, 1]） | Σ 隣り合う大きさの積 | 0 |
| "rnn" | n_in・n_hidden・n_out | n_hidden·n_in + n_hidden² + n_out·n_hidden | 0 |
| "snn_dense" | n_in・n_neurons・n_out・K・recurrent | N·n_in + （recurrent なら K·N²）+ n_out·N | K·N |
| "snn_event" | n_in・n_neurons・n_out・K・synaptic_events | N·n_in + synaptic_events + n_out·N | K·N |

それ以外の kind は ValueError。**演算数は実測のエネルギー消費ではありません**（消費電力を測っていない場合、エネルギーとして報告しない）。
""")
    task(2, "F5-F1 rnn_step", "再帰の内部状態の更新", f'''
def rnn_step(x, h, params):
    """RNN の内部状態の更新 h ← tanh(W_x·x + W_h·h + b)。計算量 O(H·n_in + H²)（H：隠れ状態の次元）"""
    # TODO
    {STUB}
''', route="F")
    task(2, "F5-F2 event_driven_synapse", "疎結合・イベント駆動", f'''
def event_driven_synapse(spikes, net):
    """発火したニューロンの結合だけを処理して、後のニューロンへの電流を求める

    戻り値 (電流のリスト, イベントの数)
    計算量 O(N + Σ_(発火した i) 出る結合の数)（考察：発火率・結合密度が高いと密行列と比べてどうなるか）
    """
    # TODO
    {STUB}
''', route="F")
    task(2, "F5-F3 estimate_operation_count", "理論の演算数", f'''
def estimate_operation_count(kind, dims):
    """制御 1 回あたりの理論の演算数 {{"mac", "neuron_updates"}}（上の表）"""
    # TODO
    {STUB}
''', route="F")
    md(CHECK)
    code('''
RP = {"W_x": [[1.0], [0.0]], "W_h": [[0.0, 0.5], [1.0, 0.0]], "b": [0.0, 0.2]}
check("RNN：1 ステップ", rnn_step, ([0.5], [0.2, -0.4], RP), [math.tanh(0.3), math.tanh(0.4)])
check("RNN：入力 0・状態 0 なら tanh(b)", rnn_step, ([0.0], [0.0, 0.0], RP), [0.0, math.tanh(0.2)])
check_raises("RNN：状態の長さが違う → ValueError", rnn_step, ([0.5], [0.2], RP), ValueError)
NETE = {"adjacency": [[(1, 0.5), (2, -1.0)], [(0, 3.0)], [(1, 0.25)]]}
check("イベント駆動：発火した 0・2 の結合だけ", event_driven_synapse, ([1, 0, 1], NETE), ([0.0, 0.75, -1.0], 3))
check("イベント駆動：発火なし", event_driven_synapse, ([0, 0, 0], NETE), ([0.0, 0.0, 0.0], 0))
RNET = robotneuro.init_snn(2, 24, seed=5, density=0.3)
check("イベント駆動と密行列は同じ電流", lambda: [round(v, 12) for v in event_driven_synapse([1, 0] * 12, RNET)[0]], (),
      [round(v, 12) for v in robotneuro.dense_synapse([1, 0] * 12, RNET)[0]])
EOC = estimate_operation_count
check("演算数：PID・LQR", lambda: (EOC("pid", {}), EOC("lqr", {"n_state": 2, "n_input": 1})), (),
      ({"mac": 3, "neuron_updates": 0}, {"mac": 2, "neuron_updates": 0}))
check("演算数：ANN [2, 32, 1]", EOC, ("ann", {"layers": [2, 32, 1]}), {"mac": 96, "neuron_updates": 0})
check("演算数：RNN", EOC, ("rnn", {"n_in": 2, "n_hidden": 8, "n_out": 1}), {"mac": 88, "neuron_updates": 0})
check("演算数：SNN（密・再帰あり）", EOC, ("snn_dense", {"n_in": 2, "n_neurons": 10, "n_out": 1, "K": 5, "recurrent": True}),
      {"mac": 530, "neuron_updates": 50})
check("演算数：SNN（イベント駆動）", EOC, ("snn_event", {"n_in": 2, "n_neurons": 10, "n_out": 1, "K": 5, "synaptic_events": 37}),
      {"mac": 67, "neuron_updates": 50})
check_raises("演算数：未対応 → ValueError", EOC, ("transformer", {}), ValueError)
''')
