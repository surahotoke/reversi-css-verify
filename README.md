# reversi-css-verify

[CSSだけで作ったリバーシ（CPU版）](https://github.com/surahotoke/Reversi)の記事に出てくる数字を、確かめるためのファイルです。どれも、Claudeに書かせたものです。

| 記事の数字 | 場所 |
| --- | --- |
| 角を優先するCPUは、ランダムなCPUに9割近く勝つ | [`win_rate.py`](win_rate.py) |
| まったく自由な並べ方で、置けるマスの最大は35 | [`max-moves-35/`](max-moves-35/) |
| 128個のマーカーで数えると、最大は45 | [`max-markers-45/`](max-markers-45/) |

SATソルバーを使う2つのフォルダは、次のものが必要です。くわしい動かし方は、それぞれの README にあります。

```sh
pip install python-sat ortools
```

## 勝率：`win_rate.py`

CSSの決まりを、Pythonで書き直したものです。角を優先するCPU（記事の4.）と、ランダムなCPU（記事の3.）を、黒と白を入れ替えて1万局ずつ、合わせて2万局対戦させます。追加で入れるものは、ありません。

```sh
python3 win_rate.py
```

```
20000局: 4.のCPUが 17554勝 1957敗 489分（勝率 87.8%）
```

局数と乱数の種は、変えられます（`python3 win_rate.py 1000 1`）。乱数は Python のものです。ブラウザの `random()` とは別の並びなので、勝率は目安です。
