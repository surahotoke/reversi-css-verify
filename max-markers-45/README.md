# 128個のマーカーで数えた、置けるマスの最大（45）

[CSSだけで作ったリバーシ（CPU版）](https://github.com/surahotoke/Reversi)の数え方で、置けるマスの数がどこまで増えるかを、SATソルバーで調べたものです。

式の作り方は、[`../max-moves-35/`](../max-moves-35/) の `model.py`・`model2.py` を、A組とB組に分けたものです。

## 調べたこと

このリバーシは、置けるマスを、盤面の64マスではなく、2枚重ねの128個のマーカーで数えます。

- A組（1枚目）は、← ↑ ↖ ↗ の向きで裏返せるかを見ます。
- B組（2枚目）は、→ ↓ ↘ ↙ の向きで裏返せるかを見ます。
- 両方で裏返せる空きマスは、2回数えます。

この数え方での最大を、石を自由に並べてよいものとして、調べました。最大は45です。46以上がないことを、`cubes_ab_par.py` で証明しています（`UNSAT`）。

45になる盤面は、次のとおりです。記号は、`P` が手番の石、`O` が相手の石、`E` が空きです。

```
EPPOEEEP
EOPOEPOE
EOPOOEOP
EEPEEPPE
EOPOOEOP
EOPEEPEE
EOPOOEOP
EOPEOPPE
```

## ファイル

| ファイル | 中身 |
| --- | --- |
| `model_ab.py` | 式1。盤面と「置ける」の決まりを、SATの式にしたもの |
| `model2_ab.py` | 式2。式1とは別の書き方で、同じ決まりを式にしたもの |
| `cubes_ab_par.py` | 「K以上になる盤面があるか」を調べる |
| `logs/cubes46_part0.log`〜`part3.log` | 46以上がないことの記録 |

## 動かし方

```sh
pip install python-sat
```

### 46以上はない

中央の4マス（d4・e4・d5・e5）の状態で、場合を分けます。81通りありますが、180°回すと同じになるものをまとめると、45通りです（180°回すと、A組とB組が入れ替わるだけなので、数は変わりません）。

45通りを4つに分けて、4つ同時に動かします。

```sh
python3 cubes_ab_par.py 46 1 cadical195 0 4 > logs/cubes46_part0.log &
python3 cubes_ab_par.py 46 1 cadical195 1 4 > logs/cubes46_part1.log &
python3 cubes_ab_par.py 46 1 cadical195 2 4 > logs/cubes46_part2.log &
python3 cubes_ab_par.py 46 1 cadical195 3 4 > logs/cubes46_part3.log &
```

`logs/` にあるのは、MacBook Air（M4）で動かしたときの記録です。45通りすべてが `UNSAT` で、いちばん長いもので約30分でした。

2つ目の引数を `2` にすると、式2で調べます。
