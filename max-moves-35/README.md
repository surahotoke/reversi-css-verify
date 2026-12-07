# まったく自由な並べ方で、置けるマスの最大（35）

オセロで、石を自由に並べてよいとき（中央の4マスも空いてよい）、置けるマスの数がどこまで増えるかを、SATソルバーで調べたものです。

## 結果

記号は、`P` が手番の石、`O` が相手の石、`E` が空きです。置けるマスは、35か所です。中央の d4 と e5 は空きで、どちらにも置けます。

```
EEEEEEEE   (1段目: a1..h1)
EOOEOEOE
EOPPOOOE
EEOEPPPE
EOOPEPOE
EPPEOPEE
EOOOPOOE
EEEEEEEE   (8段目)
```

置けるマス: a1 b1 c1 d1 e1 f1 g1 h1 a2 d2 f2 h2 a3 h3 a4 b4 d4 h4 a5 e5 h5 a6 d6 g6 h6 a7 h7 a8 b8 c8 d8 e8 f8 g8 h8

## 36か所以上は、ない

「置けるマスが36以上」を、SATの問題としてソルバーに解かせました。すべて `UNSAT` でした。

| 式 | 個数の制約 | ソルバー | 結果 | 時間 |
| --- | --- | --- | --- | --- |
| `model.py`（つながりの変数 G を使う） | totalizer | CaDiCaL 1.9.5 | `UNSAT` | 131秒 |
| `model.py` | sequential counter | CaDiCaL 1.9.5 | `UNSAT` | 471秒 |
| `model2.py`（裏返す並びを直接並べる。別に書いたもの） | totalizer | Glucose 4 | `UNSAT` | 542秒 |

対称性をくずす制約などは、足していません。盤面への制約は、「1マスに石は1個」だけです。

## 式が正しいことの確認

- 「M が真になれるのは、本当に置けるマスだけ」を、2つの式について、ランダムな盤面300個×64マスで調べました。食い違いは0件でした（`test_exact.py`）。
- 知られている結果を、再現できました。中央の4マスを埋める条件を足すと、35以上は `UNSAT`、34以上は `SAT` です（Takizawaさんの34と同じです）。

## 式の考え方

- それぞれのマス i に、`P[i]`、`O[i]`（同時には真になりません）と、置けるかどうかの `M[i]` を持たせます。
- `M[i]` が真なら、「空き」で、かつ、どれかの向きで「`O` が1個以上続いて、その先に `P`」です。
- 制約は、「`M` なら置ける」の向きだけで足ります。ΣM を大きくしたいだけだからです。
  - 本当の盤面は、どれも、置けるマスをそのまま `M` にすれば、制約を満たします。
  - 逆に、制約を満たす `M` は、置けるマスの一部です。
  - なので、「ΣM が K 以上」を満たせることと、「置けるマスが K 個以上の盤面がある」ことは、同じです。

## ファイル

| ファイル | 中身 |
| --- | --- |
| `model.py`、`model2.py` | 別々に書いた、2つの式 |
| `solve_sat.py` | `python3 solve_sat.py 36 totalizer` |
| `solve_sat2.py` | `python3 solve_sat2.py 36 glucose4`、`python3 solve_sat2.py 35 cadical195 center` |
| `solve_cpsat.py` | CP-SATで、35の盤面を探す（上限の証明は、できませんでした） |
| `count_moves.py` | ソルバーとは別に書いた、置けるマスを数えるもの。`python3 count_moves.py board35.txt` |
| `test_exact.py` | 式が正しいかのテスト |
| `solver_logs.txt` | 動かしたときの記録 |

必要なもの: `pip install python-sat ortools`

## 参考

- Takizawa, [The maximum number of legal moves of Othello in reachable positions is 33](https://jxiv.jst.go.jp/index.php/jxiv/preprint/view/480)
