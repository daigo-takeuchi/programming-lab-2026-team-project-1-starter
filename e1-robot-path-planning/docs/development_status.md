# E1 統合 Starter v1.0：開発状況（公開用の要約）

**状態：正式承認（2026-12-02、教員）。**難易度：概念 ★★★★☆・実装 ★★★☆☆・総合 ★★★★☆（親 README の難易度表と注記 ※13）。
承認した配布 ZIP：`e1-robot-path-planning-starter.zip`、48 ファイル、114,243 バイト、SHA-256 `f395949372cd36131592d1de6de6fb492c9d6dc54974ab4f77e3e9b26c8e7268`。
Notebook の動作確認に加えて unittest の成功を必須とします（未選択のルート・未実装の課題の skip は想定どおり）。
詳しい監査の記録（参照実装・誤りの例の結果・教員の環境の情報）は、Git 管理外の教員専用の場所にあります。

## 構成

- メインの Notebook `E1_robot_path_planning_starter.ipynb`（Stage 0〜5）。学生実装課題 28 関数（Level 1：8、Level 2：A 6・B 4・C 5、Level 3：D 3・共通 2）。
- 教員提供のモジュール 7（pathenv・pathgeometry・pathdata・pathsim・pathbench・pathcheck・pathviz）。標準ライブラリだけで動く（matplotlib は任意）。
- データ：人工の地図 18（tiny 7・small 4・legacy 3・realistic 3・arm 1）・動的シナリオ 5（`scripts/make_maps.py --check` で再現を確認）。
- テスト：`tests/`（学生用の unittest）。期待値は手計算と独立した確認（すべての辺の緩和・細かい間隔の距離・決められた値を返す乱数）。

## 検証（概要）

数値は 2026-12-02 に WSL（Python 3.12.3）で、教員専用の参照実装を一時コピーに差し込んで測ったもの。PC によって時間は変わる。

| 検証 | 結果 |
| --- | --- |
| 学生用の unittest | 118 テスト。未実装のまま（State A）：成功（96 スキップ）。参照実装（State C）：すべて成功。Windows の Python 3.12.4 でも同じ |
| Notebook の状態（nbclient） | 未実装・共通コアのみ・コア＋各ルート（A・B・C・D）・すべて（C）・matplotlib なし・親フォルダから開く、のすべてで [NG]・[エラー]・セルの例外・時間切れが 0。State C：[OK] 121・実験 13 が完了（約 1 分、QUICK） |
| 誤りの例（mutation） | 学生の誤りの例 99：同値でない 96 をすべて unittest で検出（Notebook の動作確認では 70）。残る 3 は結果が変わらない書き換え（厳密に同値 2、浮動小数点の誤差だけの差 1）。教員提供モジュールの誤り 11：すべて検出 |
| 配布 ZIP | 許可リスト方式・決定的（2 回作ってバイト単位で同一）。48 ファイル。学生実装課題 28 は未実装のまま。参照実装の 3 行以上の一致・教員環境の情報・秘密情報の形の文字列なし |
| ZIP だけでの確認 | ネットワークを遮断した状態（unshare）で、展開した ZIP の unittest・Notebook（State A・C）が成功 |
| チームのリポジトリへの導入（模擬） | 管理スクリプト（変更なし）の一時コピーで、2 チーム（日本語・英語のチーム名）への dry-run・apply・check・再 apply が成功。git archive の内容だけで unittest・Notebook が動く |

## 既知の制約

README の「既知の制約」を参照（人工の地図だけ、膨張のセル中心の近似、間隔をあけた独立の検証の限界、動的環境の簡単なモデル、Windows での時間の上限）。
実機・外部のシミュレータは扱わない。学生の GitHub からの clone は未検証。

## v1.1（教育的表現の改訂、2026-12-03 教員承認）

- 学生向けの説明文だけを改訂（README.md・TASKS.md・AI_LEARNING_GUIDE.md・Notebook の Markdown）。コードセル・Python のファイル・テスト・データ・課題の構成は v1.0 と同一。
- 配布 ZIP（v1.1）：48 ファイル、117,815 バイト、SHA-256 `b25d5fd907037d222a02640eb12803595416e9ce8f86f650ca3b33644d787714`。v1.0 の ZIP（SHA-256 `f395949372cd36131592d1de6de6fb492c9d6dc54974ab4f77e3e9b26c8e7268`）の記録は上のとおり保持。
