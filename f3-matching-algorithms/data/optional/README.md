# 同梱していない研究データ（任意・発展）

このフォルダには、**利用条件・再配布の条件を確認できなかった**研究データを置く場所の説明だけがあります。データそのものは入っていません（Git にもコミットしません。`.gitignore` で `data/optional/*.csv` を除外）。

## Speed Dating データ（Fisman, Iyengar, Kamenica & Simonson, 2006）

- 論文：R. Fisman, S. S. Iyengar, E. Kamenica, I. Simonson, "Gender Differences in Mate Selection: Evidence From a Speed Dating Experiment," *Quarterly Journal of Economics*, 121(2), 2006.
- 教員が 2026-11-30 に確認したところ、公式の配布元・利用条件・再配布の条件を、公開されているページ（Columbia 大学の Gelman 氏のページ：アクセス拒否、OpenML・Kaggle：内容を取得できず）から確認できませんでした。そのため同梱していません。
- 使う場合は、**チームで利用条件を確認し、教員の許可を得てから**、CSV を `data/optional/` に置き、`matchdata.load_speed_dating_csv(path)` で読み込みます（列 `iid, pid, wave, dec, dec_o, match` が必要）。
- 注意：`dec_o`（相手の決定）・`match`（結果）は予測の時点で使えない情報なので、説明変数にしません。同じ人（`iid`）・同じイベント（`wave`）が訓練とテストに混ざらないように分けます（データの漏れ）。
  スピードデートでの選択は、長期的なパートナーシップの成功を意味しません。現代の日本の学生にそのまま当てはめません。

## ネットワーク・推薦のデータ（Social Connect）

| データ | 確認したこと（2026-11-30） | 扱い |
| --- | --- | --- |
| SNAP（Stanford Large Network Dataset Collection）ego-Facebook（無向、4,039 ノード、88,234 エッジ）、ca-GrQc（無向、5,242 ノード、14,496 エッジ） | ページに利用条件の記載がない（引用のお願いだけ） | 同梱しない。研究で使う場合は、利用条件を確認し、教員と相談する |
| Zachary の空手クラブ（34 ノード、78 エッジ、Network Repository） | Network Repository の規約は CC BY-SA。教材のページから直接のダウンロードのリンクを確認できなかった | 同梱しない |
| SocioPatterns | データセットのページを取得できなかった（404） | 同梱しない |
| MovieLens（GroupLens） | ページを取得できなかった（500・証明書のエラー） | 同梱しない（人どうしの友人関係のデータでもない） |

**学生本人・同級生の SNS のデータ、非公開の情報、個人を識別できるプロフィールは、集めないでください。**
