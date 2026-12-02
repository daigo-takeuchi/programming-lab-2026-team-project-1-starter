# Google Colab で E2 Starter を使う

> **注意**：この手順は Starter の作成者の環境では Colab の画面で確かめられていません（教員の確認の前）。Colab の画面・メニューの名前・
> GPU の種類・ライブラリの版は変わることがあります。うまくいかない場合は教員に相談してください。

## 1. 準備するもの
- Google のアカウント（大学・個人のどちらでも。**この Notebook はアカウントの情報を読み取りません・記録しません**）。
- 配布された ZIP（`e2-computing-performance-starter.zip`）、またはチームのリポジトリのファイル。
- 有料の契約は不要です。

## 2. 方法 A：ZIP をアップロードする（推奨）
1. https://colab.research.google.com/ を開き、「ノートブックをアップロード」で `E2_cpu_gpu_computational_complexity_starter.ipynb` を開く
   （ZIP を手元で展開して、その中の .ipynb を選ぶ）。
2. 左の「ファイル」（フォルダのアイコン）を開き、**ZIP をそのまま `/content` にアップロード**する。
3. Notebook の設定のセルを実行すると、ZIP を `/content/e2-computing-performance-starter/` に**安全に展開**します
   （絶対パス・「..」・シンボリックリンク・既存のファイルの上書きを含む ZIP は展開しません）。
4. もう一度実行する必要はありません。展開済みなら、そのフォルダを見つけて使います。

## 3. 方法 B：チームのリポジトリのファイルを使う
- 手元で、チームのリポジトリの直下にある Starter のファイル（`perf*.py`・`tests/`・`data/`・Notebook など）を
  **`e2-computing-performance-starter` という名前のフォルダ**にコピーし、そのフォルダごと ZIP にまとめて、
  **ZIP の名前を `e2-computing-performance-starter.zip`** にする（設定のセルはこの名前の ZIP と、このフォルダを探します）。
  その後は方法 A と同じようにアップロードする。`.git` のフォルダ・`results/` は入れない。
- または、左の「ファイル」で `/content/e2-computing-performance-starter/` というフォルダを作り、その中に同じファイルを
  （`tests/` はフォルダごと）アップロードしてもかまいません。
- **教員の GitHub の認証情報・API キーは配布しません。自分のトークンを Notebook に書かないでください**（出力・履歴に残ります）。
  非公開のリポジトリを Colab から直接 clone する手順は、この Starter では扱いません。

## 4. CPU と GPU のランタイム
1. 「ランタイム」→「ランタイムのタイプを変更」→ ハードウェア アクセラレータで CPU か GPU（例：T4 GPU）を選んで保存する。
2. 設定のセル・環境の確認のセルを実行する。`torch-cuda  available` なら GPU を使えます。
3. **GPU が割り当てられない・`gpu_unavailable` の場合**：CPU で課題・実験を進め、GPU の実験は理由を表示してスキップされます。
   GPU の実測は後で別のセッションで試すか、Notebook の第0.4章の代わりの計画（チームの別の人のデータ・教員のデータ・出典のある公開の値・理論のモデル）を使います。
4. ランタイムを変えると、変数・/content のファイルが消えることがあります。もう一度 ZIP をアップロードして、上から実行します。

## 5. テストと結果の保存
- Colab では、Notebook を保存しても手元の .ipynb は更新されないので、**第4.5章の `perfcheck.run_tests(globals())`** でテストします
  （今のカーネルの関数・クラスを使う）。
- 結果は `results/<run_id>/`（benchmark_results.csv・memory_results.csv・environment.json・experiment_config.json）に保存されます。
  **左の「ファイル」からダウンロード**し、Notebook も「ファイル」→「ダウンロード」→ .ipynb で保存して、チームのリポジトリに反映します。
- ランタイムが切断されると /content のファイルは消えます。こまめに保存してください。

## 6. GCP について（任意）
- 必修の性能評価は Colab で行います。GCP は、学科の許可制で利用を認められた学生が、担当教員の許可の範囲内で使う発展的な実験環境です。
- 手順と注意は Notebook の Appendix にあります（Budget alert は通知だけで課金を自動では止めない、quota は課金の総額の上限ではない、終わったら資源を停止・削除する、共有の資源・他の人の資源を無断で停止・削除しない）。

## 7. してはいけないこと
- Google Drive を勝手にマウントしない（この Notebook はマウントしません。使う場合は自分で判断し、個人のファイルを結果に含めない）。
- `pip install` で別のライブラリを入れて結果を比べるときは、版を記録し、教員と相談する（標準の手順ではインストールをしません）。
- 大きすぎる入力（GPU・RAM の上限を超える）で実験しない。`perfmemory.check_budget` で見積もってから実行する。
