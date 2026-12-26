# 『グラフ理論をPythonで確かめる』のコード

オイラー路・木・彩色・マッチングから最短路・最大流まで　定理を全部コードで試すつながりの数学入門

Time & Compound Lab の本『グラフ理論をPythonで確かめる』（アベル・ファクルデ）に載っているコードの全部です。

## 手に入れ方

- 緑の「Code」ボタン →「Download ZIP」で、まとめて手に入ります。
- git を使うなら：`git clone https://github.com/time-compound-lab/graph-theory-python.git`

## 動かし方

必要なもの：Python 3.12 以上と networkx（3.7 で確認。pip install networkx）

例：

```
python3 ch01.py
python3 answers/ans01.py
```

## フォルダ

`kensa.py` は第1章で作る検査機（頂点 7 個までのグラフ 1252 種類で主張を試す）。`ch01.py`〜`ch14.py` は章ごとのコードで、どれも `kensa.py` と同じフォルダに置けば、その章だけで動きます。`answers/` は付録A の演習の解答で、その章のコードを表示なしで動かしてから、続きとして動きます。

## 使ってよい範囲

MIT ライセンスです。自由に写し、直し、使ってください。
