# 参考文献（E3）

書誌の情報は、DOI のある文献は Crossref で確かめました（2026-12）。原典の PDF・図・本文はこの Starter に含めていません。

## 中心の文献
- E. M. Izhikevich, "Spiking Manifesto," arXiv:2512.11843v2.
  https://arxiv.org/abs/2512.11843
  この Starter で扱う部分：潜時ベクトル（Fig. 5）、anchor pair と LUT（Fig. 6、式 (1)〜(3)）、容量（VIII-B、Fig. 15）、
  量子化と polychrony（VIII-C）、3×3 の画像の例（VIII-D、Fig. 16）、発火しないニューロンとバースト（VIII-E）。
  「千倍の改善」は著者の提案・見通し（Abstract）であり、この Starter の実験はそれを実証するものではありません。

## ニューロンモデル・スパイク
- E. M. Izhikevich, "Simple Model of Spiking Neurons," *IEEE Transactions on Neural Networks*, 14(6), 1569–1572, 2003.
  doi:10.1109/TNN.2003.820440
- E. M. Izhikevich, "Polychronization: Computation with Spikes," *Neural Computation*, 18(2), 245–282, 2006.
  doi:10.1162/089976606775093882

## ANN（階層的な表現の学習）
- D. E. Rumelhart, G. E. Hinton, R. J. Williams, "Learning representations by back-propagating errors," *Nature*, 323, 533–536, 1986.
  doi:10.1038/323533a0

## Hopfield ネットワーク
- J. J. Hopfield, "Neural networks and physical systems with emergent collective computational abilities,"
  *Proceedings of the National Academy of Sciences*, 79(8), 2554–2558, 1982. doi:10.1073/pnas.79.8.2554

## Reservoir computing
- H. Jaeger, "The 'echo state' approach to analysing and training recurrent neural networks," GMD Report 148, 2001.
  （技術報告。DOI がないため Crossref では確かめていません）
- H. Jaeger, H. Haas, "Harnessing Nonlinearity: Predicting Chaotic Systems and Saving Energy in Wireless Communication,"
  *Science*, 304(5667), 78–80, 2004. doi:10.1126/science.1091277
- W. Maass, T. Natschläger, H. Markram, "Real-Time Computing Without Stable States: A New Framework for Neural Computation
  Based on Perturbations," *Neural Computation*, 14(11), 2531–2560, 2002. doi:10.1162/089976602760407955

## 著者のコードについて
- 原典の著者が公開しているプログラム（MIT ライセンス）は、この Starter には**コピーしていません**。
  Izhikevich モデルの数値積分の順序（0.5 ms を 2 回）は 2003 年の論文の方法にそろえ、発火の判定の時点の違いを README に書きました。
