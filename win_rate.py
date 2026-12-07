"""4.のCPU（角を優先）と3.のCPU（ランダム）を対戦させて、勝率を出す。

CSSだけで作ったリバーシ（CPU版）の決まりを、Pythonで書き直したもの。
盤は8×8。1 が黒、-1 が白、0 が空き。行と列は 0 から数える（記事は 1 から）。
script.css と同じく、128個のマーカー（a の層 64個 + b の層 64個）で数える。

使い方: python3 win_rate.py [黒白それぞれの局数=10000] [乱数の種=20261205]
乱数は Python のもので、ブラウザの random() とは別。
"""
import random
import sys

# a の層が見る向き（← ↑ ↖ ↗）と、b の層が見る向き（→ ↓ ↘ ↙）
A_DIRS = [(0, -1), (-1, 0), (-1, -1), (-1, 1)]
B_DIRS = [(0, 1), (1, 0), (1, 1), (1, -1)]


def new_board():
    bd = [[0] * 8 for _ in range(8)]
    bd[3][4] = bd[4][3] = 1     # 4行5列と5行4列が黒
    bd[3][3] = bd[4][4] = -1    # 4行4列と5行5列が白
    return bd


def flips(bd, r, c, player, dirs):
    """(r, c) に player が置いたとき、dirs の向きで裏返る石の一覧。"""
    out = []
    for dr, dc in dirs:
        line = []
        y, x = r + dr, c + dc
        while 0 <= y < 8 and 0 <= x < 8 and bd[y][x] == -player:
            line.append((y, x))
            y += dr
            x += dc
        if line and 0 <= y < 8 and 0 <= x < 8 and bd[y][x] == player:
            out += line
    return out


def square_type(r, c):
    """記事の4.の --type。corner / adjacent / normal。"""
    edge = lambda v: v in (0, 7)
    near = lambda v: v in (0, 1, 6, 7)
    if edge(r) and edge(c):
        return "corner"
    if near(r) and near(c):
        return "adjacent"
    return "normal"


def valid_markers(bd, player):
    """置けるマーカーを、番号（1〜128）の順に並べたマスの一覧。

    1〜64番（a の層）は左上から右下へ、65〜128番（b の層）は右下から左上へ並ぶ。
    両方の層で置けるマスは、2回出てくる。
    """
    out = []
    for i in range(128):
        k = i if i < 64 else 127 - i
        r, c = divmod(k, 8)
        if bd[r][c] == 0 and flips(bd, r, c, player, A_DIRS if i < 64 else B_DIRS):
            out.append((r, c))
    return out


def candidates(bd, player, corner_rule):
    """CPUが選ぶ候補。corner_rule が True なら、記事の4.の決まりで種類を絞る。"""
    m = valid_markers(bd, player)
    if corner_rule and m:
        types = {square_type(r, c) for r, c in m}
        pick = "corner" if "corner" in types else "normal" if "normal" in types else "adjacent"
        m = [s for s in m if square_type(*s) == pick]
    return m


def place(bd, r, c, player):
    for y, x in flips(bd, r, c, player, A_DIRS + B_DIRS) + [(r, c)]:
        bd[y][x] = player


def play(choose_black, choose_white):
    """1局打つ。choose_* は「候補の一覧 → 選んだマス」を返す関数。(黒の数, 白の数, 盤) を返す。"""
    bd = new_board()
    player, passed = 1, False
    while True:
        m = (choose_black if player == 1 else choose_white)(bd, player)
        if m is None:
            if passed:
                break
            passed, player = True, -player
            continue
        passed = False
        place(bd, m[0], m[1], player)
        player = -player
    flat = sum(bd, [])
    return flat.count(1), flat.count(-1), bd


games = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 20261205)


def cpu(corner_rule):
    def choose(bd, player):
        m = candidates(bd, player, corner_rule)
        return rng.choice(m) if m else None   # 両方の層で置けるマスは2回入っているので、少し選ばれやすい
    return choose


win = lose = draw = 0
for black_rule in (True, False):          # 4.のCPUが黒のとき、白のとき
    for _ in range(games):
        b, w, _bd = play(cpu(black_rule), cpu(not black_rule))
        mine, other = (b, w) if black_rule else (w, b)
        win += mine > other
        lose += mine < other
        draw += mine == other
total = win + lose + draw
print(f"{total}局: 4.のCPUが {win}勝 {lose}敗 {draw}分（勝率 {win / total:.1%}）")
