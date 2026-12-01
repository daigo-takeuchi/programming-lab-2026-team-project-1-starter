# F5 統合 Starter：教員向けの確認の手順

f5-open-research-project ディレクトリで実行する。`PY` は nbclient・ipykernel がある Python（`../c1-web-attack-detection/.venv/bin/python`）。

## 1. 生成物の再生成（決定的）

```bash
python3 scripts/make_datasets.py --check        # データ（data/）が生成スクリプトと一致するか
python3 scripts/make_test_cases.py --check      # テストの期待値（tests/cases/）が一致するか
python3 scripts/make_control_data.py --check    # 制御のゲイン・模倣学習のデータ（data/control/）が一致するか
$PY scripts/build_notebook.py                   # Notebook（既存の Notebook が編集・実行されていれば上書きを拒否）
```

## 2. 学生用テスト（リポジトリの Notebook は未実装のまま）

```bash
python3 -m unittest discover -s tests           # State A：学生課題はスキップ
```

## 3. 参照実装による検証（solutions/ が必要）

```bash
$PY scripts/run_reference_check.py --states --notebook --work-dir <一時フォルダ>     # A・コアのみ・コア＋A/B/E/F/EF・C、matplotlib なし、親フォルダから
$PY scripts/run_reference_check.py --mutations --notebook --jobs 3 --reuse --work-dir <一時フォルダ>
$PY scripts/run_reference_check.py --mutations --notebook --only name1,name2        # 指定した誤りの例だけ
```

- 結果は `~/Programming_Lab_2026/teacher_audit/f5/`（`reference_check_*.json`、誤りの例ごとの `mutations/<name>.json`）。
- `--reuse` は、配布物の全ファイル・誤りのコード・検証スクリプトの SHA-256 が同じ記録だけを再利用する（中断から再開できる）。
- 判定保留（dead_kernel・infrastructure_error）は検出に数えない。同値の候補（kind=equivalent）は別に数える。
- 所要時間の目安：状態の検証 約 3 分、誤りの例 102 件（Notebook あり、3 並列）約 15 分。

## 4. MuJoCo（選択、MuJoCo がある Python で）

```bash
~/snn_agent/.venv/bin/python -I -B scripts/check_mujoco.py     # 既存の環境を読み取り専用で借用（変更しない）。Pick-and-Place と 1 自由度の関節
```

## 5. 配布物の作成

```bash
python3 scripts/build_student_package.py --force    # dist/（Git 管理外）に ZIP・.sha256・_manifest.txt
```

同じ内容から 2 回作り、SHA-256 が一致することを確かめる。ZIP を一時フォルダに展開し、外部への接続なしで unittest・Notebook を実行する。
チームのリポジトリへの導入は、管理スクリプト（`../../team_project/install_team_starters.py`）を**変更せずに**、一時的な模擬チームの
リポジトリで dry-run・apply・check・再 apply を確かめる（本物の T018 は承認後）。

## 6. 学生の質問への対応の要点

- BFS と Dijkstra 法の結果が違うのは、目的関数（動作数とコスト）が違うため（basic：BFS 7 動作・コスト 15、Dijkstra 8 動作・コスト 12）。
- 編集距離「赤を左へ」→「赤を右へ」（0.75）で受理されるのは、検索型の解釈の本質的な弱点（第6章の考察課題）。
- ルールベースの評価が高いのは、語彙辞書と評価データを同じ作成者が作ったため（unseen_vocabulary・独自の評価文で確かめる）。
- 模擬応答（Recorded）は LLM の性能ではない。ライブの LLM は教員の許可・二重の有効化が必要。
- SNN の性能は dt/τ と K に強く依存する（dt/τ が大きいと発火の間隔が粗い整数になり、K を増やしても分解能が上がらない）。既定は τ=20 ms・dt=1 ms・K=20。
- 重力のある条件では、積分のない LQR・ANN・SNN に定常偏差が残り、PID は残らない（設計モデルとの違い。どれかが常に優れるわけではない）。
